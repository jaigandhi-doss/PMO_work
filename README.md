# DOSS Data Model Analysis Tools

A comprehensive suite of Python tools for analyzing and visualizing table relationships in the DOSS inventory management platform. This project fetches table schemas via GraphQL API, analyzes all three types of relationships (LOOKUP, parent-child, and workspace associations), and generates multiple visualization formats.

## 🎯 Key Features

### 3-Step Workflow for Data Model Analysis & Migration

1. **Data Model Extraction** - Complete schema discovery and analysis:
   - Fetches all table schemas including child tables and workspace-associated tables
   - Identifies all three relationship types: LOOKUP, parent-child, and workspace
   - Generates reference CSV with all tables, fields, and relationships
   - Creates interactive visualizations
   - Extracts enum fields with allowed values

2. **Migration Template Generation** - Pre-formatted CSV templates:
   - Generates empty CSV files with correct column headers
   - Based on exact schema definitions
   - Supports all tables or specific table selection

3. **Migration Validation** - Pre-upload data validation:
   - Schema validation against target tables
   - Lookup reference integrity checking
   - Enum value validation
   - Dependency-based upload ordering
   - Detailed error reporting

### Additional Features
- **Multiple Output Formats**: CSV, JSON, HTML, DOT, and PNG visualizations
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
├── scripts/                            # Main executable scripts (3-step workflow)
│   ├── retrieve_complete_data_model.py # Step 1: Extract complete data model
│   ├── generate_migration_templates.py # Step 2: Generate CSV migration templates
│   └── validate_migration.py          # Step 3: Validate migration data
├── docs/                               # Documentation
│   ├── MIGRATION_VALIDATOR.md         # Migration validation guide
│   └── migration_validation_improvements.md # Validation improvements log
├── examples/                           # GraphQL query/response examples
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

#### Step 1: Extract Complete Data Model (Required)
```bash
python3 scripts/retrieve_complete_data_model.py <organization_id>

# Example
python3 scripts/retrieve_complete_data_model.py b70991b4-e31d-4a19-b3bc-f62e58eb3653
```

This discovers and exports:
- All top-level tables, child tables, and workspace-associated tables
- All three relationship types (LOOKUP, parent-child, workspace)
- Complete reference CSV with all fields
- Interactive visualizations
- Enum field analysis

#### Step 2: Generate Migration Templates (Optional)
```bash
# Generate templates for all tables
python3 scripts/generate_migration_templates.py <extracted_model_dir>

# Generate templates for specific tables only
python3 scripts/generate_migration_templates.py <extracted_model_dir> Contacts Products Orders

# Example
python3 scripts/generate_migration_templates.py output/Bootloader_Complete_Data_Model_20250925_162013
```

This creates CSV templates with proper column headers in a `migration_templates/` directory.

#### Step 3: Validate Migration Data (Optional)
```bash
# After populating your migration CSVs in migration/ directory
python3 scripts/validate_migration.py <extracted_model_dir>

# Example
python3 scripts/validate_migration.py output/Bootloader_Complete_Data_Model_20250925_162013
```

The validator will:
- Check that CSV columns match table schemas
- Verify all lookup values exist in referenced tables
- Validate enum values against allowed options
- Generate an optimal upload order based on dependencies
- Create detailed error reports with row-level issues

## 📊 Output Files

### Step 1: Data Model Extraction Output

Creates a directory named `{OrganizationName}_Complete_Data_Model_{timestamp}/` containing:

| File | Description |
|------|-------------|
| `{org}_tables_and_fields.csv` | **Complete CSV with all 13 columns** including workspace relationships |
| `complete_data_model.json` | Full data model with all tables, fields, and relationships |
| `summary_report.txt` | Statistics on tables, fields, and all three relationship types |
| `schemas/{table_name}.json` | Individual JSON schema for each table |
| `enum_analysis/enum_fields.csv` | All enum fields with table/column IDs and allowed values |
| `enum_analysis/enum_fields.json` | JSON export with enum statistics |
| `visualizations/table_relationships.html` | Interactive visualization (draggable nodes) |
| `visualizations/table_relationships.dot` | GraphViz format for custom rendering |
| `visualizations/table_relationships.png` | Static relationship diagram |

The reference CSV includes all 13 required columns:
- On Table Workspace (Table Name/ID)
- Is Child Of (Table Name/ID)
- Table Name/ID
- Field Name/ID/Type
- Field Looks Up to Table/Field (Name/ID)

### Step 2: Migration Template Output

Creates a `migration_templates/` subdirectory containing:

| File | Description |
|------|-------------|
| `{table_name}.csv` | Empty CSV with column headers matching schema |

### Step 3: Migration Validation Output

Creates validation results in the `migration/` subdirectory:

| File | Description |
|------|-------------|
| `validation_errors.csv` | Detailed list of all validation errors with row numbers |
| `upload_order.txt` | Dependency-based upload sequence for DOSS |
| Console output | Summary report with statistics and key validation issues |

Error types detected:
- **LOOKUP_NOT_FOUND**: Referenced value doesn't exist in target table
- **ENUM_INVALID**: Value not in allowed enum options
- **SCHEMA_MISMATCH**: Missing required columns or type mismatches

## 🔍 Key Features by Script

### scripts/retrieve_complete_data_model.py (Step 1)
- ✅ **All three relationship types**: LOOKUP, parent-child, and workspace
- ✅ Discovers all tables including child tables and workspace-only tables
- ✅ Complete field type detection (TEXT, NUMBER, LOOKUP, ARRAY<LOOKUP>, ENUM, etc.)
- ✅ Extracts enum fields with allowed values
- ✅ Generates reference CSV, visualizations, and analysis reports
- ✅ Modular architecture with clean separation of concerns
- ✅ No hardcoded tokens - uses env vars or config files

### scripts/generate_migration_templates.py (Step 2)
- ✅ **Generates CSV templates** with proper column headers
- ✅ Based on exact schema definitions from extracted data model
- ✅ Supports all tables or specific table selection
- ✅ Creates ready-to-populate templates for data migration
- ✅ Includes all required fields from schema

### scripts/validate_migration.py (Step 3)
- ✅ **Pre-upload validation**: Catches errors before attempting DOSS upload
- ✅ Validates lookup references across tables
- ✅ Checks enum values against schema definitions
- ✅ Generates dependency-based upload order using topological sort
- ✅ Detailed error reporting with row numbers and error types
- ✅ Supports partial migrations (subset of tables)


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