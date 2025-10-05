#!/usr/bin/env python3
"""
Regenerate HTML visualization from an already-extracted data model.

This is useful for testing HTML visualization improvements without
re-extracting the entire data model from the API.

Usage:
    python3 scripts/regenerate_html_visualization.py <extracted_data_model_dir>

Example:
    python3 scripts/regenerate_html_visualization.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304
"""

import sys
import os
from pathlib import Path

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

# Import standalone HTML generator (no API dependencies)
from html_generator import generate_interactive_html
from generate_subgraph_visualization import load_data_model


def main():
    """Main execution function."""

    args = sys.argv[1:]

    debug = False
    if "--debug" in args:
        debug = True
        args.remove("--debug")

    if len(args) < 1:
        print("Usage: python3 regenerate_html_visualization.py <extracted_data_model_dir> [--debug]")
        print("Example: python3 regenerate_html_visualization.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304 --debug")
        sys.exit(1)

    data_model_dir = args[0]

    # Verify directory exists
    if not Path(data_model_dir).exists():
        print(f"Error: Directory not found: {data_model_dir}", file=sys.stderr)
        sys.exit(1)

    # Verify complete_data_model.json exists
    json_path = Path(data_model_dir) / 'complete_data_model.json'
    if not json_path.exists():
        print(f"Error: complete_data_model.json not found in {data_model_dir}", file=sys.stderr)
        print("This script requires an already-extracted data model.", file=sys.stderr)
        sys.exit(1)

    print(f"Loading data model from: {data_model_dir}")

    # Load the data model
    try:
        data_model = load_data_model(data_model_dir)
    except Exception as e:
        print(f"Error loading data model: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"Loaded: {data_model.organization_name}")
    print(f"  {len(data_model.tables)} tables")
    print(f"  {len(data_model.get_all_relationships())} relationships")

    # Generate HTML
    print("\nGenerating interactive HTML visualization...")
    html_content = generate_interactive_html(data_model, debug=debug)

    # Save to visualizations directory
    viz_dir = Path(data_model_dir) / 'visualizations'
    viz_dir.mkdir(exist_ok=True)

    html_path = viz_dir / 'table_relationships_interactive.html'

    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"✓ Saved HTML visualization: {html_path}")
    print(f"\nOpen in browser: file://{html_path.absolute()}")
    print("\nNote: HTML visualization features depend on which git branch you're on:")
    print("  - improve-visualizations: Base version")
    print("  - feature/html-details-panel: + Details panel")
    print("  - feature/html-layout-persistence: + Layout save/load")
    print("  - feature/html-keyboard-shortcuts: + Keyboard controls")
    print("  - feature/html-visual-enhancements: + Smart highlighting")


if __name__ == "__main__":
    main()
