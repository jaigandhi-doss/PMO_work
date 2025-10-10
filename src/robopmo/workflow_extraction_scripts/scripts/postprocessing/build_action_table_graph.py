#!/usr/bin/env python3
"""Build table graph artifacts for a single workflow action."""

import argparse
import csv
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from robopmo.workflow_extraction import TableGraphBuilder  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build table-level graph artifacts for a single action JSON payload.",
    )
    parser.add_argument(
        "action_json",
        help="Path to a single action JSON file (as produced in action_jsons/)",
    )
    parser.add_argument(
        "--data-model",
        dest="data_model",
        help="Optional path to complete_data_model.json for table name enrichment",
    )
    parser.add_argument(
        "--output-dir",
        dest="output_dir",
        help="Directory for generated artifacts (default: <action_json_parent>/<action_stem>_graph)",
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

    action_path = Path(args.action_json).resolve()
    if not action_path.exists():
        raise FileNotFoundError(f"Action JSON not found: {action_path}")

    output_dir = (
        Path(args.output_dir).resolve()
        if args.output_dir
        else action_path.parent / f"{action_path.stem}_graph"
    )

    builder = TableGraphBuilder()
    if args.data_model:
        builder.load_data_model(args.data_model)

    results = builder.build_from_action_file(str(action_path))
    adjacency_rows = builder.export_adjacency_rows()

    ensure_directory(output_dir)

    write_json(output_dir / "action_table_graph_nodes.json", results["nodes"])
    write_json(output_dir / "action_table_graph_edges.json", results["edges"])
    write_json(output_dir / "action_table_graph_summary.json", results["summary"])
    write_csv(output_dir / "action_table_graph_pairs.csv", adjacency_rows)

    print(
        f"Generated {results['summary']['node_count']} tables and {results['summary']['edge_count']} edges for action",
    )
    print(f"Artifacts written to {output_dir}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
