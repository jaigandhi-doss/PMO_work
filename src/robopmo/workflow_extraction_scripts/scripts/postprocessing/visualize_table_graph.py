#!/usr/bin/env python3
"""Visualize workflow table relationships using NetworkX and Matplotlib."""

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
        description="Generate a visual graph of table relationships derived from workflow extractions.",
    )
    parser.add_argument(
        "extraction_dir",
        help="Path to extraction directory containing action_index.json and action_jsons/",
    )
    parser.add_argument(
        "--data-model",
        dest="data_model",
        help="Optional path to complete_data_model.json for name enrichment",
    )
    parser.add_argument(
        "--output",
        dest="output",
        default="table_graph.png",
        help="Path for the rendered PNG (defaults to table_graph.png in extraction directory)",
    )
    parser.add_argument(
        "--include-read",
        action="store_true",
        help="Include read edges (TABLE_QUERY) in the visualization",
    )
    parser.add_argument(
        "--max-nodes",
        type=int,
        help="Optional limit on number of nodes to display (selects by degree)",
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

    # Ensure isolated nodes (with only read edges skipped) still appear
    for node in node_refs:
        G.add_node(node)

    return G


def trim_graph(G: nx.DiGraph, max_nodes: int) -> nx.DiGraph:
    if len(G) <= max_nodes:
        return G
    # Select nodes with highest degree
    degree_sorted = sorted(G.degree, key=lambda item: item[1], reverse=True)
    keep = {node for node, _ in degree_sorted[:max_nodes]}
    return G.subgraph(keep).copy()


def draw_graph(builder: TableGraphBuilder, G: nx.DiGraph, output_path: Path) -> None:
    if not G:
        raise ValueError("Graph is empty. Ensure extraction directory contains workflow steps with table references.")

    pos = nx.spring_layout(G, k=2 / max(len(G), 1) ** 0.5, seed=42)

    node_labels = {node: builder.get_table_label(node) for node in G.nodes}

    edge_colors = []
    for _, _, data in G.edges(data=True):
        if data.get("edge_type") == "write":
            edge_colors.append("#e74c3c")
        elif data.get("edge_type") == "trigger":
            edge_colors.append("#f39c12")
        else:
            edge_colors.append("#3498db")

    plt.figure(figsize=(18, 12))
    nx.draw_networkx_nodes(G, pos, node_size=500, node_color="#2ecc71", alpha=0.85)
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, arrows=True, alpha=0.7)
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
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_color="#555", font_size=6)

    plt.axis("off")
    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def main() -> int:
    args = parse_args()

    extraction_dir = Path(args.extraction_dir).resolve()
    output_path = Path(args.output).resolve()
    if output_path.is_dir():
        output_path = output_path / "table_graph.png"

    builder = TableGraphBuilder()
    if args.data_model:
        builder.load_data_model(args.data_model)

    results = builder.build_from_extraction_dir(str(extraction_dir))
    node_refs = [node["key"] for node in results["nodes"]]

    G = build_graph(builder, include_read=args.include_read, node_refs=node_refs)

    if args.max_nodes:
        G = trim_graph(G, args.max_nodes)

    draw_graph(builder, G, output_path)

    print(f"Graph visualization saved to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
