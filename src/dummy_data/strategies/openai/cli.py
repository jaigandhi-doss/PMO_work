"""Command-line interface for the OpenAI structured dummy data generator."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

from dummy_data.core.graph import DependencyGraph, load_dependency_graph
from dummy_data.core.schema_loader import TableSchema, load_migration_templates
from dummy_data.core.sequencer import GenerationSequencer

from .agent import OpenAIResponsesAgent
from .data_store import GenerationBatch, StructuredDataStore
from .schema_builder import build_schema_for_batch

DEFAULT_ROWS_PER_TABLE = 5
MAX_BATCH_SIZE = 50
SYSTEM_PROMPT_PATH = Path(__file__).resolve().parent / "system_prompt.txt"


def configure_parser(parser: argparse.ArgumentParser) -> None:
    parser.description = "Generate dummy data using OpenAI structured outputs"
    parser.add_argument("extracted_dir", type=Path, help="Path to extracted organization directory")
    parser.add_argument(
        "--theme",
        help="Optional short description of the data theme (defaults to prompt-derived summary)",
    )
    parser.add_argument("--rows", type=int, default=DEFAULT_ROWS_PER_TABLE, help="Target number of rows per table")
    parser.add_argument("--batch-size", type=int, default=MAX_BATCH_SIZE, help="Maximum rows per API call (<=50)")
    parser.add_argument("--reference-csv", type=Path, help="Optional override for tables_and_fields CSV")
    parser.add_argument("--migration-dir", type=Path, help="Optional override for migration templates directory")
    parser.add_argument("--output-dir", type=Path, help="Directory to store generated CSVs")
    parser.add_argument("--system-prompt-file", type=Path, help="Custom system prompt file")
    parser.add_argument(
        "--initial-prompt-text",
        type=str,
        help="Additional instructions appended to each table prompt",
    )
    parser.add_argument("--model", type=str, default="gpt-5-mini-2025-08-07", help="OpenAI model to use")
    parser.add_argument(
        "--table",
        action="append",
        dest="tables",
        help="Restrict generation to the specified table name (can be provided multiple times)",
    )


def load_system_prompt(override_path: Optional[Path]) -> str:
    if override_path:
        return override_path.read_text(encoding="utf-8").strip()
    return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()


def _derive_theme(user_theme: Optional[str], initial_prompt: Optional[str]) -> str:
    if user_theme:
        return user_theme
    if initial_prompt:
        for line in initial_prompt.splitlines():
            candidate = line.strip()
            if candidate:
                return candidate[:120]
    return "Custom Dummy Data"


def select_reference_csv(extracted_dir: Path, explicit: Optional[Path]) -> Path:
    if explicit:
        return explicit
    preferred_names = [
        "Tables_and_Fields_Reference.csv",
        "tables_and_fields_reference.csv",
        "tables_and_fields.csv",
    ]
    for name in preferred_names:
        candidate = extracted_dir / name
        if candidate.exists():
            return candidate

    candidates = sorted(extracted_dir.glob("*tables_and_fields*.csv"))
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


def build_user_prompt(
    theme: str,
    table_name: str,
    batch: GenerationBatch,
    dependencies: int,
    dependents: int,
    initial_prompt: Optional[str] = None,
) -> str:
    extra = f"Additional instructions:\n{initial_prompt}\n" if initial_prompt else ""
    return (
        f"Theme: {theme}\n"
        f"Table: {table_name}\n"
        f"Rows in this batch: {len(batch.records)}\n"
        f"Lookup dependencies: {dependencies}, Dependents: {dependents}\n"
        f"{extra}"
        "Fill any unconstrained fields with realistic, theme-appropriate values.\n"
        "Return a JSON object with a 'rows' array matching the provided schema."
    )


def write_table_csv(schema: TableSchema, table_state, output_dir: Path):
    import csv

    output_path = output_dir / f"{schema.table_name}.csv"
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(schema.header)
        writer.writerow(schema.type_hint_row)

        for record in table_state.non_placeholders():
            row = [str(record.values.get(column, "")) for column in schema.header]
            writer.writerow(row)


def run_from_args(args: argparse.Namespace) -> int:
    if args.batch_size <= 0 or args.batch_size > MAX_BATCH_SIZE:
        raise ValueError("--batch-size must be between 1 and 50")

    extracted_dir = args.extracted_dir.resolve()
    if not extracted_dir.exists():
        raise FileNotFoundError(f"Extracted directory not found: {extracted_dir}")

    reference_csv = select_reference_csv(extracted_dir, args.reference_csv)
    migration_dir = select_migration_dir(extracted_dir, args.migration_dir)
    output_dir = ensure_output_dir(args.output_dir or (extracted_dir / "dummy_data_openai"))

    system_prompt = load_system_prompt(args.system_prompt_file)
    initial_prompt = args.initial_prompt_text
    theme = _derive_theme(args.theme, initial_prompt)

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

    agent = OpenAIResponsesAgent()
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
            schema_name, json_schema = build_schema_for_batch(schema, batch.templates)
            user_prompt = build_user_prompt(
                theme,
                task.table.table_name,
                batch,
                len(task.dependencies),
                len(task.dependents),
                initial_prompt,
            )

            agent_response = agent.generate_rows(system_prompt, user_prompt, schema_name, json_schema)

            store.apply_generated_batch(
                task.table.table_id,
                batch.records,
                agent_response.rows,
                source=task.table.table_name,
            )

            for field in task.lookup_fields:
                for generated_row in agent_response.rows:
                    store.ensure_lookup_value(field, generated_row.get(field.name), source=task.table.table_name)

        write_table_csv(schema, store.table_state(task.table.table_id), output_dir)
        sequencer.mark_complete(task.table.table_id)
        print(f"Generated data for table: {task.table.table_name}")

    print(f"Dummy data written to {output_dir}")
    print("Run 'python3 scripts/validate_migration.py <extracted_dir>' to verify the output.")
    return 0
def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser()
    configure_parser(parser)
    return run_from_args(parser.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
