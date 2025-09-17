# Table Navigation - Database Schema Visualization Tools

A comprehensive suite of Python tools for analyzing and visualizing table relationships in the Verve inventory management system. This project fetches table schemas via GraphQL API, analyzes relationships through LOOKUP columns, and generates multiple visualization formats.

## 🎯 Key Features

- **Complete Schema Discovery**: Fetches all table schemas including hidden child tables
- **Relationship Mapping**: Identifies and visualizes both LOOKUP and parent-child relationships
- **Multiple Output Formats**: CSV, JSON, HTML, DOT, and PNG visualizations
- **Child Table Detection**: Discovers nested tables that don't appear in standard queries
- **Organization-Aware**: Uses organization names for user-friendly file naming

## 📁 Project Structure

```
Table Navigation/
├── retrieve_organization_data_model.py  # Original comprehensive data model retrieval
├── retrieve_child_tables.py            # Enhanced version with child table discovery
├── CLAUDE.md                           # AI assistant instructions
├── Cycle Identification/               # Tools for detecting circular dependencies
├── Generate Graphs/                    # Visualization generation scripts
└── Sharable Get_Org_DM/               # Shareable version of the retrieval script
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

1. Get your authentication token from the Verve admin interface
2. Update the `HARDCODED_AUTH_TOKEN` variable in the script:
   ```python
   HARDCODED_AUTH_TOKEN = "your_token_here"
   ```

### Basic Usage

#### Retrieve Child Tables (Recommended)
```bash
python3 retrieve_child_tables.py <organization_id>

# Example
python3 retrieve_child_tables.py 42477070-7a61-40b6-aad7-45467081bd80
```

#### Retrieve Full Data Model
```bash
python3 retrieve_organization_data_model.py <organization_id>

# Example
python3 retrieve_organization_data_model.py 7f003700-c3b0-45bf-b3c1-38d2f58afcca
```

## 📊 Output Files

### retrieve_child_tables.py Output

Creates a directory named `{OrganizationName}_child_tables_{timestamp}/` containing:

| File | Description |
|------|-------------|
| `{org}_tables_and_fields.csv` | Complete table/field inventory with parent relationships |
| `{org}_complete_table_list.json` | Full table metadata and relationships |
| `{org}_table_hierarchy.txt` | Human-readable parent-child hierarchy |
| `{org}_schemas/` | Directory containing all table schemas |
| `{org}_table_relationships.html` | Interactive visualization (draggable) |
| `{org}_table_relationships.dot` | GraphViz format for custom rendering |
| `{org}_table_relationships.png` | Static relationship diagram |

### retrieve_organization_data_model.py Output

Creates a directory named `{OrganizationName} Data Model - {timestamp}/` containing:

| File | Description |
|------|-------------|
| `{org}_tables_and_fields.csv` | Table and field inventory |
| `{org}_schemas/` | Directory with individual schema JSON files |
| `{org}_table_relationships.dot` | GraphViz relationship graph |
| `{org}_table_relationships.png` | Visual relationship diagram |

## 🔍 Key Differences Between Scripts

### retrieve_child_tables.py (Enhanced Version)
- ✅ Discovers child tables (nested tables under parent tables)
- ✅ Shows parent-child relationships in visualizations
- ✅ Includes parent table info in CSV output
- ✅ Color-coded visualizations (blue for top-level, peach for children)
- ✅ More comprehensive relationship discovery

### retrieve_organization_data_model.py (Original Version)
- ❌ Misses child tables
- ✅ Simpler, faster execution
- ✅ Good for basic table inventory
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

### Cycle Identification

The `Cycle Identification/` directory contains tools for detecting circular dependencies:

```bash
cd "Cycle Identification"
python3 find_lookup_cycles.py
```

This helps identify potential data integrity issues where tables reference each other in loops.

### Custom Visualization Generation

The `Generate Graphs/` directory contains standalone visualization scripts:

```bash
cd "Generate Graphs"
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
   - Use `retrieve_child_tables.py` instead of the original script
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

*Last updated: 2025-01-17*