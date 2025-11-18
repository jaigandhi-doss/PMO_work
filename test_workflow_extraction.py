#!/usr/bin/env python3
"""
Test script for workflow extraction functionality.

This script tests the core workflow extraction modules without requiring
an active DOSS API connection or auth token.
"""

from robopmo.workflow_extraction import (
    WorkflowAPI,
    WorkflowDiscovery,
    WorkflowOutputGenerator,
    WorkflowParser,
    TableGraphBuilder,
)


def test_imports():
    """Test that all core modules can be imported."""
    print("✓ All core modules imported successfully")
    return True


def test_parser():
    """Test workflow parser functionality."""
    sample_config = {
        "tableId": "table-123",
        "table": "table-456",
        "selectionsData": {"tableId": "table-789"},
    }

    parser = WorkflowParser()
    tables = parser.extract_tables_from_config(sample_config)

    assert len(tables) == 2, f"Expected 2 tables, got {len(tables)}"
    print(f"✓ Parser test passed - found {len(tables)} table references")
    return True


def test_action_parser():
    """Test action JSON parsing."""
    sample_action = {
        "id": "action-1",
        "name": "Test Action",
        "steps": [
            {
                "id": "step-1",
                "type": "QUERY",
                "selectionsData": {"tableId": "products-table"},
            }
        ],
    }

    parser = WorkflowParser()
    parsed = parser.parse_action_json(sample_action)

    assert parsed["name"] == "Test Action"
    assert len(parsed["steps"]) == 1
    assert len(parsed["references"]["tables"]) == 1
    print("✓ Action parsing test passed")
    return True


def test_graph_builder():
    """Test table graph builder."""
    sample_action = {
        "id": "action-1",
        "name": "Update Products",
        "slug": "update-products",
        "workflow": {"id": "wf-1", "name": "Product Workflow"},
        "steps": [
            {"id": "step-1", "type": "QUERY", "selectionsData": {"tableId": "products"}},
            {
                "id": "step-2",
                "type": "UPDATE_TABLE_ROW",
                "selectionsData": {"tableId": "inventory"},
            },
        ],
    }

    builder = TableGraphBuilder()
    result = builder.build_from_action_payload(sample_action)

    assert result["summary"]["node_count"] == 2
    assert result["summary"]["edge_count"] == 2
    assert result["summary"]["read_edges"] == 1
    assert result["summary"]["write_edges"] == 1
    print(f"✓ Graph builder test passed - {result['summary']['node_count']} nodes, {result['summary']['edge_count']} edges")
    return True


def main():
    """Run all tests."""
    print("=" * 60)
    print("Workflow Extraction Module Tests")
    print("=" * 60)
    print()

    tests = [
        ("Module imports", test_imports),
        ("Config parser", test_parser),
        ("Action parser", test_action_parser),
        ("Graph builder", test_graph_builder),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            print(f"Testing {name}...")
            if test_func():
                passed += 1
            print()
        except Exception as e:
            print(f"✗ Test failed: {e}")
            print()
            failed += 1

    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    exit(main())
