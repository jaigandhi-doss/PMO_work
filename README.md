# DOSS Data Model Analysis Tools

A comprehensive suite of Python tools for analyzing and visualizing table relationships in the DOSS inventory management platform. This project fetches table schemas via GraphQL API, analyzes all three types of relationships (LOOKUP, parent-child, and workspace associations), and generates multiple visualization formats.

## 🎯 Key Features

- **Complete Schema Discovery**: Fetches all table schemas including hidden child tables and workspace-associated tables
- **Full Relationship Mapping**: Identifies and visualizes:
  - **LOOKUP relationships** (TABLE_LOOKS_UP_TO) with source/target table and column info
  - **Parent-child relationships** (IS_CHILD_OF) for hierarchical table structures
  - **Workspace relationships** (ON_WORKSPACE) for tables appearing on other tables' workspaces
- **Data Migration Validation** (NEW): Pre-validates CSV data before DOSS upload:
  - Schema validation against target tables
  - Lookup reference integrity checking
  - Enum value validation
  - Dependency-based upload ordering
- **Multiple Output Formats**: CSV, JSON, HTML, DOT, and PNG visualizations
- **Child Table Detection**: Discovers nested tables that don't appear in standard queries
- **Workspace Discovery**: Finds tables that only appear on other tables' workspaces
- **Organization-Aware**: Uses organization names for user-friendly file naming
- **No Hardcoded Tokens**: Supports environment variables, .env files, and config.json for authentication

## 📁 Project Structure

```
Data Model Analysis/
├── src/                                # Core modules
│   ├── config.py                      # Authentication and configuration management
│   ├── doss_api.py                    # GraphQL API client
│   ├── data_model.py                  # Core data structures
│   ├── schema_parser.py               # RJSF schema parsing
│   ├── data_discovery.py              # Table and relationship discovery
│   └── csv_generator.py               # CSV generation with all 13 columns
├── scripts/                            # Main executable scripts
│   ├── retrieve_complete_data_model.py # Main script - complete data model with all relationships
│   ├── validate_migration.py          # Data migration validation tool (NEW)
│   ├── setup_migration_example.py     # Create basic test migration data
│   └── create_realistic_migration.py  # Create realistic migration examples
├── visualizations/                     # Visualization generators
│   ├── generate_table_graph_interactive.py # Interactive HTML visualization
│   ├── generate_table_graph.py        # GraphViz DOT format
│   └── generate_table_graph_mermaid.py # Mermaid diagram format
├── tests/                              # Test scripts
│   ├── test_workspace_query.py        # Workspace query testing
│   └── test_workspace_relationships.py # Relationship discovery testing
├── examples/                           # API examples and documentation
│   └── (GraphQL query/response examples)
├── docs/                               # Additional documentation
│   ├── MIGRATION_VALIDATOR.md         # Migration validation documentation (NEW)
│   ├── README_retrieve_organization_data_model.md
│   ├── request_and_response_headers.txt
│   └── Where_to_get_auth_token.png
├── legacy/                             # Deprecated/legacy code
│   ├── retrieve_child_tables.py       # Legacy enhanced version
│   ├── retrieve_organization_data_model.py # Legacy basic version
│   ├── retrieve-full-table-schemas.py # Old manual pipeline
│   ├── parse_tables.py                # Manual parsing script
│   └── cycle_identification/          # Cycle detection tools (optional feature)
├── output/                             # Generated outputs (gitignored)
├── .env                                # Environment variables
├── .gitignore                          # Git ignore rules
├── CLAUDE.md                           # AI assistant instructions
└── README.md                           # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- No external dependencies (uses standard library only)
- Graphviz (optional, for PNG generation)
  ```bash
  # macOS
  brew install graphviz

  # Ubuntu/Debian
  sudo apt-get install graphviz
  ```

### Authentication Setup

Choose one of these methods:

1. **Environment Variable** (recommended):
   ```bash
   export DOSS_AUTH_TOKEN="your_token_here"
   ```

2. **Create .env file**:
   ```bash
   echo 'DOSS_AUTH_TOKEN="your_token_here"' > .env
   ```

3. **Create config.json**:
   ```json
   {"DOSS_AUTH_TOKEN": "your_token_here"}
   ```

To get a token:
- Open admin.doss.com and log in
- Open browser Developer Tools (F12)
- Go to Network tab, find any GraphQL request
- Copy the token from Authorization header (after 'Bearer ')

### Basic Usage

#### Retrieve Complete Data Model (Recommended)
```bash
python3 scripts/retrieve_complete_data_model.py <organization_id>

# Example
python3 scripts/retrieve_complete_data_model.py b70991b4-e31d-4a19-b3bc-f62e58eb3653
```

This discovers:
- All top-level tables
- All child tables (recursively)
- Tables appearing only on workspaces
- All three relationship types

#### Validate Migration Data (NEW)
```bash
# Step 1: Extract data model
python3 scripts/retrieve_complete_data_model.py <organization_id>

# Step 2: Create migration directory and add CSVs
mkdir <extracted_model_dir>/migration
# Add CSV files named after target tables (e.g., Contacts.csv, Products.csv)

# Step 3: Validate migration data
python3 scripts/validate_migration.py <extracted_model_dir>

# Example with test data
python3 scripts/create_realistic_migration.py output/Bootloader_Complete_Data_Model_20250925_162013
python3 scripts/validate_migration.py output/Bootloader_Complete_Data_Model_20250925_162013
```

The validator will:
- Check that CSV columns match table schemas
- Verify all lookup values exist in referenced tables
- Validate enum values against allowed options
- Generate an optimal upload order based on dependencies
- Create detailed error reports with row-level issues

## 📊 Output Files

### retrieve_complete_data_model.py Output (Recommended)

Creates a directory named `{OrganizationName}_Complete_Data_Model_{timestamp}/` containing:

| File | Description |
|------|-------------|
| `{org}_tables_and_fields.csv` | **Complete CSV with all 13 columns** including workspace relationships |
| `complete_data_model.json` | Full data model with all tables, fields, and relationships |
| `summary_report.txt` | Statistics on tables, fields, and all three relationship types |
| `schemas/` | Directory containing individual JSON schemas for each table |
| `visualizations/table_relationships.html` | Interactive visualization (draggable nodes) |
| `visualizations/table_relationships.dot` | GraphViz format for custom rendering |
| `visualizations/table_relationships.png` | Static relationship diagram |

The CSV includes all 13 required columns:
- On Table Workspace (Table Name/ID) - NEW: Now properly populated
- Is Child Of (Table Name/ID)
- Table Name/ID
- Field Name/ID
- Field Type
- Field Looks Up to Table/Field (Name/ID)

### validate_migration.py Output (NEW)

When validating migration data, creates:

| File | Description |
|------|-------------|
| `migration/validation_errors.csv` | Detailed list of all validation errors with row numbers |
| `migration/upload_order.txt` | Dependency-based upload sequence for DOSS |
| Console output | Summary report with statistics and key validation issues |

Error types detected:
- **LOOKUP_NOT_FOUND**: Referenced value doesn't exist in target table
- **ENUM_INVALID**: Value not in allowed enum options
- **SCHEMA_MISMATCH**: Missing required columns or type mismatches

## 🔍 Key Features by Script

### scripts/retrieve_complete_data_model.py (Latest Version)
- ✅ **All three relationship types**: LOOKUP, parent-child, and workspace
- ✅ Discovers tables appearing only on workspaces
- ✅ Complete field type detection (TEXT, NUMBER, LOOKUP, ARRAY<LOOKUP>, etc.)
- ✅ Modular architecture with clean separation of concerns
- ✅ No hardcoded tokens - uses env vars or config files
- ✅ Comprehensive error handling and validation

### scripts/validate_migration.py (NEW)
- ✅ **Pre-upload validation**: Catches errors before attempting DOSS upload
- ✅ Validates lookup references across tables
- ✅ Checks enum values against schema definitions
- ✅ Generates dependency-based upload order
- ✅ Detailed error reporting with row numbers
- ✅ Supports partial migrations (subset of tables)

### legacy/retrieve_child_tables.py (Legacy Enhanced)
- ✅ Discovers child tables
- ✅ Parent-child relationships
- ❌ No workspace relationships
- ⚠️ Uses hardcoded tokens

### legacy/retrieve_organization_data_model.py (Legacy Basic)
- ❌ Misses child tables and workspace tables
- ✅ Simpler, faster execution
- ⚠️ Uses hardcoded tokens
- ❌ Less complete relationship mapping

## 📈 Example Output

### CSV Structure
```csv
Table Name,Table ID,Parent Table,Parent Table ID,Field Name,Field ID,Data Type
Sales Orders,53657ec0-f161-498a-b1e9-dc671415b261,,,Customer,col_1,LOOKUP
Order Line Items,959505b1-03c1-489e-8e77-279f8ca33d3f,Sales Orders,53657ec0-f161-498a-b1e9-dc671415b261,Product SKU,col_2,LOOKUP
```

### Table Hierarchy (Text)
```
📁 Sales Orders (53657ec0-f161-498a-b1e9-dc671415b261)
   └── Order Line Items (959505b1-03c1-489e-8e77-279f8ca33d3f)

📁 Product Catalog (f8eff059-693a-427b-8c90-02545ba72792)
   └── Sales Pricebook (a5119caa-57ad-40ee-9229-7ebdf528ed0e)
   └── Containerized Items (c5e95a9e-d4c9-4206-9bbb-aa76c9676f36)
   └── Vendor Pricebook (0c6d3054-0e98-43ce-bb92-32d684a3f2e1)
```

## 🛠️ Advanced Features

### Cycle Identification (Optional Feature)

The `legacy/cycle_identification/` directory contains tools for detecting circular dependencies:

```bash
cd legacy/cycle_identification
python3 find_lookup_cycles.py
```

This helps identify potential data integrity issues where tables reference each other in loops.

### Custom Visualization Generation

The `visualizations/` directory contains standalone visualization scripts:

```bash
cd visualizations
python3 generate_table_graph_interactive.py  # Creates interactive HTML
python3 generate_table_graph_mermaid.py      # Creates Mermaid diagram
python3 generate_table_graph.py              # Creates DOT format
```

## 🔧 Troubleshooting

### Common Issues

1. **Authentication Error**
   - Ensure your token is current and properly formatted
   - Tokens expire after a certain period
   - Check the token doesn't have extra spaces or quotes

2. **Missing Child Tables**
   - Use `scripts/retrieve_complete_data_model.py` for full discovery
   - Child tables are nested and require special queries to discover

3. **PNG Generation Fails**
   - Install Graphviz: `brew install graphviz` (macOS)
   - The DOT file is still created and can be rendered online

4. **Special Characters in Table Names**
   - The scripts automatically sanitize names like "Charges/Fees"
   - Check the output directory for sanitized filenames

## 📝 Data Model Details

### Relationship Types

1. **LOOKUP Relationships**: Direct references between tables (blue lines in visualizations)
2. **Parent-Child Relationships**: Nested table structures (red dashed lines in visualizations)
3. **Array Lookups**: Multiple references stored as arrays (shown as `ARRAY<LOOKUP>`)

### Table Types

- **Top-Level Tables**: Main tables visible in the organization
- **Child Tables**: Nested tables that belong to parent tables (e.g., Order Line Items under Sales Orders)

## 🤝 Contributing

When modifying the scripts:

1. Maintain backward compatibility
2. Update the CLAUDE.md file with any new commands
3. Test with multiple organizations
4. Ensure proper error handling

## 📄 License

Internal use only. Contains proprietary API endpoints and authentication mechanisms.

## 🆘 Support

For issues or questions:
- Check the troubleshooting section above
- Review the CLAUDE.md file for additional context
- Verify your authentication token is current

---

*Last updated: 2025-09-25*