#!/usr/bin/env python3
"""Analyze workflow-driven table dependencies for a specific table or field."""

import argparse
import sys
from collections import deque
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from robopmo.workflow_extraction import TableGraphBuilder  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Report tables that can impact a target table/field via workflows.",
    )
    parser.add_argument(
        "extraction_dir",
        help="Path to extraction directory with action_index.json and action_jsons/",
    )
    parser.add_argument(
        "--data-model",
        dest="data_model",
        help="Optional path to complete_data_model.json for name enrichment",
    )
    parser.add_argument(
        "--table",
        dest="table",
        required=True,
        help="Target table identifier (UUID or slug; accepts Table:<slug> syntax)",
    )
    parser.add_argument(
        "--field",
        dest="field",
        help="Optional field identifier to focus on specific column impacts",
    )
    parser.add_argument(
        "--max-paths",
        type=int,
        default=10,
        help="Maximum number of indirect impact paths to display (default: 10)",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="Emit JSON payload instead of human-readable text",
    )
    return parser.parse_args()


def normalize_table(builder: TableGraphBuilder, table_ref: str) -> Optional[str]:
    return builder._normalize_table_ref(table_ref)  # pylint: disable=protected-access


def build_dependency_maps(builder: TableGraphBuilder, field_filter: Optional[str]) -> Dict[str, List[Dict]]:
    incoming: Dict[str, List[Dict]] = {}

    for source, target, edge in builder.dependency_pairs(include_edge_types={"write", "trigger"}):
        if field_filter and field_filter not in edge.metadata.get("fields", []):
            continue

        info = {
            "source": source,
            "target": target,
            "edge_type": edge.edge_type,
            "action_name": edge.metadata.get("action_name"),
            "action_id": edge.metadata.get("action_id"),
            "step_name": edge.metadata.get("step_name"),
            "step_type": edge.metadata.get("step_type"),
            "workflow_name": edge.metadata.get("workflow_name"),
            "workflow_id": edge.metadata.get("workflow_id"),
            "fields": edge.metadata.get("fields", []),
        }

        incoming.setdefault(target, []).append(info)

    return incoming


def bfs_upstream(
    incoming_map: Dict[str, List[Dict]],
    start: str,
    limit: int,
    seen: Optional[Set[str]] = None,
) -> List[List[Dict]]:
    if seen is None:
        seen = set()

    paths: List[List[Dict]] = []
    queue: deque = deque([(start, [])])
    seen.add(start)

    while queue and len(paths) < limit:
        table, path = queue.popleft()
        for edge_info in incoming_map.get(table, []):
            upstream = edge_info["source"]
            if upstream in seen:
                continue
            new_path = [edge_info] + path
            paths.append(new_path)
            seen.add(upstream)
            queue.append((upstream, new_path))
            if len(paths) >= limit:
                break

    return paths


def render_text_report(
    builder: TableGraphBuilder,
    target: str,
    incoming_edges: List[Dict],
    indirect_paths: List[List[Dict]],
    field_filter: Optional[str],
) -> None:
    target_label = builder.get_table_label(target)
    header = f"Impact analysis for table {target_label} ({target})"
    if field_filter:
        header += f" field {field_filter}"
    lines: List[str] = []
    lines.append(header)
    lines.append("=" * len(header))

    if not incoming_edges:
        lines.append("No direct workflow write/trigger impacts detected.")
    else:
        lines.append("Direct impacts:")
        for edge in incoming_edges:
            source_label = builder.get_table_label(edge["source"])
            lines.append(
                f"- {source_label} ({edge['source']}) -> {builder.get_table_label(target)} via {edge['step_type']}"
            )
            lines.append(
                f"    Workflow: {edge['workflow_name']} | Action: {edge['action_name']} | Step: {edge['step_name']}"
            )
            if edge["fields"]:
                lines.append(f"    Fields touched: {', '.join(edge['fields'])}")

    if indirect_paths:
        lines.append("")
        lines.append("Indirect upstream influences:")
        for idx, path in enumerate(indirect_paths, start=1):
            lines.append(f"Path {idx}:")
            for segment in reversed(path):
                lines.append(
                    f"  {builder.get_table_label(segment['source'])} -> {builder.get_table_label(segment['target'])}"
                    f" via {segment['step_type']} ({segment['workflow_name']} :: {segment['action_name']} :: {segment['step_name']})"
                )
    else:
        lines.append("")
        lines.append("No indirect upstream influences detected within search limit.")

    print("\n".join(lines))


def main() -> int:
    args = parse_args()

    extraction_dir = Path(args.extraction_dir).resolve()

    builder = TableGraphBuilder()
    if args.data_model:
        builder.load_data_model(args.data_model)

    builder.build_from_extraction_dir(str(extraction_dir))

    target_table = normalize_table(builder, args.table)
    if not target_table:
        raise ValueError(f"Unable to resolve target table reference: {args.table}")

    incoming_map = build_dependency_maps(builder, field_filter=args.field)
    incoming_edges = incoming_map.get(target_table, [])

    indirect_paths = bfs_upstream(incoming_map, target_table, limit=args.max_paths)

    if args.as_json:
        import json

        payload = {
            "target_table": target_table,
            "target_label": builder.get_table_label(target_table),
            "field": args.field,
            "direct_impacts": incoming_edges,
            "indirect_paths": indirect_paths,
        }
        print(json.dumps(payload, indent=2))
    else:
        render_text_report(builder, target_table, incoming_edges, indirect_paths, args.field)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
