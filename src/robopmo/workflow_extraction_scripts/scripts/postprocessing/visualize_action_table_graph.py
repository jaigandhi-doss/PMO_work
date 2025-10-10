#!/usr/bin/env python3
"""Visualize table relationships for a single workflow action."""

import argparse
import sys
from pathlib import Path
from typing import Iterable

import matplotlib.pyplot as plt  # type: ignore
import networkx as nx  # type: ignore

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from robopmo.workflow_extraction import TableGraphBuilder  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render a PNG graph of table relationships within a single action.",
    )
    parser.add_argument(
        "action_json",
        help="Path to a single action JSON file",
    )
    parser.add_argument(
        "--data-model",
        dest="data_model",
        help="Optional path to complete_data_model.json for table names",
    )
    parser.add_argument(
        "--output",
        dest="output",
        help="Output PNG path (default: <action_json_parent>/<action_stem>_table_graph.png)",
    )
    parser.add_argument(
        "--include-read",
        action="store_true",
        help="Include read edges (TABLE_QUERY) in the visualization",
    )
    return parser.parse_args()


def build_graph(builder: TableGraphBuilder, include_read: bool, node_refs: Iterable[str]) -> nx.DiGraph:
    G = nx.DiGraph()

    edge_types = {"write", "trigger"}
    if include_read:
        edge_types.add("read")

    for source, target, edge in builder.dependency_pairs(include_edge_types=edge_types):
        G.add_edge(
            source,
            target,
            edge_type=edge.edge_type,
            action=edge.metadata.get("action_name"),
            workflow=edge.metadata.get("workflow_name"),
            step=edge.metadata.get("step_name"),
        )

    for node in node_refs:
        G.add_node(node)

    return G


def draw_graph(builder: TableGraphBuilder, G: nx.DiGraph, output_path: Path) -> None:
    if not G:
        raise ValueError("Graph is empty. Ensure the action includes steps referencing tables.")

    pos = nx.spring_layout(G, k=1.2 / max(len(G), 1) ** 0.5, seed=42)

    node_labels = {node: builder.get_table_label(node) for node in G.nodes}

    edge_colors = []
    for _, _, data in G.edges(data=True):
        if data.get("edge_type") == "write":
            edge_colors.append("#e74c3c")
        elif data.get("edge_type") == "trigger":
            edge_colors.append("#f39c12")
        else:
            edge_colors.append("#3498db")

    plt.figure(figsize=(14, 10))
    nx.draw_networkx_nodes(G, pos, node_size=450, node_color="#8e44ad", alpha=0.85)
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, arrows=True, alpha=0.75)
    nx.draw_networkx_labels(G, pos, labels=node_labels, font_size=8)

    edge_labels = {}
    for u, v, data in G.edges(data=True):
        label = data.get("step") or data.get("edge_type")
        action = data.get("action")
        if action and label:
            label = f"{action}: {label}"
        elif action:
            label = action
        edge_labels[(u, v)] = label

    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_color="#2c3e50", font_size=6)

    plt.axis("off")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def main() -> int:
    args = parse_args()

    action_path = Path(args.action_json).resolve()
    if not action_path.exists():
        raise FileNotFoundError(f"Action JSON not found: {action_path}")

    output_path = (
        Path(args.output).resolve()
        if args.output
        else action_path.parent / f"{action_path.stem}_table_graph.png"
    )
    if output_path.is_dir():
        output_path = output_path / f"{action_path.stem}_table_graph.png"

    builder = TableGraphBuilder()
    if args.data_model:
        builder.load_data_model(args.data_model)

    results = builder.build_from_action_file(str(action_path))
    node_refs = [node["key"] for node in results["nodes"]]

    G = build_graph(builder, include_read=args.include_read, node_refs=node_refs)
    draw_graph(builder, G, output_path)

    print(f"Action graph saved to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
