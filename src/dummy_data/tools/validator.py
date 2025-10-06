"""Utilities for invoking the migration validator as a reusable tool."""

from __future__ import annotations

import csv
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional


REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass
class ValidatorWarning:
    """Structured representation of a single validator warning row."""

    table: str
    row: str
    column: str
    error_type: str
    message: str
    value: str
    expected: str


@dataclass
class ValidatorResult:
    """Result payload returned from a validator invocation."""

    success: bool
    stdout: str
    stderr: str
    warnings: List[ValidatorWarning]
    warnings_path: Optional[Path]
    upload_order_path: Optional[Path]


def run_validator(
    extracted_dir: Path,
    output_dir: Path,
    *,
    python_executable: str | None = None,
    timeout: int = 600,
) -> ValidatorResult:
    """Execute the migration validator on a protected copy of ``extracted_dir``.

    Args:
        extracted_dir: Root extracted data model directory.
        output_dir: Directory where generation output (and copied reports) live.
        python_executable: Python binary to invoke (defaults to ``sys.executable``).
        timeout: Subprocess timeout in seconds.

    Returns:
        ValidatorResult containing status, logs, and parsed warnings.
    """

    python_executable = python_executable or sys.executable
    extracted_dir = extracted_dir.resolve()
    output_dir = output_dir.resolve()

    run_root = _prepare_run_directory(extracted_dir)

    process = subprocess.run(
        [python_executable, "scripts/validate_migration.py", str(run_root)],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout,
    )

    warnings_path = run_root / "validation_warnings.csv"
    upload_order_path = run_root / "upload_order_with_instructions.txt"

    warnings: List[ValidatorWarning] = []
    if warnings_path.exists():
        warnings = _load_warnings(warnings_path)

    # Copy validator artifacts back to the active output directory for inspection.
    output_dir.mkdir(parents=True, exist_ok=True)
    copied_warnings = _copy_if_exists(warnings_path, output_dir / "validation_warnings.csv")
    copied_upload_order = _copy_if_exists(
        upload_order_path, output_dir / "upload_order_with_instructions.txt"
    )

    return ValidatorResult(
        success=process.returncode == 0,
        stdout=process.stdout,
        stderr=process.stderr,
        warnings=warnings,
        warnings_path=copied_warnings,
        upload_order_path=copied_upload_order,
    )


def _prepare_run_directory(extracted_dir: Path) -> Path:
    """Create an isolated copy of ``extracted_dir`` for validation."""

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    sandbox_root = extracted_dir / "dummy_data" / ".validator_runs"
    sandbox_root.mkdir(parents=True, exist_ok=True)

    run_dir = sandbox_root / f"run_{timestamp}"
    shutil.copytree(
        extracted_dir,
        run_dir,
        dirs_exist_ok=False,
        ignore=shutil.ignore_patterns(".validator_runs"),
    )
    return run_dir


def _load_warnings(path: Path) -> List[ValidatorWarning]:
    warnings: List[ValidatorWarning] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            warnings.append(
                ValidatorWarning(
                    table=row.get("Table", ""),
                    row=row.get("Row", ""),
                    column=row.get("Column", ""),
                    error_type=row.get("Error Type", ""),
                    message=row.get("Message", ""),
                    value=row.get("Invalid Value", ""),
                    expected=row.get("Valid Options (sample)", ""),
                )
            )
    return warnings


def _copy_if_exists(source: Path, destination: Path) -> Optional[Path]:
    if not source.exists():
        return None
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    return destination
