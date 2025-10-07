"""Dummy data generation command wrapper."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from typing import Optional, Tuple

from dummy_data import cli as dummy_cli
from dummy_data.core.graph import load_dependency_graph
from dummy_data.core.schema_loader import load_migration_templates

from .migration import _templates_module


def register(subparsers) -> None:
    parser = subparsers.add_parser(
        "generate-dummy-data",
        help="Generate validated dummy data for an extracted organization",
    )
    parser.add_argument(
        "workspace",
        type=Path,
        help="Either the extracted org directory or its dummy_data workspace",
    )
    parser.add_argument(
        "--theme",
        help="Optional short description of the data theme (defaults to first line of the prompt)",
    )
    parser.add_argument(
        "--provider",
        choices=["manual", "openai", "agent"],
        default="agent",
        help="Generation backend to use (default: agent)",
    )
    parser.add_argument("--rows", type=int, default=5, help="Number of rows per table to target")
    parser.add_argument("--reference-csv", type=Path, help="Override tables_and_fields CSV path")
    parser.add_argument("--migration-dir", type=Path, help="Override data templates directory")
    parser.add_argument("--output-dir", type=Path, help="Directory for generated CSVs")
    parser.add_argument("--model", help="Model identifier for OpenAI or Claude Agent providers")
    parser.add_argument("--max-steps", type=int, help="Maximum agent steps (agent provider)")
    parser.add_argument("--agent-cli", help="Explicit Claude Agent SDK executable path")
    parser.add_argument("--launch", action="store_true", help="Launch Claude Agent SDK run immediately")
    parser.add_argument(
        "--skip-validation",
        action="store_true",
        help="Skip post-generation validation loop (manual provider)",
    )
    parser.set_defaults(handler=_run)


WORKSPACE_DIR_CANDIDATES = ("dummy_data", "dummy-data")
PROMPT_FILENAMES = (
    "Dummy Data Gen Prompt.md",
    "Dummy Data Gen Prompt.txt",
    "Dummy Data Prompt.md",
    "Dummy Data Prompt.txt",
)
CREATION_ORDER_FILENAME = "creation_order.txt"


def _resolve_prompt_file(directory: Path) -> Path:
    if not directory.exists() or not directory.is_dir():
        raise FileNotFoundError(f"Prompt directory not found: {directory}")

    matches = [path for path in (directory.iterdir()) if path.is_file() and path.name in PROMPT_FILENAMES]

    if not matches:
        raise FileNotFoundError(
            "Could not find a prompt file named "
            + " or ".join(PROMPT_FILENAMES)
            + f" in {directory}"
        )
    if len(matches) > 1:
        raise ValueError(
            f"Multiple prompt files found in {directory}. Keep only one of: {', '.join(PROMPT_FILENAMES)}"
        )

    return matches[0]


def _load_prompt_text(directory: Path) -> Tuple[Path, str]:
    prompt_path = _resolve_prompt_file(directory)
    prompt_text = prompt_path.read_text(encoding="utf-8").strip()
    return prompt_path, prompt_text


def _derive_theme(prompt_text: str, explicit: Optional[str]) -> str:
    if explicit:
        return explicit

    for line in prompt_text.splitlines():
        candidate = line.strip()
        if candidate:
            return candidate[:120]

    return "Custom Dummy Data"


def _locate_reference_csv(org_dir: Path) -> Path:
    preferred_names = [
        "Tables_and_Fields_Reference.csv",
        "tables_and_fields_reference.csv",
        "tables_and_fields.csv",
    ]

    for name in preferred_names:
        candidate = org_dir / name
        if candidate.exists():
            return candidate

    matches = sorted(org_dir.glob("*tables_and_fields*.csv"))
    if not matches:
        raise FileNotFoundError(f"No tables_and_fields reference CSV found in {org_dir}")
    return matches[0]


def _write_creation_order(reference_csv: Path, templates_dir: Path, workspace_dir: Path) -> Optional[Path]:
    try:
        graph = load_dependency_graph(reference_csv)
    except Exception:
        return None

    try:
        schemas = load_migration_templates(templates_dir)
    except FileNotFoundError:
        return None

    template_names = set(schemas.keys())
    if not template_names:
        return None

    id_to_name = {table_id: table.table_name for table_id, table in graph.tables.items()}
    name_to_id = {table.table_name: table_id for table_id, table in graph.tables.items()}

    ordered_names: list[str] = []
    cycle_note: Optional[str] = None
    try:
        topo_ids = graph.topological_order()
        for table_id in topo_ids:
            name = id_to_name.get(table_id)
            if name and name in template_names and name not in ordered_names:
                ordered_names.append(name)
    except ValueError as exc:
        cycle_note = str(exc)

    leftovers = [name for name in sorted(template_names) if name not in ordered_names]
    ordered_names.extend(leftovers)
    if not ordered_names:
        return None

    ordered_names = list(reversed(ordered_names))

    lines: list[str] = [
        "Creation Order for Dummy Data Population",
        "=======================================",
        "",
        "Populate tables in this order so that lookup sources are filled after their dependents.",
        "This ordering is the reverse of the typical upload order used during migrations.",
        "",
    ]

    for index, name in enumerate(ordered_names, 1):
        line = f"{index}. {name}"
        table_id = name_to_id.get(name)
        if table_id:
            deps = {
                id_to_name.get(dep)
                for dep in graph.dependencies_of(table_id)
                if id_to_name.get(dep) in template_names
            }
            deps.discard(None)
            if deps:
                line += f" (depends on: {', '.join(sorted(deps))})"
        lines.append(line)

    if cycle_note:
        lines.extend([
            "",
            "Note: Dependency cycles were detected while computing the order.",
            cycle_note,
        ])

    creation_path = workspace_dir / CREATION_ORDER_FILENAME
    creation_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return creation_path


def _detect_workspace(base_path: Path) -> Tuple[Path, Path]:
    resolved = base_path.resolve()
    if resolved.name in WORKSPACE_DIR_CANDIDATES:
        return resolved.parent, resolved

    if resolved.is_dir() and any((resolved / name).exists() for name in PROMPT_FILENAMES):
        return resolved.parent, resolved

    for candidate in WORKSPACE_DIR_CANDIDATES:
        maybe_workspace = resolved / candidate
        if maybe_workspace.exists():
            return resolved, maybe_workspace

    return resolved, resolved / WORKSPACE_DIR_CANDIDATES[0]


def _ensure_workspace(org_dir: Path, workspace_dir: Path) -> Tuple[Path, Path, Path, Optional[Path], bool]:
    workspace_dir.mkdir(parents=True, exist_ok=True)
    created = False

    existing_prompt = next((workspace_dir / name for name in PROMPT_FILENAMES if (workspace_dir / name).exists()), None)
    if existing_prompt is not None:
        prompt_path = existing_prompt
    else:
        prompt_path = workspace_dir / "Dummy Data Gen Prompt.md"
        prompt_path.write_text("", encoding="utf-8")
        created = True

    reference_copy = workspace_dir / "Tables_and_Fields_Reference.csv"
    if not reference_copy.exists():
        source = _locate_reference_csv(org_dir)
        shutil.copy2(source, reference_copy)
        created = True

    templates_dir = workspace_dir / "data_templates"
    legacy_dir = workspace_dir / "migration"
    if not templates_dir.exists():
        if legacy_dir.exists() and legacy_dir.is_dir():
            shutil.move(str(legacy_dir), str(templates_dir))
        else:
            templates_dir.mkdir(parents=True, exist_ok=True)
        created = True
    else:
        templates_dir.mkdir(parents=True, exist_ok=True)

    should_generate = not any(templates_dir.glob("*.csv"))
    if should_generate:
        templates_module = _templates_module()
        try:
            templates_module.create_migration_templates(org_dir, output_dir=templates_dir)
        except SystemExit as exc:  # pragma: no cover - reuse script behaviour
            raise RuntimeError("Failed to generate migration templates for dummy data workspace") from exc
        created = True

    creation_order_path = _write_creation_order(reference_copy, templates_dir, workspace_dir)

    return prompt_path, reference_copy, templates_dir, creation_order_path, created


def _validate_path_within_workspace(path: Path, workspace: Path, label: str, *, require_exists: bool = True) -> Path:
    resolved = path.resolve()
    if workspace not in resolved.parents and resolved != workspace:
        raise ValueError(f"{label} must be located inside the dummy_data workspace ({workspace})")
    if require_exists and not resolved.exists():
        raise FileNotFoundError(f"{label} path not found: {resolved}")
    return resolved


def _run(args) -> int:
    target_path: Path = args.workspace.resolve()
    org_dir, workspace_dir = _detect_workspace(target_path)

    if not org_dir.exists():
        raise FileNotFoundError(f"Extracted organization directory not found: {org_dir}")

    (
        prompt_path,
        reference_copy,
        templates_dir,
        creation_order_path,
        initialized,
    ) = _ensure_workspace(org_dir, workspace_dir)

    prompt_path, prompt_text = _load_prompt_text(workspace_dir)
    if not prompt_text:
        if initialized:
            print(f"Initialized dummy data workspace at {workspace_dir}.")
            print("- Created prompt template: Dummy Data Gen Prompt.md")
            print("- Copied tables_and_fields reference and generated data templates")
            if creation_order_path:
                print("- Generated creation_order.txt from dependency graph")
        message = (
            f"Prompt file {prompt_path} is empty. Fill it with instructions and rerun the command."
        )
        print(message)
        return 0 if initialized else 1

    theme_value = _derive_theme(prompt_text, args.theme)

    reference_csv = reference_copy
    templates_path = templates_dir

    if args.reference_csv:
        reference_csv = _validate_path_within_workspace(args.reference_csv, workspace_dir, "--reference-csv")
    if args.migration_dir:
        templates_path = _validate_path_within_workspace(args.migration_dir, workspace_dir, "--migration-dir")

    output_dir: Path = workspace_dir
    if args.output_dir:
        output_dir = _validate_path_within_workspace(
            args.output_dir, workspace_dir, "--output-dir", require_exists=False
        )
        output_dir.mkdir(parents=True, exist_ok=True)

    argv = [
        args.provider,
        str(workspace_dir),
        "--theme",
        theme_value,
        "--rows",
        str(args.rows),
        "--reference-csv",
        str(reference_csv),
        "--migration-dir",
        str(templates_path),
        "--output-dir",
        str(output_dir),
    ]

    if args.provider == "manual":
        argv.extend(["--agent", "claude"])
        if not args.skip_validation:
            argv.append("--enable-validator-loop")
    elif args.provider == "openai":
        if args.model:
            argv.extend(["--model", args.model])
    elif args.provider == "agent":
        if args.model:
            argv.extend(["--model", args.model])
        if args.max_steps:
            argv.extend(["--max-steps", str(args.max_steps)])
        if args.agent_cli:
            argv.extend(["--agent-cli", args.agent_cli])
        if args.launch:
            argv.append("--launch")
        if creation_order_path and creation_order_path.exists():
            argv.extend(["--creation-order", str(creation_order_path)])

    argv.extend(["--initial-prompt-text", prompt_text])

    return dummy_cli.main(argv)
