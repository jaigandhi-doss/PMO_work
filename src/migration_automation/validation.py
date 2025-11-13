from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List


@dataclass(slots=True)
class ValidationIssue:
    table: str
    column: str
    code: str
    message: str
    row_number: str


def parse_validation_report(root: Path) -> Dict[str, List[ValidationIssue]]:
    """Parse validation_warnings.csv if it exists, grouped by table name."""

    warnings_path = root / "validation_warnings.csv"
    issues: Dict[str, List[ValidationIssue]] = {}
    if not warnings_path.exists():
        return issues

    with warnings_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            table = row.get("Table", "unknown")
            issue = ValidationIssue(
                table=table,
                column=row.get("Column", ""),
                code=row.get("Issue", ""),
                message=row.get("Details", ""),
                row_number=row.get("Row", ""),
            )
            issues.setdefault(table, []).append(issue)
    return issues
