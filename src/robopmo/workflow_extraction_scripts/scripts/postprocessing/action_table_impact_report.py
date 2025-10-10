#!/usr/bin/env python3
"""Summarize table impacts within a single workflow action."""

import argparse
import sys
from collections import deque
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from robopmo.workflow_extraction import TableGraphBuilder  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Report direct and indirect table impacts for a single action JSON payload.",
    )
    parser.add_argument(
        "action_json",
        help="Path to a single action JSON file",
    )
    parser.add_argument(
        "--data-model",
        dest="data_model",
        help="Optional path to complete_data_model.json for name enrichment",
    )
    parser.add_argument(
        "--table",
        dest="table",
        help="Optional target table identifier (UUID or Table:<slug>). If omitted, all impacted tables are reported.",
    )
    parser.add_argument(
        "--field",
        dest="field",
        help="Optional field identifier to filter impacts",
    )
    parser.add_argument(
        "--max-paths",
        type=int,
        default=10,
        help="Maximum number of indirect paths to display per table (default: 10)",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="Emit JSON payload instead of formatted text",
    )
    return parser.parse_args()


def normalize_table(builder: TableGraphBuilder, table_ref: str) -> Optional[str]:
    return builder._normalize_table_ref(table_ref)  # pylint: disable=protected-access


def build_incoming_map(builder: TableGraphBuilder, field_filter: Optional[str]) -> Dict[str, List[Dict]]:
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


def bfs_upstream(incoming_map: Dict[str, List[Dict]], start: str, limit: int) -> List[List[Dict]]:
    paths: List[List[Dict]] = []
    queue: deque = deque([(start, [])])
    visited: Set[str] = {start}

    while queue and len(paths) < limit:
        table, path = queue.popleft()
        for edge_info in incoming_map.get(table, []):
            upstream = edge_info["source"]
            if upstream in visited:
                continue
            new_path = [edge_info] + path
            paths.append(new_path)
            visited.add(upstream)
            queue.append((upstream, new_path))
            if len(paths) >= limit:
                break

    return paths


def render_report(
    builder: TableGraphBuilder,
    target: str,
    incoming_edges: List[Dict],
    indirect_paths: List[List[Dict]],
    field_filter: Optional[str],
) -> str:
    lines: List[str] = []
    target_label = builder.get_table_label(target)
    header = f"Impact analysis for table {target_label} ({target})"
    if field_filter:
        header += f" field {field_filter}"
    lines.append(header)
    lines.append("=" * len(header))

    if not incoming_edges:
        lines.append("No direct workflow impacts detected in this action.")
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

    return "\n".join(lines)


def main() -> int:
    args = parse_args()

    action_path = Path(args.action_json).resolve()
    if not action_path.exists():
        raise FileNotFoundError(f"Action JSON not found: {action_path}")

    builder = TableGraphBuilder()
    if args.data_model:
        builder.load_data_model(args.data_model)

    builder.build_from_action_file(str(action_path))

    incoming_map = build_incoming_map(builder, field_filter=args.field)

    if not incoming_map:
        message = "No write or trigger impacts detected within this action."
        print(message if not args.as_json else f'{{"message": "{message}"}}')
        return 0

    targets: Iterable[str]
    if args.table:
        target = normalize_table(builder, args.table)
        if not target:
            raise ValueError(f"Unable to resolve table reference: {args.table}")
        targets = [target]
    else:
        targets = sorted(incoming_map.keys())

    reports = []
    json_payload = []

    for target in targets:
        incoming_edges = incoming_map.get(target, [])
        indirect_paths = bfs_upstream(incoming_map, target, limit=args.max_paths)

        if args.as_json:
            json_payload.append(
                {
                    "target_table": target,
                    "target_label": builder.get_table_label(target),
                    "field": args.field,
                    "direct_impacts": incoming_edges,
                    "indirect_paths": indirect_paths,
                }
            )
        else:
            reports.append(
                render_report(builder, target, incoming_edges, indirect_paths, args.field)
            )

    if args.as_json:
        import json

        print(json.dumps(json_payload, indent=2))
    else:
        print("\n\n".join(reports))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
