#!/usr/bin/env python3
"""CLI tool to derive table dependency graphs from workflow extractions."""

import argparse
import csv
import json
from pathlib import Path

import sys

# Ensure src/ is on path
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from robopmo.workflow_extraction import TableGraphBuilder  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a table-level graph from a workflow extraction directory.",
    )
    parser.add_argument(
        "extraction_dir",
        help="Path to an extraction directory (containing action_index.json and action_jsons/)",
    )
    parser.add_argument(
        "--data-model",
        dest="data_model",
        help="Optional path to complete_data_model.json for table/name enrichment",
    )
    parser.add_argument(
        "--output-dir",
        dest="output_dir",
        help="Directory to write graph artifacts (defaults to extraction_dir)",
    )
    parser.add_argument(
        "--actions",
        nargs="*",
        help="Optional list of action IDs to include",
    )
    return parser.parse_args()


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_json(path: Path, payload) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)


def write_csv(path: Path, rows) -> None:
    if not rows:
        return
    fieldnames = sorted({key for row in rows for key in row.keys()})
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    args = parse_args()
    extraction_dir = Path(args.extraction_dir).resolve()
    output_dir = Path(args.output_dir).resolve() if args.output_dir else extraction_dir

    builder = TableGraphBuilder()

    if args.data_model:
        builder.load_data_model(args.data_model)

    action_filter = set(args.actions) if args.actions else None

    results = builder.build_from_extraction_dir(str(extraction_dir), action_filter=action_filter)
    adjacency_rows = builder.export_adjacency_rows()

    ensure_directory(output_dir)

    write_json(output_dir / "table_graph_nodes.json", results["nodes"])
    write_json(output_dir / "table_graph_edges.json", results["edges"])
    write_json(output_dir / "table_graph_summary.json", results["summary"])
    write_csv(output_dir / "table_graph_pairs.csv", adjacency_rows)

    print(
        f"Generated {len(results['nodes'])} table nodes and {len(results['edges'])} edges in {output_dir}",
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
