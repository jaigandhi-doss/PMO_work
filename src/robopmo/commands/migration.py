"""Migration workflow commands for PMOs."""

from __future__ import annotations

import argparse
import csv
import importlib
import importlib.util
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Optional

from data_discovery import DataDiscovery
from doss_api import DossAPI
from table_data_upload import CSVUploader


_GENERATE_MODULE = None
_VALIDATE_MODULE = None
_PREP_MODULE = None


def register(subparsers) -> None:
    migrate_parser = subparsers.add_parser(
        "migrate",
        help="Set up migration workspace and generate target schema templates",
    )
    migrate_parser.add_argument("org_dir", type=Path, help="Extracted organization directory")
    migrate_parser.add_argument(
        "--tables",
        nargs="*",
        help="Optional subset of table names to generate",
    )
    migrate_parser.set_defaults(handler=_run_migrate)

    regen_parser = subparsers.add_parser(
        "generate-migration-templates",
        help="Generate a fresh set of migration templates",
    )
    regen_parser.add_argument("org_dir", type=Path, help="Extracted organization directory")
    regen_parser.add_argument(
        "--tables",
        nargs="*",
        help="Optional subset of table names to generate",
    )
    regen_parser.set_defaults(handler=_run_generate_templates)

    validate_parser = subparsers.add_parser(
        "validate-migration",
        help="Validate migration data against the schema",
    )
    validate_parser.add_argument("org_dir", type=Path, help="Extracted organization directory")
    validate_parser.add_argument(
        "--autofix",
        action="store_true",
        help="Retry validation up to three times to allow automated fixes",
    )
    validate_parser.add_argument(
        "--max-attempts",
        type=int,
        default=3,
        help="Maximum validation attempts when --autofix is used",
    )
    validate_parser.set_defaults(handler=_run_validate)

    prep_parser = subparsers.add_parser(
        "prepare-for-upload",
        help="Clean migration CSVs for upload (removes type hints and markers)",
    )
    prep_parser.add_argument("org_dir", type=Path, help="Extracted organization directory")
    prep_parser.set_defaults(handler=_run_prepare)

    upload_parser = subparsers.add_parser(
        "upload-to-org",
        help="Upload prepared CSVs to a target organization",
    )
    upload_parser.add_argument("org_id", help="Target organization ID")
    upload_parser.add_argument(
        "--org-dir",
        type=Path,
        default=Path.cwd(),
        help="Extracted org directory (defaults to current directory)",
    )
    upload_parser.add_argument(
        "--directory",
        type=Path,
        help="Directory containing CSV files (defaults to migration/prepped_for_upload)",
    )
    upload_parser.set_defaults(handler=_run_upload)

    auto_upload_parser = subparsers.add_parser(
        "auto-upload",
        help="Complete automated upload workflow (validation, prep, upload with parent-child support)",
    )
    auto_upload_parser.add_argument(
        "migration_dir",
        type=Path,
        help="Migration subdirectory containing CSV files (e.g., Org_20251008/migration)",
    )
    auto_upload_parser.add_argument(
        "--org-id",
        help="Target organization ID (if different from source)",
    )
    auto_upload_parser.set_defaults(handler=_run_auto_upload)


def _load_script_module(name: str):
    try:
        return importlib.import_module(f"scripts.{name}")
    except ModuleNotFoundError:
        repo_root = Path(__file__).resolve()
        # walk up until we find a scripts directory
        for parent in [repo_root.parent, *repo_root.parents]:
            candidate = parent / "scripts" / f"{name}.py"
            if candidate.exists():
                spec = importlib.util.spec_from_file_location(f"robopmo.scripts.{name}", candidate)
                module = importlib.util.module_from_spec(spec)
                assert spec.loader is not None
                spec.loader.exec_module(module)
                return module
        raise


def _templates_module():
    global _GENERATE_MODULE
    if _GENERATE_MODULE is None:
        _GENERATE_MODULE = _load_script_module("generate_migration_templates")
    return _GENERATE_MODULE


def _validator_module():
    global _VALIDATE_MODULE
    if _VALIDATE_MODULE is None:
        _VALIDATE_MODULE = _load_script_module("validate_migration")
    return _VALIDATE_MODULE


def _prep_module():
    global _PREP_MODULE
    if _PREP_MODULE is None:
        _PREP_MODULE = _load_script_module("prep_migration_for_upload")
    return _PREP_MODULE


def _ensure_org_dir(path: Path) -> Path:
    resolved = path.resolve()
    if not resolved.exists():
        raise FileNotFoundError(f"Directory not found: {resolved}")
    return resolved


def _run_migrate(args) -> int:
    org_dir = _ensure_org_dir(args.org_dir)
    migration_root = org_dir / "migration"
    target_dir = migration_root / "target_schemas"
    source_dir = migration_root / "source_data"

    migration_root.mkdir(parents=True, exist_ok=True)
    target_dir.mkdir(exist_ok=True)
    source_dir.mkdir(exist_ok=True)

    overview = migration_root / "MIGRATIONOVERVIEW.md"
    if not overview.exists():
        overview.write_text("", encoding="utf-8")

    module = _templates_module()
    try:
        module.create_migration_templates(org_dir, output_dir=target_dir, specific_tables=args.tables)
    except SystemExit as exc:  # pragma: no cover - reuse script behaviour
        return exc.code or 1

    print(f"Migration workspace ready under {migration_root}")
    return 0


def _run_generate_templates(args) -> int:
    org_dir = _ensure_org_dir(args.org_dir)
    migration_root = org_dir / "migration"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fresh_dir = migration_root / "fresh_migration_templates" / timestamp
    fresh_dir.mkdir(parents=True, exist_ok=True)

    module = _templates_module()
    try:
        module.create_migration_templates(org_dir, output_dir=fresh_dir, specific_tables=args.tables)
    except SystemExit as exc:
        return exc.code or 1

    print(f"Fresh templates written to {fresh_dir}")
    return 0


def _run_validate(args) -> int:
    org_dir = _ensure_org_dir(args.org_dir)
    module = _validator_module()

    attempts = args.max_attempts if args.autofix else 1
    for attempt in range(1, attempts + 1):
        validator = module.MigrationValidator(str(org_dir))
        success = validator.run()

        if not success:
            if args.autofix and attempt < attempts:
                print("Validation encountered errors; retrying after automated adjustments...")
                continue
            return 1

        if getattr(validator, "validation_errors", []):
            if args.autofix and attempt < attempts:
                print("Warnings detected; attempting another pass to resolve them...")
                continue
            print("Validation completed with warnings. Review validation_warnings.csv for details.")
            return 1

        print("Validation completed with no outstanding issues.")
        return 0

    return 1


def _run_prepare(args) -> int:
    org_dir = _ensure_org_dir(args.org_dir)
    migration_root = org_dir / "migration"
    source_dir = migration_root / "target_schemas"
    if not source_dir.exists():
        source_dir = migration_root
    prepped_dir = migration_root / "prepped_for_upload"
    prepped_dir.mkdir(parents=True, exist_ok=True)

    module = _prep_module()
    csv_files = sorted(source_dir.glob("*.csv"))
    if not csv_files:
        print(f"No CSV files found in {source_dir}")
        return 1

    success = True
    for csv_file in csv_files:
        output_path = prepped_dir / csv_file.name
        ok, message = module.clean_csv_file(csv_file, output_path)
        prefix = "✓" if ok else "✗"
        print(f"{prefix} {csv_file.name}: {message}")
        success = success and ok

    print(f"Prepped files ready under {prepped_dir}")
    return 0 if success else 1


def _run_upload(args) -> int:
    org_dir = _ensure_org_dir(args.org_dir)
    csv_dir = args.directory.resolve() if args.directory else None
    default_prepped = org_dir / "migration" / "prepped_for_upload"
    default_target = org_dir / "migration" / "target_schemas"

    if csv_dir is None:
        csv_dir = default_prepped if default_prepped.exists() else default_target

    if not csv_dir.exists():
        raise FileNotFoundError(f"CSV directory not found: {csv_dir}")

    csv_files = list(csv_dir.glob("*.csv"))
    if not csv_files:
        print(f"No CSV files found in {csv_dir}")
        return 1

    order = _read_upload_order(org_dir)
    upload_queue = _build_upload_queue(csv_dir, order)

    api = DossAPI()
    discovery = DataDiscovery(api)
    print("Discovering tables in target organization...")
    data_model = discovery.discover_all_tables(args.org_id, fetch_schemas=False)
    name_to_id = {table.name.lower(): table.id for table in data_model.tables.values() if table.name}

    uploader = CSVUploader(api.auth_token)

    for table_name, csv_path in upload_queue:
        table_id = name_to_id.get(table_name.lower())
        if not table_id:
            print(f"Skipping {table_name}: table not found in target org")
            continue

        if _is_empty_csv(csv_path):
            print(f"Skipping {csv_path.name}: no data rows")
            continue

        try:
            uploader.upload_csv_file(table_id, str(csv_path))
        except Exception as exc:  # pragma: no cover - network interaction
            print(f"Upload failed for {table_name}: {exc}")
            return 1

    print("Upload process completed.")
    return 0


def _run_auto_upload(args) -> int:
    from datetime import datetime
    from ..utils import infer_org_directory
    from ..auto_upload_orchestrator import AutoUploadOrchestrator

    migration_dir = _ensure_org_dir(args.migration_dir)

    # Infer organization directory from migration subdirectory
    try:
        org_dir = infer_org_directory(migration_dir)
        print(f"Inferred organization directory: {org_dir}")
    except FileNotFoundError as e:
        print(f"Error: {e}")
        return 1

    # Create timestamped output directory
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = org_dir / f"upload_{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Initialize orchestrator
    orchestrator = AutoUploadOrchestrator(
        migration_dir=migration_dir,
        org_dir=org_dir,
        output_dir=output_dir,
        target_org_id=args.org_id,
    )

    # Run the full workflow
    report = orchestrator.run_full_workflow()

    # Print summary
    print(f"\n{'='*80}")
    print(f"AUTO-UPLOAD COMPLETED")
    print(f"{'='*80}")
    print(f"Status: {'✓ SUCCESS' if report.success else '✗ FAILED'}")
    print(f"Duration: {report.duration_seconds:.1f} seconds")
    print(f"")
    print(f"Tables uploaded: {len(report.uploaded_tables)}")
    print(f"Tables failed: {len(report.failed_tables)}")
    print(f"Tables skipped: {len(report.skipped_tables)}")
    print(f"")
    print(f"Full report saved to: {output_dir / 'UPLOAD_SUMMARY.txt'}")
    print(f"Output directory: {output_dir}")
    print(f"{'='*80}\n")

    return 0 if report.success else 1


def _read_upload_order(org_dir: Path) -> List[str]:
    order_file = org_dir / "upload_order_with_instructions.txt"
    if not order_file.exists():
        return []

    pattern = re.compile(r"^\s*(\d+)\.\s+(.+?)\s*(?:\[.*)?$")
    order: List[str] = []
    for line in order_file.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match:
            name = match.group(2).strip()
            name = re.sub(r"\s*\[.*", "", name).strip()
            if name:
                order.append(name)
    return order


def _build_upload_queue(csv_dir: Path, order: Iterable[str]) -> List[tuple[str, Path]]:
    files = {f.stem.lower(): f for f in csv_dir.glob("*.csv")}
    queue: List[tuple[str, Path]] = []

    def resolve(name: str) -> Optional[Path]:
        sanitized = _sanitize_for_lookup(name)
        return files.get(sanitized.lower())

    used = set()
    for table_name in order:
        path = resolve(table_name)
        if path:
            queue.append((table_name, path))
            used.add(path)

    for stem, path in files.items():
        if path not in used:
            queue.append((path.stem, path))

    return queue


def _sanitize_for_lookup(name: str) -> str:
    sanitized = re.sub(r"[<>:\"/\\|?*]", "_", name)
    sanitized = sanitized.strip(" .")
    return sanitized


def _is_empty_csv(path: Path) -> bool:
    with path.open("r", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        try:
            next(reader)  # header
        except StopIteration:
            return True
        for row in reader:
            if any(cell.strip() for cell in row):
                return False
    return True
