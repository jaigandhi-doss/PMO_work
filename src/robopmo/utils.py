"""Shared helpers for CLI commands."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from csv_generator import CSVGenerator
from html_generator import generate_interactive_html


def sanitize_filename(name: str) -> str:
    replacements = {
        "/": "-",
        "\\": "-",
        ":": "-",
        "*": "",
        "?": "",
        '"': "",
        "<": "",
        ">": "",
        "|": "",
    }
    for old, new in replacements.items():
        name = name.replace(old, new)
    return name.strip().replace(" ", "_")


def write_reference_csv(data_model, output_path: Path) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    return CSVGenerator.generate_complete_csv(data_model, str(output_path))


def write_complete_model_json(data_model, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(data_model.to_dict(), handle, indent=2)


def generate_dot_graph(data_model) -> str:
    lines: list[str] = ["digraph DataModel {"]
    lines.append("  rankdir=LR;")
    lines.append("  node [shape=box];")

    for table in data_model.tables.values():
        color = "lightblue" if not table.is_child_table else "peachpuff"
        label = f"{table.name}\\n({len(table.columns)} fields)"
        lines.append(f'  "{table.id}" [label="{label}", fillcolor={color}, style=filled];')

    for rel in data_model.get_lookup_relationships():
        lines.append(
            f'  "{rel.source_table_id}" -> "{rel.target_table_id}" '
            f'[label="{rel.source_column_name}", color=blue];'
        )

    for rel in data_model.get_parent_child_relationships():
        lines.append(
            f'  "{rel.source_table_id}" -> "{rel.target_table_id}" '
            f'[label="child of", color=red, style=dashed];'
        )

    lines.append("}")
    return "\n".join(lines)


def write_visualizations(data_model, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    html_path = output_dir / "table_relationships.html"
    html_path.write_text(generate_interactive_html(data_model), encoding="utf-8")

    dot_path = output_dir / "table_relationships.dot"
    dot_path.write_text(generate_dot_graph(data_model), encoding="utf-8")

    dot_exe = shutil.which("dot")

    if dot_exe:
        png_path = output_dir / "table_relationships.png"
        try:
            subprocess.run([dot_exe, "-Tpng", str(dot_path), "-o", str(png_path)], check=True, capture_output=True)
        except subprocess.CalledProcessError:
            pass


def dump_schemas(data_model, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for table in data_model.tables.values():
        if not table.raw_schema:
            continue
        filename = f"table_{sanitize_filename(table.name)}_{table.id}.json"
        path = directory / filename
        with path.open("w", encoding="utf-8") as handle:
            json.dump(table.raw_schema, handle, indent=2)


def write_enum_analysis(enum_extractor, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    enum_extractor.export_to_csv(str(directory / "enum_fields.csv"))
    enum_extractor.export_to_json(str(directory / "enum_fields.json"))


def infer_org_directory(path: Path) -> Path:
    """
    Infer the organization root directory from a subdirectory path.

    Walks up the directory tree looking for Tables_and_Fields_Reference.csv
    or tables_and_fields_reference.csv (case-insensitive match).

    Args:
        path: Starting path (could be migration/, prepped_to_migrate/, etc.)

    Returns:
        Path to the organization root directory

    Raises:
        FileNotFoundError: If no org directory found within reasonable depth
    """
    current = path.resolve()

    # Check if the path itself is the org directory
    for candidate_name in ["Tables_and_Fields_Reference.csv", "tables_and_fields_reference.csv"]:
        if (current / candidate_name).exists():
            return current

    # Walk up the tree (max 5 levels to avoid going too far)
    for _ in range(5):
        current = current.parent

        # Check for the reference CSV (case-insensitive)
        for candidate_name in ["Tables_and_Fields_Reference.csv", "tables_and_fields_reference.csv"]:
            if (current / candidate_name).exists():
                return current

        # Stop at filesystem root
        if current.parent == current:
            break

    raise FileNotFoundError(
        f"Could not infer organization directory from {path}. "
        f"No Tables_and_Fields_Reference.csv found in parent directories."
    )
