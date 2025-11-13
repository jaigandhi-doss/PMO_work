"""Manual dummy data generation command-line integration."""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set

from dummy_data.core.graph import DependencyGraph, load_dependency_graph
from dummy_data.core.schema_loader import TableSchema, load_migration_templates
from dummy_data.core.sequencer import GenerationSequencer
from dummy_data.core.validators import sanitize_rows
from dummy_data.tools import ValidatorResult, run_validator

from .agent_interface import AgentInterface, AgentTaskContext, ClaudeCodeAgent, ConsoleAgent
from .data_store import DataStore

DEFAULT_SYSTEM_PROMPT = """
You are an expert data engineer tasked with generating realistic, coherent, and schema-compliant dummy data for the DOSS platform.
- Use the provided column hints to determine valid formats, required fields, and lookup relationships.
- Respect lookup constraints by referencing the values already established in related tables.
- Only return JSON data. Do not include commentary or explanation.
- Ensure that required fields are populated with plausible values that align with the overall theme.
- Use strings for textual fields, ISO-8601 dates for date fields, and appropriate numeric formats for numeric fields.
- When a lookup column is provided, choose one of the supplied placeholder values or introduce a new one that fits the theme.
- Allow the orchestrator to run `robopmo validate-migration <dummy_data workspace>` when validation is needed. Do not invent or execute custom validation scripts, though you may use automation helpers for data generation.
- Work strictly within the provided dummy_data workspace. Do not read from or write to files outside of this directory.
""".strip()

SYSTEM_PROMPT_PATH = Path(__file__).resolve().parent / "system_prompt.txt"


def configure_parser(parser: argparse.ArgumentParser) -> None:
    parser.description = "Generate themed dummy data using a manual or Claude-powered agent"
    parser.add_argument("extracted_dir", type=Path, help="Path to extracted organization directory")
    parser.add_argument(
        "--theme",
        help="Optional short description of the data theme (defaults to prompt-derived summary)",
    )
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
    parser.add_argument(
        "--initial-prompt-text",
        type=str,
        help="Additional instructions to append to each agent task prompt",
    )
    parser.add_argument(
        "--enable-validator-loop",
        action="store_true",
        help="Run scripts/validate_migration.py after generation and iterate until it passes.",
    )
    parser.add_argument(
        "--max-validator-retries",
        type=int,
        default=3,
        help="Maximum validator retries before aborting (requires --enable-validator-loop)",
    )
    parser.add_argument(
        "--validator-timeout",
        type=int,
        default=600,
        help="Timeout (seconds) for validator subprocess when retry loop is enabled",
    )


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
    if len(candidates) > 1:
        print("Multiple reference CSVs found, using the first. Specify --reference-csv to override.")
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


def _derive_theme(user_theme: Optional[str], initial_prompt: Optional[str]) -> str:
    if user_theme:
        return user_theme
    if initial_prompt:
        for line in initial_prompt.splitlines():
            candidate = line.strip()
            if candidate:
                return candidate[:120]
    return "Custom Dummy Data"


def run_from_args(args: argparse.Namespace) -> int:
    extracted_dir: Path = args.extracted_dir.resolve()
    if not extracted_dir.exists():
        raise FileNotFoundError(f"Extracted directory not found: {extracted_dir}")

    reference_csv = select_reference_csv(extracted_dir, args.reference_csv)
    migration_dir = select_migration_dir(extracted_dir, args.migration_dir)
    output_dir = ensure_output_dir(args.output_dir or (extracted_dir / "dummy_data"))

    system_prompt = load_system_prompt(args.system_prompt_file)
    initial_prompt = args.initial_prompt_text
    theme = _derive_theme(args.theme, initial_prompt)

    graph: DependencyGraph = load_dependency_graph(reference_csv)
    templates = load_migration_templates(migration_dir)

    store = DataStore(graph)
    table_name_to_id = {
        table.table_name.strip().lower(): table_id for table_id, table in graph.tables.items()
    }

    agent = create_agent(args.agent)

    feedback_map: Dict[str, List[str]] = defaultdict(list)
    tables_to_generate: Optional[Set[str]] = None
    validator_attempts = 0

    while True:
        generation_ok = _run_generation_pass(
            graph,
            store,
            templates,
            agent,
            system_prompt,
            output_dir,
            rows=args.rows,
            theme=theme,
            initial_prompt=initial_prompt,
            target_table_ids=tables_to_generate,
            feedback_map=feedback_map,
        )

        if not generation_ok:
            return 1

        if not args.enable_validator_loop:
            print(f"Dummy data written to {output_dir}")
            print("Run 'python3 scripts/validate_migration.py <extracted_dir>' to verify the output.")
            return 0

        validator_attempts += 1
        validator_result = _invoke_validator(
            extracted_dir,
            output_dir,
            timeout=args.validator_timeout,
        )

        _print_validator_summary(validator_result)

        if validator_result.success and not validator_result.warnings:
            print("✅ Validator reported no outstanding issues.")
            print(f"Dummy data written to {output_dir}")
            return 0

        if validator_attempts >= args.max_validator_retries:
            print("Reached validator retry limit without a clean pass.")
            return 1

        tables_to_generate = _tables_to_retry(validator_result, table_name_to_id)
        tables_to_generate = {
            table_id
            for table_id in tables_to_generate
            if graph.tables.get(table_id) and graph.tables[table_id].table_name in templates
        }
        if not tables_to_generate:
            print("Validator produced warnings but no matching tables were found; aborting for manual review.")
            return 1

        feedback_map = _build_feedback_map(validator_result, tables_to_generate, graph)
        for table_id in tables_to_generate:
            store.clear_table(table_id)

        print(
            "Re-running generation for: "
            + ", ".join(sorted(graph.tables[tid].table_name for tid in tables_to_generate))
        )


def _run_generation_pass(
    graph: DependencyGraph,
    store: DataStore,
    templates: Dict[str, TableSchema],
    agent: AgentInterface,
    system_prompt: str,
    output_dir: Path,
    *,
    rows: int,
    theme: str,
    initial_prompt: Optional[str],
    target_table_ids: Optional[Set[str]] = None,
    feedback_map: Dict[str, List[str]] | None = None,
) -> bool:
    sequencer = GenerationSequencer(graph, store)

    template_tables = {name for name in templates}
    for table_id, table in graph.tables.items():
        if table.table_name not in template_tables:
            print(f"Skipping table without template: {table.table_name}")
            sequencer.mark_complete(table_id)

    if target_table_ids is not None:
        for table_id in graph.tables:
            if table_id not in target_table_ids:
                sequencer.mark_complete(table_id)

    if not sequencer.has_pending():
        return True

    active_feedback = feedback_map or {}

    while sequencer.has_pending():
        task = sequencer.next_task()
        if task is None:
            print("Sequencer stalled. Remaining tables may lack templates or dependencies.")
            return False

        schema = templates.get(task.table.table_name)
        if not schema:
            sequencer.mark_complete(task.table.table_id)
            continue

        context = AgentTaskContext(
            theme=theme,
            table_id=task.table.table_id,
            table_name=task.table.table_name,
            schema=schema,
            lookup_fields=task.lookup_fields,
            placeholders=task.placeholders,
            existing_rows=task.existing_rows,
            row_count=rows,
            validator_feedback=active_feedback.get(task.table.table_id, []),
            initial_prompt=initial_prompt,
        )

        try:
            agent_result = agent.generate_rows(context, system_prompt)
        except Exception as exc:  # pylint: disable=broad-except
            print(f"Agent error for table {task.table.table_name}: {exc}")
            sequencer.mark_failed(task.table.table_id)
            return False

        sanitized_rows, row_errors = sanitize_rows(schema, agent_result.rows)
        if row_errors:
            print(f"Validation errors for table {task.table.table_name}:")
            for error in row_errors:
                print(f"  - {error}")
            sequencer.mark_failed(task.table.table_id)
            return False

        store.record_rows(task.table.table_id, sanitized_rows)
        for field in task.lookup_fields:
            for row in sanitized_rows:
                store.ensure_lookup_value(field, row.get(field.name), source=task.table.table_name)

        write_table_csv(schema, sanitized_rows, output_dir)
        sequencer.mark_complete(task.table.table_id)
        active_feedback.pop(task.table.table_id, None)
        print(f"Generated data for table: {task.table.table_name}")

    return True


def _invoke_validator(
    extracted_dir: Path,
    output_dir: Path,
    *,
    timeout: int,
) -> ValidatorResult:
    print("Running migration validator to verify generated data...")
    return run_validator(
        extracted_dir,
        output_dir,
        timeout=timeout,
    )


def _print_validator_summary(result: ValidatorResult) -> None:
    print("--- Validator stdout ---")
    print(result.stdout.strip() or "<no output>")
    if result.stderr.strip():
        print("--- Validator stderr ---")
        print(result.stderr.strip())

    if result.warnings:
        print(f"Validator reported {len(result.warnings)} warning(s).")


def _tables_to_retry(
    result: ValidatorResult,
    table_name_lookup: Dict[str, str],
) -> Set[str]:
    tables: Set[str] = set()
    for warning in result.warnings:
        key = warning.table.strip().lower()
        table_id = table_name_lookup.get(key)
        if table_id:
            tables.add(table_id)

        target_table = _extract_target_table(warning.message)
        if target_table:
            target_key = target_table.strip().lower()
            target_id = table_name_lookup.get(target_key)
            if target_id:
                tables.add(target_id)
    return tables


def _extract_target_table(message: str) -> Optional[str]:
    marker = " not found in "
    if marker not in message:
        return None
    suffix = message.split(marker, 1)[1]
    target = suffix.split(".", 1)[0]
    return target.strip()


def _build_feedback_map(
    result: ValidatorResult,
    table_ids: Iterable[str],
    graph: DependencyGraph,
) -> Dict[str, List[str]]:
    target_ids = set(table_ids)
    feedback: Dict[str, List[str]] = defaultdict(list)

    name_lookup = {
        graph.tables[table_id].table_name.strip().lower(): table_id
        for table_id in target_ids
        if table_id in graph.tables
    }

    for warning in result.warnings:
        message = f"{warning.error_type}: {warning.message} (row {warning.row}, value={warning.value})"

        table_key = warning.table.strip().lower()
        table_id = name_lookup.get(table_key)
        if table_id:
            feedback[table_id].append(message)

        target_table = _extract_target_table(warning.message)
        if target_table:
            target_id = name_lookup.get(target_table.strip().lower())
            if target_id:
                feedback[target_id].append(message)

    return feedback


def main(argv: Optional[list] = None) -> int:
    parser = argparse.ArgumentParser()
    configure_parser(parser)
    return run_from_args(parser.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
