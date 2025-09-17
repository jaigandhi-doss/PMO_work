# Organization Data Model Retrieval Tool

A comprehensive Python script that retrieves and visualizes the complete data model for a Verve organization, including all tables, fields, data types, and relationships.

## Prerequisites

### 1. Install Homebrew (if not already installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 2. Install Graphviz
```bash
brew install graphviz
```

This will enable automatic PNG generation of the table relationship diagram.

### 3. Python Requirements
- Python 3.9 or higher
- No additional packages required (uses standard library only)

## Setup

1. Update the authentication token in the script:
   - Open `retrieve_organization_data_model.py`
   - Replace the `HARDCODED_AUTH_TOKEN` value with your actual token
   1.1 To get an auth token (or a new one if it expires, which happens every 15 minutes or so) open admin.doss.com and inspect the page. Then open the GraphQL Network viewer (install https://chromewebstore.google.com/detail/graphql-network-inspector/ndlbedplllcgconngcnfmkadhokfaaln if you don't have it already) and then click on any organization. A bunch of queries will show up in the network viewer; click into one (it doesn't matter which) and then look at the request headers and copy the token that appears after Authorization: Bearer. See Where_to_get_auth_token if confused.



## Usage

1. Go to admin.doss.com and open the organization you're interested in and copy the Organization_Id. 
2. Run:

```bash
python3 retrieve_organization_data_model.py <organization_id>
```

### Example
```bash
python3 retrieve_organization_data_model.py 7f003700-c3b0-45bf-b3c1-38d2f58afcca
```

## Output Files

The script creates a timestamped directory containing all output files:

**Directory Format:** `<org_name> Data Model - YYYYMMDD_HHMMSS/`

Inside this directory, you'll find:

1. **`<org_name>_tables_and_fields.csv`**
   - Complete list of all tables and fields
   - Includes table IDs, field IDs, and data types
   - Columns: Table Name, Table ID, Field Name, Field ID, Data Type

2. **`<org_name>_schemas/`**
   - Subdirectory containing full JSON schemas for each table
   - Files named: `table_<table_id>.json`

3. **`<org_name>_table_relationships.dot`**
   - GraphViz DOT format file
   - Describes table relationships via LOOKUP columns

4. **`<org_name>_table_relationships.png`**
   - Visual diagram of table relationships
   - Auto-generated if Graphviz is installed
   - Tables shown as boxes, relationships as arrows with field labels

### Example Output Structure
```
Acme_Corp Data Model - 20240113_143052/
├── Acme_Corp_tables_and_fields.csv
├── Acme_Corp_schemas/
│   ├── table_154f64ea-4140-47d6-ad0a-c6f1e94e20bb.json
│   ├── table_289d04f5-518a-4015-b0e9-b4544d44b395.json
│   └── ...
├── Acme_Corp_table_relationships.dot
└── Acme_Corp_table_relationships.png
```

## What the Script Does

1. **Fetches Organization Tables** - Retrieves the list of all tables in the organization
2. **Parses Table Structure** - Extracts table and field information into CSV format
3. **Downloads Full Schemas** - Retrieves complete schema definitions for each table
4. **Augments with Data Types** - Adds data type information from schemas to the CSV
5. **Generates Visualization** - Creates a graph showing table relationships through LOOKUP fields

## Troubleshooting

### Graphviz Not Found
If you see a warning about Graphviz not being found:
1. Install Graphviz: `brew install graphviz`
2. Restart your terminal
3. Run the script again

### Authentication Errors
If you get authentication errors:
1. Ensure your token is current and valid
2. Update the `HARDCODED_AUTH_TOKEN` in the script
3. Tokens expire periodically and need to be refreshed

### Manual PNG Generation
If automatic PNG generation fails, you can manually create it:
```bash
dot -Tpng <org_name>_table_relationships.dot -o <org_name>_table_relationships.png
```

## Understanding the Output

### Table Relationships Graph
- **Nodes**: Each box represents a table
- **Edges**: Arrows show LOOKUP relationships
- **Labels**: Edge labels show the field name creating the relationship
- **Direction**: Arrow points from source table to referenced table

### CSV Data Types
Common data types you'll see:
- `STRING` - Text fields
- `NUMBER` - Numeric fields
- `BOOLEAN` - True/false fields
- `ENUM` - Fields with predefined options
- `LOOKUP` - References to other tables
- `ARRAY<type>` - Arrays of a specific type
- `DATE`, `DATETIME` - Date/time fields

## Tips

- Run the script periodically to keep documentation current
- The PNG visualization is useful for understanding data flow
- Use the CSV for detailed field-level analysis
- Schema JSON files contain complete field definitions including validation rules