# Lookup Cycle Detection Script

## Overview

`find_lookup_cycles.py` analyzes database table schemas to identify circular lookup relationships. It builds a directed graph where nodes represent (table, field) pairs and edges represent LOOKUP relationships between fields.

## Purpose

The script detects paths in the lookup graph that begin and end at the same table (though potentially different fields), which would indicate circular dependencies in the data model. Such cycles can cause referential integrity issues and infinite loops in data traversal.

## Usage

```bash
python3 find_lookup_cycles.py <organization_subdirectory_path>
```

Example:
```bash
python3 find_lookup_cycles.py "A_Bar_Above Data Model - 20250913_080929"
```

## How It Works

1. **Schema Loading**: Reads all JSON schema files from the `*_schemas` subdirectory within the specified organization folder

2. **Graph Construction**:
   - Nodes: (table_id, field_name) tuples
   - Edges: LOOKUP relationships from source field to target field
   - Extracts lookup information from the `lookupColumn` property in schema definitions

3. **Cycle Detection**: Uses breadth-first search (BFS) to find all paths starting from each node, identifying those that return to the same table

4. **Output**: Reports all discovered cycles with complete path details, showing each (table, field) pair in the cycle

## Input Format

Expects organization directories created by `retrieve_organization_data_model.py` containing:
- A `*_schemas/` subdirectory with JSON schema files
- Schema files named `table_<table_id>.json`
- Each schema containing lookup column definitions with target table and field information

## Output

- Summary statistics: number of tables, nodes, and edges in the graph
- Complete paths for any detected cycles
- If no cycles found, reports "No circular lookup paths found"

## Example Output

```
Analyzing lookup relationships in: A_Bar_Above Data Model - 20250913_080929
------------------------------------------------------------
Loaded 31 table schemas
Built graph with 51 nodes and 35 edges
------------------------------------------------------------

No circular lookup paths found.

Analysis complete.
```

## Testing Results

Testing on multiple organization data models (A_Bar_Above, Bootloader) found no circular dependencies, indicating well-designed schemas with proper hierarchical relationships (DAGs) rather than cycles.

## Additional Debug Tools

- `debug_lookups.py`: Lists all lookup relationships found in schemas
- `trace_longer_paths.py`: Traces all paths from a specific table to explore connectivity
- `find_lookup_cycles_debug.py`: Enhanced version with verbose output showing graph construction details

## Technical Notes

- Maximum path depth limited to 10 nodes to prevent infinite loops
- Uses BFS for complete path exploration
- Handles missing or incomplete lookup definitions gracefully
- Python 3.9+ compatible with no external dependencies