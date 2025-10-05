"""Command line entry point for dummy data generation."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

from .agent_interface import AgentInterface, AgentTaskContext, ClaudeCodeAgent, ConsoleAgent
from .data_store import DataStore
from .graph import DependencyGraph, load_dependency_graph
from .schema_loader import TYPE_HINT_MARKER, TableSchema, load_migration_templates
from .sequencer import GenerationSequencer
from .validators import sanitize_rows

DEFAULT_SYSTEM_PROMPT = """
You are an expert data engineer tasked with generating realistic, coherent, and schema-compliant dummy data for the DOSS platform.
- Use the provided column hints to determine valid formats, required fields, and lookup relationships.
- Respect lookup constraints by referencing the values already established in related tables.
- Only return JSON data. Do not include commentary or explanation.
- Ensure that required fields are populated with plausible values that align with the overall theme.
- Use strings for textual fields, ISO-8601 dates for date fields, and appropriate numeric formats for numeric fields.
- When a lookup column is provided, choose one of the supplied placeholder values or introduce a new one that fits the theme.
""".strip()

SYSTEM_PROMPT_PATH = Path(__file__).resolve().parent / "system_prompt.txt"


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate themed dummy data for a DOSS organization")
    parser.add_argument("extracted_dir", type=Path, help="Path to extracted organization directory")
    parser.add_argument("--theme", required=True, help="Short description of the data theme")
    parser.add_argument("--rows", type=int, default=5, help="Number of rows per table to generate")
    parser.add_argument(
        "--reference-csv",
        type=Path,
        help="Optional explicit path to the tables_and_fields reference CSV",
    )
    parser.add_argument(
        "--migration-dir",
        type=Path,
        help="Optional path to migration templates directory",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Directory to write generated CSVs (default: <extracted_dir>/dummy_data)",
    )
    parser.add_argument(
        "--agent",
        choices=["console", "claude"],
        default="console",
        help="Agent backend to use",
    )
    parser.add_argument(
        "--system-prompt-file",
        type=Path,
        help="Path to a custom system prompt file",
    )
    return parser


def select_reference_csv(extracted_dir: Path, explicit: Optional[Path]) -> Path:
    if explicit:
        return explicit
    candidates = sorted(extracted_dir.glob("*_tables_and_fields.csv"))
    if not candidates:
        raise FileNotFoundError("No tables_and_fields CSV found in extracted directory")
    if len(candidates) > 1:
        print("Multiple reference CSVs found, using the first. Specify --reference-csv to override.")
    return candidates[0]


def select_migration_dir(extracted_dir: Path, explicit: Optional[Path]) -> Path:
    if explicit:
        return explicit
    default = extracted_dir / "migration"
    if not default.exists():
        raise FileNotFoundError("Migration directory not found. Generate migration templates first.")
    return default


def create_agent(choice: str) -> AgentInterface:
    if choice == "console":
        return ConsoleAgent()
    return ClaudeCodeAgent()


def ensure_output_dir(directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def write_table_csv(schema: TableSchema, rows, output_dir: Path):
    path = output_dir / f"{schema.table_name}.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        import csv

        writer = csv.writer(handle)
        writer.writerow(schema.header)
        writer.writerow(schema.type_hint_row)
        for row in rows:
            writer.writerow([row.get(column, "") for column in schema.header])


def load_system_prompt(override_path: Optional[Path]) -> str:
    if override_path:
        return override_path.read_text(encoding="utf-8").strip()
    if SYSTEM_PROMPT_PATH.exists():
        return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()
    return DEFAULT_SYSTEM_PROMPT


def main(argv: Optional[list] = None) -> int:
    parser = build_argument_parser()
    args = parser.parse_args(argv)

    extracted_dir: Path = args.extracted_dir.resolve()
    if not extracted_dir.exists():
        parser.error(f"Extracted directory not found: {extracted_dir}")

    reference_csv = select_reference_csv(extracted_dir, args.reference_csv)
    migration_dir = select_migration_dir(extracted_dir, args.migration_dir)
    output_dir = ensure_output_dir(args.output_dir or (extracted_dir / "dummy_data"))

    system_prompt = load_system_prompt(args.system_prompt_file)

    graph: DependencyGraph = load_dependency_graph(reference_csv)
    templates = load_migration_templates(migration_dir)

    store = DataStore(graph)
    sequencer = GenerationSequencer(graph, store)

    for table_id, table in graph.tables.items():
        if table.table_name not in templates:
            print(f"Skipping table without template: {table.table_name}")
            sequencer.mark_complete(table_id)

    agent = create_agent(args.agent)

    while sequencer.has_pending():
        task = sequencer.next_task()
        if task is None:
            print("Sequencer stalled. Remaining tables may lack templates or dependencies.")
            break

        schema = templates.get(task.table.table_name)
        if not schema:
            sequencer.mark_complete(task.table.table_id)
            continue

        context = AgentTaskContext(
            theme=args.theme,
            table_id=task.table.table_id,
            table_name=task.table.table_name,
            schema=schema,
            lookup_fields=task.lookup_fields,
            placeholders=task.placeholders,
            existing_rows=task.existing_rows,
            row_count=args.rows,
        )

        try:
            agent_result = agent.generate_rows(context, system_prompt)
        except Exception as exc:  # pylint: disable=broad-except
            print(f"Agent error for table {task.table.table_name}: {exc}")
            sequencer.mark_failed(task.table.table_id)
            return 1

        sanitized_rows, row_errors = sanitize_rows(schema, agent_result.rows)
        if row_errors:
            print(f"Validation errors for table {task.table.table_name}:")
            for error in row_errors:
                print(f"  - {error}")
            sequencer.mark_failed(task.table.table_id)
            return 1

        store.record_rows(task.table.table_id, sanitized_rows)
        for field in task.lookup_fields:
            for row in sanitized_rows:
                store.ensure_lookup_value(field, row.get(field.name), source=task.table.table_name)

        write_table_csv(schema, sanitized_rows, output_dir)
        sequencer.mark_complete(task.table.table_id)
        print(f"Generated data for table: {task.table.table_name}")

    print(f"Dummy data written to {output_dir}")
    print("Run 'python3 scripts/validate_migration.py <extracted_dir>' to verify the output.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
