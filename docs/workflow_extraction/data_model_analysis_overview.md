# Data Model Analysis Tool - Technical Overview

## Purpose and Architecture

The Data Model Analysis tool is a Python-based system designed to extract and visualize the complete data model of a DOSS organization. It systematically discovers all tables, fields, and relationships through GraphQL API queries, then generates both human-readable documentation and machine-processable outputs.

## Core Functionality

### Main Entry Point
The primary script `retrieve_complete_data_model.py` orchestrates the entire extraction process:

1. **Authentication** - Retrieves auth token from environment variable, `.env` file, or `config.json`
2. **Organization Discovery** - Fetches organization details
3. **Table Discovery** - Recursively discovers all tables including child tables
4. **Schema Extraction** - Retrieves full RJSF schemas for each table
5. **Relationship Mapping** - Identifies all three key relationship types
6. **Output Generation** - Creates CSV, JSON, and visualization files

### Key Relationships Captured

The tool identifies three fundamental relationship types in DOSS:

1. **TABLE_LOOKS_UP_TO(A, B)** - Table A contains a field that references Table B
   - Detected by examining columns with type "LOOKUP" or "ARRAY<LOOKUP>"
   - Captures source field, target table, and target field information

2. **IS_CHILD_OF(A, B)** - Table A is a child table of Table B
   - Child tables have exactly one parent and cannot have children themselves
   - Discovered through `table.childTables` and `table.parentTable` fields in GraphQL responses

3. **ON_WORKSPACE(A, B)** - Table A appears on Table B's workspace
   - Discovered through the `workspaces(organizationId:)` query
   - Examines workspace views to find tables displayed on other tables' workspaces

## GraphQL API Interaction Details

### Authentication
All API requests use Bearer token authentication:
```python
headers = {
    "Authorization": f"Bearer {auth_token}",
    "Content-Type": "application/json"
}
```

### Key GraphQL Queries

#### 1. Organization Information
```graphql
query getOrganization($organizationId: ID!) {
  organization(organizationId: $organizationId) {
    id
    name
  }
}
```
- **Purpose**: Retrieve organization name for labeling outputs
- **Input**: Organization ID (UUID)
- **Returns**: Organization metadata

#### 2. Top-Level Tables List
```graphql
query getTables($organizationId: ID!) {
  tables(organizationId: $organizationId) {
    id
    name
    columns {
      id
      name
    }
  }
}
```
- **Purpose**: Discover all top-level (non-child) tables
- **Input**: Organization ID
- **Returns**: Array of tables with basic column info
- **Note**: This only returns top-level tables; child tables must be discovered separately

#### 3. Table Detail with Children
```graphql
query getTable($tableId: ID!) {
  table(tableId: $tableId) {
    id
    name
    columns {
      id
      name
      type
      innerType
      isNullable
      lookupColumn {
        id
        name
        type
        table {
          id
          name
        }
      }
      lookupColumnGroup {
        id
        lookupTable {
          id
          name
        }
        columns {
          id
          name
        }
      }
    }
    childTables {
      id
      name
    }
    parentTable {
      id
      name
    }
  }
}
```
- **Purpose**: Get detailed table information including relationships
- **Input**: Table ID
- **Returns**: Complete table details with:
  - All columns with types and lookup information
  - Child tables list (critical for recursive discovery)
  - Parent table reference (if this is a child table)
- **Key Fields**:
  - `columns.lookupColumn`: Direct lookup relationship
  - `columns.lookupColumnGroup`: Group lookup relationship
  - `childTables`: Array of child table references
  - `parentTable`: Parent table reference if child

#### 4. Full Table Schema (RJSF)
```graphql
query downloadTableJson($tableId: ID!) {
  downloadTableJson(tableId: $tableId)
}
```
- **Purpose**: Retrieve complete RJSF (React JSON Schema Form) definition
- **Input**: Table ID
- **Returns**: JSON string containing full schema with:
  - Detailed field definitions
  - Validation rules
  - UI hints
  - Lookup configurations
- **Note**: Response is a stringified JSON that needs parsing

#### 5. Workspace Relationships
```graphql
query getWorkspaces($organizationId: ID) {
  workspaces(organizationId: $organizationId) {
    id
    table {
      id
      name
    }
    views {
      id
      viewableObjectType
      table {
        id
        name
      }
    }
  }
}
```
- **Purpose**: Discover which tables appear on other tables' workspaces
- **Input**: Organization ID
- **Returns**: All workspaces with their views
- **Key Logic**:
  - `table`: The table that owns this workspace
  - `views`: Objects displayed on this workspace
  - When `viewableObjectType == "TABLE"`, the view's table appears on the owner's workspace

#### 6. Workspace Detail (Optional)
```graphql
query getWorkspace($workspaceId: ID!) {
  workspaceWithChildren(workspaceId: $workspaceId) {
    workspace {
      id
      table {
        id
        name
      }
      views {
        id
        viewableObjectType
        table {
          id
          name
        }
      }
    }
    childWorkspaces {
      id
      table {
        id
        name
      }
      views {
        id
        viewableObjectType
        table {
          id
          name
        }
      }
    }
  }
}
```
- **Purpose**: Get detailed workspace information including child workspaces
- **Input**: Workspace ID
- **Returns**: Workspace hierarchy with all views

### Discovery Algorithm

#### Child Table Discovery
The tool uses a breadth-first search approach:

1. Start with top-level tables from `tables(organizationId:)`
2. For each table, call `table(tableId:)` to get child tables
3. Add child tables to processing queue
4. Recursively process until no new tables found
5. Track processed tables to avoid cycles

```python
all_table_ids = set([t.id for t in top_level_tables])
tables_to_check = list(all_table_ids)
checked_tables = set()

while tables_to_check:
    table_id = tables_to_check.pop(0)
    if table_id in checked_tables:
        continue
    checked_tables.add(table_id)

    # Fetch table detail to find children
    detail_response = api.fetch_table_detail(table_id)
    # Process response and add new child tables to queue
```

#### Lookup Relationship Extraction
For each column in a table:

1. Check column type for "LOOKUP" or "ARRAY<LOOKUP>"
2. Extract lookup information from either:
   - GraphQL response `lookupColumn` field
   - RJSF schema `lookupTableId` property
3. Store bidirectional relationship information

#### Workspace Relationship Discovery
1. Fetch all workspaces for organization
2. Map each workspace to its owning table
3. For each view in each workspace:
   - If `viewableObjectType == "TABLE"` and table != owner
   - Record "table appears on owner's workspace" relationship

## Data Model Structure

### Core Classes

#### Table
```python
@dataclass
class Table:
    id: str
    name: str
    columns: List[Column]
    parent_table_id: Optional[str]
    parent_table_name: Optional[str]
    child_table_ids: List[str]
    child_table_names: List[str]
    workspace_ids: List[str]  # Tables whose workspaces this appears on
    workspace_names: List[str]
    raw_schema: Optional[Dict]  # Full RJSF schema
```

#### Column
```python
@dataclass
class Column:
    id: str
    name: str
    type: str  # TEXT, NUMBER, LOOKUP, ARRAY<LOOKUP>, etc.
    lookup_table_id: Optional[str]
    lookup_table_name: Optional[str]
    lookup_column_id: Optional[str]
    lookup_column_name: Optional[str]
    raw_schema: Optional[Dict]
```

#### Relationship
```python
@dataclass
class Relationship:
    source_table_id: str
    source_table_name: str
    target_table_id: str
    target_table_name: str
    relationship_type: str  # "LOOKUP", "PARENT_CHILD", "ON_WORKSPACE"
    source_column_id: Optional[str]  # For LOOKUP only
    source_column_name: Optional[str]
    target_column_id: Optional[str]
    target_column_name: Optional[str]
```

## Output Formats

### CSV Specification
The tool generates a spec-compliant CSV with these columns:
1. On Table Workspace (Table Name) - If table appears on another's workspace
2. On Table Workspace (Table ID)
3. Is Child Of (Table Name) - Parent table if this is a child
4. Is Child Of (Table ID)
5. Table Name
6. Table ID
7. Field Name
8. Field ID
9. Field Type
10. Field Looks Up to Table (Name) - For LOOKUP fields only
11. Field Looks Up to Table (ID)
12. Field Looks Up to Field (Name)
13. Field Looks Up to Field (ID)

### JSON Output
Complete data model serialized as JSON including:
- All tables with full column definitions
- All relationships (lookup, parent-child, workspace)
- Workspace definitions
- Organization metadata

### Visualizations
- **Interactive HTML**: vis.js network graph with draggable nodes
- **DOT file**: GraphViz format for static diagrams
- **PNG**: Generated from DOT if GraphViz installed

## Relevance for Workflow Extraction

### Parallel Concepts
Workflows in DOSS likely have similar structural patterns:
- **Hierarchical organization** (workflows may contain sub-workflows or steps)
- **References between entities** (actions referencing tables/fields)
- **Workspace associations** (workflows appearing on table workspaces)

### Applicable Patterns

#### Authentication & API Setup
```python
# Reusable authentication pattern
auth_token = get_auth_token()
api_client = DossAPI(auth_token)
```

#### Discovery Pattern
```python
# Recursive discovery approach
def discover_all_workflows(org_id):
    top_level = fetch_organization_workflows(org_id)
    all_workflows = process_recursively(top_level)
    return all_workflows
```

#### GraphQL Query Structure
Workflows likely use similar query patterns:
```graphql
query getWorkflows($organizationId: ID!) {
  workflows(organizationId: $organizationId) {
    id
    name
    trigger {
      type
      tableId
      conditions
    }
    actions {
      id
      type
      configuration
    }
  }
}
```

### Data Model as Reference

The extracted data model provides essential context for workflows:

#### Table and Field IDs
- Workflows reference specific tables and fields by ID
- The CSV provides a complete mapping of names to IDs
- Essential for understanding workflow triggers and actions

#### Relationship Context
- Workflows often operate on related data
- Understanding lookup relationships helps interpret workflow logic
- Parent-child relationships indicate data hierarchy

#### Workspace Context
- Workflows may be associated with specific table workspaces
- The ON_WORKSPACE relationship shows UI organization

### Suggested Workflow Extraction Approach

Based on the data model tool's architecture:

1. **Module Structure**
   ```
   src/
   ├── workflow_api.py       # GraphQL queries for workflows
   ├── workflow_model.py     # Data structures (Workflow, Action, Trigger)
   ├── workflow_discovery.py # Discovery and extraction logic
   ├── workflow_parser.py    # Parse workflow configurations
   └── workflow_output.py    # Generate reports and visualizations
   ```

2. **Key GraphQL Queries to Explore**
   - `workflows(organizationId:)` - List all workflows
   - `workflow(workflowId:)` - Detailed workflow configuration
   - `workflowExecutions(workflowId:)` - Execution history
   - `workflowActions(workflowId:)` - Action definitions

3. **Data Enrichment**
   - Load the data model CSV as a reference lookup
   - Map table/field IDs in workflows to their names
   - Identify which tables are affected by workflows
   - Track workflow dependencies on data model

4. **Output Formats**
   - **CSV**: Workflows with their triggers, actions, and table references
   - **JSON**: Complete workflow definitions with enriched metadata
   - **Visualization**: Workflow dependency graph showing data flow
   - **Documentation**: Markdown files describing each workflow's purpose

## Example Usage for Workflow Context

```python
# Load data model for reference
import csv

def load_data_model_reference(csv_path):
    """Load data model CSV as lookup dictionary"""
    reference = {
        'tables': {},
        'fields': {},
        'lookups': []
    }

    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            table_id = row['Table ID']
            field_id = row['Field ID']

            # Build table reference
            if table_id not in reference['tables']:
                reference['tables'][table_id] = {
                    'name': row['Table Name'],
                    'parent_id': row['Is Child Of (Table ID)'],
                    'workspace_id': row['On Table Workspace (Table ID)'],
                    'fields': []
                }

            # Build field reference
            if field_id:
                reference['fields'][field_id] = {
                    'name': row['Field Name'],
                    'table_id': table_id,
                    'table_name': row['Table Name'],
                    'type': row['Field Type']
                }
                reference['tables'][table_id]['fields'].append(field_id)

            # Track lookup relationships
            if row['Field Looks Up to Table (ID)']:
                reference['lookups'].append({
                    'source_table': table_id,
                    'source_field': field_id,
                    'target_table': row['Field Looks Up to Table (ID)'],
                    'target_field': row['Field Looks Up to Field (ID)']
                })

    return reference

# Use reference to enrich workflow data
def enrich_workflow_action(action, data_reference):
    """Add table/field names to workflow action"""
    if 'tableId' in action:
        table_id = action['tableId']
        if table_id in data_reference['tables']:
            action['tableName'] = data_reference['tables'][table_id]['name']

    if 'fieldId' in action:
        field_id = action['fieldId']
        if field_id in data_reference['fields']:
            field_info = data_reference['fields'][field_id]
            action['fieldName'] = field_info['name']
            action['fieldType'] = field_info['type']

    return action
```

## Summary

The Data Model Analysis tool provides a complete framework for extracting structured information from DOSS via GraphQL. Its modular architecture, comprehensive API interaction patterns, and relationship discovery algorithms can be directly adapted for workflow extraction. The generated data model outputs serve as an essential reference for understanding workflow configurations, providing the table and field context necessary to interpret workflow triggers, conditions, and actions.

Key takeaways for workflow extraction:
1. Use the same authentication and API client patterns
2. Apply recursive discovery for hierarchical structures
3. Reference the data model CSV for ID-to-name mappings
4. Generate similar output formats (CSV, JSON, visualizations)
5. Enrich workflow data with table/field context from the data model