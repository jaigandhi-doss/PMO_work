#!/usr/bin/env python3
"""Generate standardized HTML fixtures for visualization debugging."""

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_PATH = ROOT / "src"

if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from data_model import Column, DataModel, Table
from html_generator import generate_interactive_html
from generate_subgraph_visualization import load_data_model


def build_single_node_model() -> DataModel:
    model = DataModel("fixture-single", "Fixture: Single Node")
    table = Table(id="T1", name="Single Table")
    model.add_table(table)
    return model


def build_five_node_model() -> DataModel:
    model = DataModel("fixture-five", "Fixture: Five Nodes")

    tables = [
        Table(id="T1", name="Inventory"),
        Table(id="T2", name="SKUs"),
        Table(id="T3", name="Sales Orders"),
        Table(id="T4", name="Sales Order Lines", parent_table_id="T3", parent_table_name="Sales Orders"),
        Table(id="T5", name="Vendors"),
    ]

    lookup_columns = {
        "T1": [
            Column(id="C1", name="SKU", type="LOOKUP", lookup_table_id="T2", lookup_table_name="SKUs"),
            Column(id="C2", name="Vendor", type="LOOKUP", lookup_table_id="T5", lookup_table_name="Vendors"),
        ],
        "T2": [
            Column(id="C3", name="Default Vendor", type="LOOKUP", lookup_table_id="T5", lookup_table_name="Vendors"),
        ],
        "T3": [
            Column(id="C4", name="Customer", type="LOOKUP", lookup_table_id="T5", lookup_table_name="Vendors"),
        ],
        "T4": [
            Column(id="C5", name="SKU", type="LOOKUP", lookup_table_id="T2", lookup_table_name="SKUs"),
        ],
    }

    for table in tables:
        table.columns.extend(lookup_columns.get(table.id, []))
        model.add_table(table)

    return model


def ensure_output_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_html_fixture(model: DataModel, output_path: Path, debug: bool) -> None:
    html = generate_interactive_html(model, debug=debug)
    output_path.write_text(html, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate HTML fixtures for visualization debugging.")
    parser.add_argument("--data-model", required=True, help="Path to extracted data model directory for full fixture.")
    parser.add_argument("--output-dir", default="tests/html_fixtures", help="Directory to write HTML fixtures.")
    parser.add_argument("--release", action="store_true", help="Disable debug instrumentation in generated HTML.")
    args = parser.parse_args()

    data_model_dir = Path(args.data_model)
    output_dir = Path(args.output_dir)

    if not data_model_dir.exists():
        parser.error(f"Data model directory not found: {data_model_dir}")

    ensure_output_dir(output_dir)

    debug = not args.release

    fixtures = [
        (build_single_node_model(), output_dir / "fixture_single_node.html"),
        (build_five_node_model(), output_dir / "fixture_five_nodes.html"),
    ]

    for model, path in fixtures:
        write_html_fixture(model, path, debug)

    full_model = load_data_model(str(data_model_dir))
    write_html_fixture(full_model, output_dir / "fixture_full_dataset.html", debug)

    print(f"Generated fixtures in {output_dir}")


if __name__ == "__main__":
    main()
