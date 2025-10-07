"""Command-line interface for OpenAI CSV-based dummy data generation."""

from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path
from typing import Optional

from dummy_data.core.graph import DependencyGraph, load_dependency_graph
from dummy_data.core.schema_loader import TableSchema, load_migration_templates
from dummy_data.core.sequencer import GenerationSequencer
from dummy_data.core.validators import sanitize_rows

from .csv_agent import OpenAICsvAgent
from .data_store import GenerationBatch, StructuredDataStore

DEFAULT_ROWS_PER_TABLE = 5
MAX_BATCH_SIZE = 50
SYSTEM_PROMPT = (
    "You are an expert data engineer generating realistic dummy data for the DOSS platform.\n"
    "Given a CSV template with schema hints, return the same CSV with blanks filled in.\n"
    "Preserve the header and type hint rows exactly. Do not add commentary."
)


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate dummy data using OpenAI CSV outputs")
    parser.add_argument("extracted_dir", type=Path, help="Path to extracted organization directory")
    parser.add_argument("--theme", required=True, help="Short description of the data theme")
    parser.add_argument("--rows", type=int, default=DEFAULT_ROWS_PER_TABLE, help="Target number of rows per table")
    parser.add_argument("--batch-size", type=int, default=MAX_BATCH_SIZE, help="Maximum rows per API call (<=50)")
    parser.add_argument("--reference-csv", type=Path, help="Optional override for tables_and_fields CSV")
    parser.add_argument("--migration-dir", type=Path, help="Optional override for migration templates directory")
    parser.add_argument("--output-dir", type=Path, help="Directory to store generated CSVs")
    parser.add_argument("--model", type=str, default="gpt-5-mini-2025-08-07", help="OpenAI model to use")
    parser.add_argument(
        "--table",
        action="append",
        dest="tables",
        help="Restrict generation to the specified table name (can be provided multiple times)",
    )
    return parser


def select_reference_csv(extracted_dir: Path, explicit: Optional[Path]) -> Path:
    if explicit:
        return explicit
    candidates = sorted(extracted_dir.glob("*_tables_and_fields.csv"))
    if not candidates:
        raise FileNotFoundError("No tables_and_fields CSV found in extracted directory")
    return candidates[0]


def select_migration_dir(extracted_dir: Path, explicit: Optional[Path]) -> Path:
    if explicit:
        return explicit
    candidates = [
        extracted_dir / "data_templates",
        extracted_dir / "migration",
        extracted_dir / "dummy_data" / "data_templates",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "Data templates directory not found. Generate migration templates first or specify --migration-dir."
    )


def ensure_output_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def build_user_prompt(theme: str, table_name: str, batch: GenerationBatch, dependencies: int, dependents: int) -> str:
    return (
        f"Theme: {theme}\n"
        f"Table: {table_name}\n"
        f"Rows in this batch: {len(batch.records)}\n"
        f"Lookup dependencies: {dependencies}, Dependents: {dependents}\n"
        "Fill all blank cells with realistic, theme-appropriate values.\n"
        "Return only the completed CSV with the same header, the same type hint row, and the same number of data rows.\n"
        "Do not add explanations or modify the type hint row."
    )


def render_csv_template(schema: TableSchema, batch: GenerationBatch) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(schema.header)
    writer.writerow(schema.type_hint_row)

    for template in batch.templates:
        row = [template.get(column, "") for column in schema.header]
        writer.writerow(row)

    return buffer.getvalue().strip()


def write_table_csv(schema: TableSchema, table_state, output_dir: Path):
    output_path = output_dir / f"{schema.table_name}.csv"
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(schema.header)
        writer.writerow(schema.type_hint_row)
        for record in table_state.non_placeholders():
            row = [str(record.values.get(column, "")) for column in schema.header]
            writer.writerow(row)


def main(argv: Optional[list] = None) -> int:
    parser = build_argument_parser()
    args = parser.parse_args(argv)

    if args.batch_size <= 0 or args.batch_size > MAX_BATCH_SIZE:
        parser.error("--batch-size must be between 1 and 50")

    extracted_dir = args.extracted_dir.resolve()
    if not extracted_dir.exists():
        parser.error(f"Extracted directory not found: {extracted_dir}")

    reference_csv = select_reference_csv(extracted_dir, args.reference_csv)
    migration_dir = select_migration_dir(extracted_dir, args.migration_dir)
    output_dir = ensure_output_dir(args.output_dir or (extracted_dir / "dummy_data_openai_csv"))

    graph: DependencyGraph = load_dependency_graph(reference_csv)
    templates = load_migration_templates(migration_dir)

    store = StructuredDataStore(graph)
    sequencer = GenerationSequencer(graph, store)

    allowed_tables = set(args.tables or []) or None

    for table_id, table in graph.tables.items():
        if table.table_name not in templates:
            print(f"Skipping table without template: {table.table_name}")
            sequencer.mark_complete(table_id)
            continue

        if allowed_tables is not None and table.table_name not in allowed_tables:
            print(f"Skipping table outside filter: {table.table_name}")
            sequencer.mark_complete(table_id)

    agent = OpenAICsvAgent()
    agent.config.model = args.model

    while sequencer.has_pending():
        task = sequencer.next_task()
        if task is None:
            print("Sequencer stalled; remaining tables may have unmet dependencies.")
            break

        schema = templates.get(task.table.table_name)
        if not schema:
            sequencer.mark_complete(task.table.table_id)
            continue

        batches = store.prepare_generation_batches(task.table.table_id, args.rows, batch_size=args.batch_size)
        if not batches:
            sequencer.mark_complete(task.table.table_id)
            write_table_csv(schema, store.table_state(task.table.table_id), output_dir)
            print(f"No generation needed for table: {task.table.table_name}")
            continue

        for batch in batches:
            user_prompt = build_user_prompt(
                args.theme,
                task.table.table_name,
                batch,
                len(task.dependencies),
                len(task.dependents),
            )

            csv_template = render_csv_template(schema, batch)

            agent_response = agent.generate_rows(
                SYSTEM_PROMPT,
                user_prompt,
                csv_template,
                schema.header,
                schema.type_hint_row,
                len(batch.records),
            )

            sanitized_rows, row_errors = sanitize_rows(schema, agent_response.rows)
            if row_errors:
                print(f"Validation errors for table {task.table.table_name}:")
                for error in row_errors:
                    print(f"  - {error}")
                sequencer.mark_failed(task.table.table_id)
                return 1

            store.apply_generated_batch(
                task.table.table_id,
                batch.records,
                sanitized_rows,
                source=task.table.table_name,
            )

            for field in task.lookup_fields:
                for row in sanitized_rows:
                    store.ensure_lookup_value(field, row.get(field.name), source=task.table.table_name)

        write_table_csv(schema, store.table_state(task.table.table_id), output_dir)
        sequencer.mark_complete(task.table.table_id)
        print(f"Generated data for table: {task.table.table_name}")

    print(f"Dummy data written to {output_dir}")
    print("Run 'python3 scripts/validate_migration.py <extracted_dir>' to verify the output.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
