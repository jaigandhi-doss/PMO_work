# Google Sheets Validator - Instance-Specific Design

## Overview

Generate a **self-contained Google Sheets + Apps Script validator** for a specific DOSS instance. The validation logic is hardcoded for that instance's schema, requiring no external API calls. The entire validation runs client-side within Google Sheets.

---

## Key Insight: Generated, Not Generic

Instead of building a generic validation tool, we **generate a custom validator** for each DOSS instance:

```bash
# Generate validator for a specific organization
python generate_google_sheets_validator.py Extracted_Orgs/Bootloader_Complete_Data_Model_20250101/

# Outputs:
# - validator.gs (Apps Script code)
# - README_INSTRUCTIONS.md (setup guide)
```

This generates a **turnkey Google Sheet** with:
- ✅ One tab per table with proper column headers
- ✅ Data validation dropdowns for ENUM fields
- ✅ Lookup validation against other tabs
- ✅ Required field checking
- ✅ "Validate" button in custom menu
- ✅ "Validation Errors" tab with detailed error reports
- ✅ "Upload Order" tab showing dependency order

---

## Google Sheet Structure

### Tabs Layout

```
📊 DOSS Migration Validator - [Organization Name]
├── 📄 Instructions (read-only guide)
├── 📋 Organizations (editable table)
├── 📋 Contacts (editable table)
├── 📋 Products (editable table)
├── 📋 Orders (editable table)
├── ... (one tab per table)
├── ❌ Validation Errors (populated by script)
└── 📤 Upload Order (populated by script)
```

### Table Tab Structure

Each table tab has:
- **Row 1**: Column headers (exact field names from DOSS schema)
- **Row 2**: Type hints (grayed out, locked) - "TEXT", "LOOKUP TO: Name ON Organizations", "ENUM: {Active, Inactive}"
- **Row 3+**: User data entry

**Data Validation:**
- ENUM columns have dropdown menus (Google Sheets Data Validation)
- DATE columns have date pickers
- Required columns highlighted with light yellow background

### Validation Errors Tab

| Table | Row | Column | Error Type | Message | Invalid Value | Suggestion |
|-------|-----|--------|------------|---------|---------------|------------|
| Contacts | 5 | Organization | LOOKUP_NOT_FOUND | Value 'Acme Corp' not found in Organizations.Name | Acme Corp | Add to Organizations tab first |
| Products | 12 | Status | ENUM_INVALID | Value 'Discontinued' not allowed | Discontinued | Must be one of: Active, Inactive |
| Orders | 8 | Contact | REQUIRED_FIELD | Required field is empty | (empty) | This field cannot be blank |

### Upload Order Tab

```
Upload these tables in the following order to satisfy dependencies:

1. Organizations (no dependencies)
2. Contacts (depends on: Organizations)
3. Categories (no dependencies)
4. Products (depends on: Categories)
5. Orders (depends on: Contacts, Products)

⚠️ Upload parent tables before child tables
✅ All validations passed! Ready to upload.
```

---

## Apps Script Architecture

### File Structure

```
validator.gs
├── SCHEMA (hardcoded schema object)
├── DEPENDENCIES (hardcoded dependency graph)
├── ENUM_OPTIONS (hardcoded enum values)
├── onOpen() - Adds custom menu
├── validateAllTables() - Main validation orchestrator
├── validateTable(tableName) - Validates single table
├── validateLookups() - Cross-table lookup validation
├── validateEnums() - Enum value validation
├── validateRequired() - Required field validation
├── writeErrors() - Writes to Validation Errors tab
├── generateUploadOrder() - Topological sort of dependencies
└── highlightErrors() - Highlights cells with errors
```

### Generated Schema Object

```javascript
// Auto-generated from: Bootloader_Complete_Data_Model_20250101
// Generated on: 2025-01-09 14:23:15

const SCHEMA = {
  'Organizations': {
    columns: {
      'Name': {
        type: 'TEXT',
        required: true,
        description: 'Organization name'
      },
      'Industry': {
        type: 'ENUM',
        required: false,
        options: ['Technology', 'Healthcare', 'Finance', 'Retail', 'Manufacturing'],
        description: 'Industry sector'
      },
      'Website': {
        type: 'URL',
        required: false,
        description: 'Organization website'
      }
    }
  },

  'Contacts': {
    columns: {
      'Name': {
        type: 'TEXT',
        required: true,
        description: 'Contact full name'
      },
      'Email': {
        type: 'EMAIL',
        required: true,
        description: 'Contact email address'
      },
      'Organization': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Organizations'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        options: ['Active', 'Inactive', 'Pending'],
        description: 'Contact status'
      }
    }
  },

  'Products': {
    columns: {
      'Product Name': {
        type: 'TEXT',
        required: true,
        description: 'Product name'
      },
      'SKU': {
        type: 'TEXT',
        required: true,
        description: 'Stock keeping unit'
      },
      'Category': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Categories',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Categories'
      },
      'Price': {
        type: 'NUMBER',
        required: true,
        description: 'Product price'
      },
      'Tags': {
        type: 'ARRAY',
        required: false,
        description: 'Comma-separated tags'
      }
    }
  }
  // ... more tables
};

const DEPENDENCIES = {
  'Contacts': ['Organizations'],
  'Products': ['Categories'],
  'Orders': ['Contacts', 'Products'],
  'Line Items': ['Orders', 'Products']
};

const PARENT_CHILD_RELATIONSHIPS = {
  'Line Items': 'Orders',  // Line Items is child of Orders
  'Order Notes': 'Orders'
};
```

### Validation Functions

```javascript
/**
 * Main validation orchestrator
 * Called when user clicks "Validate" in menu
 */
function validateAllTables() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const ui = SpreadsheetApp.getUi();

  // Show progress dialog
  ui.alert('Validating migration data...', 'This may take a moment.', ui.ButtonSet.OK);

  const errors = [];

  // Validate each table
  for (const tableName in SCHEMA) {
    const sheet = ss.getSheetByName(tableName);
    if (!sheet) {
      errors.push({
        table: tableName,
        row: 0,
        column: '',
        errorType: 'SHEET_NOT_FOUND',
        message: `Sheet "${tableName}" not found in workbook`,
        value: '',
        suggestion: 'Create a sheet with this exact name'
      });
      continue;
    }

    // Validate table data
    const tableErrors = validateTable(tableName, sheet);
    errors.push(...tableErrors);
  }

  // Write errors to Validation Errors sheet
  writeErrorsToSheet(errors);

  // Generate upload order
  generateUploadOrderSheet();

  // Highlight error cells
  highlightErrorCells(errors);

  // Show results
  if (errors.length === 0) {
    ui.alert(
      '✅ Validation Passed!',
      'All data is valid. See "Upload Order" tab for upload sequence.',
      ui.ButtonSet.OK
    );
  } else {
    ui.alert(
      `❌ Validation Failed`,
      `Found ${errors.length} error(s). See "Validation Errors" tab for details.`,
      ui.ButtonSet.OK
    );
  }
}

/**
 * Validate a single table
 */
function validateTable(tableName, sheet) {
  const errors = [];
  const schema = SCHEMA[tableName];

  // Get data range (skip header row 1, skip type hint row 2)
  const dataRange = sheet.getRange(3, 1, sheet.getLastRow() - 2, sheet.getLastColumn());
  const data = dataRange.getValues();
  const headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];

  // Build lookup datasets for cross-table validation
  const lookupData = buildLookupDatasets();

  // Validate each row
  for (let i = 0; i < data.length; i++) {
    const rowNum = i + 3; // Adjust for header rows
    const row = data[i];

    // Skip completely empty rows
    if (row.every(cell => cell === '')) continue;

    // Validate each column
    for (let j = 0; j < headers.length; j++) {
      const columnName = headers[j];
      const columnSchema = schema.columns[columnName];

      if (!columnSchema) continue; // Skip unknown columns

      const value = row[j];

      // Check required fields
      if (columnSchema.required && (value === '' || value === null)) {
        errors.push({
          table: tableName,
          row: rowNum,
          column: columnName,
          errorType: 'REQUIRED_FIELD',
          message: `Required field "${columnName}" is empty`,
          value: '',
          suggestion: 'This field must have a value'
        });
        continue;
      }

      // Skip validation for empty optional fields
      if (value === '' || value === null) continue;

      // Validate by type
      switch (columnSchema.type) {
        case 'ENUM':
          if (!columnSchema.options.includes(value)) {
            errors.push({
              table: tableName,
              row: rowNum,
              column: columnName,
              errorType: 'ENUM_INVALID',
              message: `Value "${value}" not in allowed options`,
              value: value,
              suggestion: `Must be one of: ${columnSchema.options.join(', ')}`
            });
          }
          break;

        case 'LOOKUP':
          const lookupTable = columnSchema.lookupTable;
          const lookupColumn = columnSchema.lookupColumn;
          const lookupValues = lookupData[lookupTable]?.[lookupColumn] || [];

          if (!lookupValues.includes(value)) {
            errors.push({
              table: tableName,
              row: rowNum,
              column: columnName,
              errorType: 'LOOKUP_NOT_FOUND',
              message: `Value "${value}" not found in ${lookupTable}.${lookupColumn}`,
              value: value,
              suggestion: `Add "${value}" to ${lookupTable} tab first, or check spelling`
            });
          }
          break;

        case 'EMAIL':
          if (!isValidEmail(value)) {
            errors.push({
              table: tableName,
              row: rowNum,
              column: columnName,
              errorType: 'INVALID_FORMAT',
              message: `"${value}" is not a valid email address`,
              value: value,
              suggestion: 'Use format: user@example.com'
            });
          }
          break;

        case 'URL':
          if (!isValidUrl(value)) {
            errors.push({
              table: tableName,
              row: rowNum,
              column: columnName,
              errorType: 'INVALID_FORMAT',
              message: `"${value}" is not a valid URL`,
              value: value,
              suggestion: 'Use format: https://example.com'
            });
          }
          break;

        case 'NUMBER':
          if (isNaN(Number(value))) {
            errors.push({
              table: tableName,
              row: rowNum,
              column: columnName,
              errorType: 'INVALID_FORMAT',
              message: `"${value}" is not a valid number`,
              value: value,
              suggestion: 'Enter numeric value only'
            });
          }
          break;
      }
    }
  }

  return errors;
}

/**
 * Build lookup datasets for validation
 * Returns: { tableName: { columnName: [values...] } }
 */
function buildLookupDatasets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const datasets = {};

  for (const tableName in SCHEMA) {
    const sheet = ss.getSheetByName(tableName);
    if (!sheet) continue;

    datasets[tableName] = {};

    const headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
    const data = sheet.getRange(3, 1, sheet.getLastRow() - 2, sheet.getLastColumn()).getValues();

    // Build set of unique values per column
    for (let j = 0; j < headers.length; j++) {
      const columnName = headers[j];
      const values = data.map(row => row[j]).filter(v => v !== '');
      datasets[tableName][columnName] = [...new Set(values)];
    }
  }

  return datasets;
}

/**
 * Generate upload order based on dependencies
 */
function generateUploadOrderSheet() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName('Upload Order');

  if (!sheet) {
    sheet = ss.insertSheet('Upload Order');
  } else {
    sheet.clear();
  }

  // Topological sort
  const order = topologicalSort(DEPENDENCIES);

  // Write to sheet
  sheet.getRange(1, 1).setValue('UPLOAD ORDER').setFontWeight('bold').setFontSize(14);
  sheet.getRange(2, 1).setValue('Upload tables in this order to satisfy dependencies:');

  let row = 4;
  for (let i = 0; i < order.length; i++) {
    const tableName = order[i];
    const deps = DEPENDENCIES[tableName] || [];

    sheet.getRange(row, 1).setValue(`${i + 1}. ${tableName}`);
    if (deps.length > 0) {
      sheet.getRange(row, 2).setValue(`(depends on: ${deps.join(', ')})`).setFontColor('#666666');
    } else {
      sheet.getRange(row, 2).setValue('(no dependencies)').setFontColor('#999999');
    }
    row++;
  }

  // Add instructions
  row += 2;
  sheet.getRange(row, 1).setValue('⚠️  Upload parent tables before child tables');
  sheet.getRange(row + 1, 1).setValue('✅ Follow this order to avoid lookup errors');
}

/**
 * Simple topological sort
 */
function topologicalSort(dependencies) {
  const sorted = [];
  const visited = new Set();

  function visit(tableName) {
    if (visited.has(tableName)) return;
    visited.add(tableName);

    const deps = dependencies[tableName] || [];
    for (const dep of deps) {
      visit(dep);
    }

    sorted.push(tableName);
  }

  // Visit all tables
  for (const tableName in SCHEMA) {
    visit(tableName);
  }

  return sorted;
}

/**
 * Write errors to Validation Errors sheet
 */
function writeErrorsToSheet(errors) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName('Validation Errors');

  if (!sheet) {
    sheet = ss.insertSheet('Validation Errors');
  } else {
    sheet.clear();
  }

  // Header
  const headers = ['Table', 'Row', 'Column', 'Error Type', 'Message', 'Invalid Value', 'Suggestion'];
  sheet.getRange(1, 1, 1, headers.length).setValues([headers])
    .setFontWeight('bold')
    .setBackground('#f3f3f3');

  // Data
  if (errors.length > 0) {
    const rows = errors.map(e => [
      e.table,
      e.row,
      e.column,
      e.errorType,
      e.message,
      e.value,
      e.suggestion
    ]);
    sheet.getRange(2, 1, rows.length, headers.length).setValues(rows);

    // Auto-resize columns
    for (let i = 1; i <= headers.length; i++) {
      sheet.autoResizeColumn(i);
    }
  } else {
    sheet.getRange(2, 1).setValue('✅ No errors found! All data is valid.').setFontColor('#0f9d58');
  }
}

/**
 * Highlight cells with errors
 */
function highlightErrorCells(errors) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  // First, clear all highlighting
  for (const tableName in SCHEMA) {
    const sheet = ss.getSheetByName(tableName);
    if (sheet) {
      sheet.getDataRange().setBackground(null);
    }
  }

  // Highlight error cells in red
  for (const error of errors) {
    const sheet = ss.getSheetByName(error.table);
    if (!sheet) continue;

    const headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
    const colIndex = headers.indexOf(error.column) + 1;

    if (colIndex > 0 && error.row > 0) {
      sheet.getRange(error.row, colIndex).setBackground('#f4c7c3'); // Light red
    }
  }
}

// Utility functions
function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function isValidUrl(url) {
  return /^https?:\/\/.+/.test(url);
}

// Custom menu
function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('🔍 DOSS Migration')
    .addItem('Validate All Data', 'validateAllTables')
    .addItem('Clear Error Highlighting', 'clearHighlighting')
    .addItem('Clear Validation Errors', 'clearValidationErrors')
    .addSeparator()
    .addItem('About', 'showAbout')
    .addToUi();
}

function clearHighlighting() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  for (const tableName in SCHEMA) {
    const sheet = ss.getSheetByName(tableName);
    if (sheet) {
      sheet.getDataRange().setBackground(null);
    }
  }
  SpreadsheetApp.getUi().alert('✅ Error highlighting cleared');
}

function clearValidationErrors() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName('Validation Errors');
  if (sheet) {
    sheet.clear();
  }
  SpreadsheetApp.getUi().alert('✅ Validation errors cleared');
}

function showAbout() {
  const ui = SpreadsheetApp.getUi();
  ui.alert(
    'DOSS Migration Validator',
    'Generated for: [Organization Name]\\n' +
    'Generated on: [Date]\\n\\n' +
    'This spreadsheet validates migration data against the DOSS schema.\\n\\n' +
    '📋 Add data to table tabs\\n' +
    '✅ Click "Validate All Data" in menu\\n' +
    '📊 Review errors in "Validation Errors" tab\\n' +
    '📤 Follow "Upload Order" tab for dependencies',
    ui.ButtonSet.OK
  );
}
```

---

## Generator Script Design

### Python Script: `generate_google_sheets_validator.py`

```python
#!/usr/bin/env python3
"""
Generate a Google Sheets validator for a specific DOSS instance.

Usage:
    python generate_google_sheets_validator.py <data_model_dir> [--tables Table1 Table2 ...]

Output:
    - validator.gs (Apps Script code)
    - setup_instructions.md (how to set up the sheet)
"""

import sys
import csv
import json
from pathlib import Path
from typing import Dict, List, Set

class GoogleSheetsValidatorGenerator:
    """Generates Google Sheets Apps Script validator from data model"""

    def __init__(self, data_model_dir: Path, selected_tables: List[str] = None):
        self.data_model_dir = data_model_dir
        self.selected_tables = selected_tables
        self.schema = {}
        self.dependencies = {}
        self.enum_options = {}

    def generate(self):
        """Main generation method"""
        print(f"Generating Google Sheets validator from {self.data_model_dir}...")

        # Load data model
        self.load_schema()
        self.extract_dependencies()
        self.load_enum_options()

        # Generate Apps Script code
        apps_script_code = self.generate_apps_script()

        # Write output
        output_file = self.data_model_dir / 'google_sheets_validator.gs'
        with open(output_file, 'w') as f:
            f.write(apps_script_code)

        print(f"✅ Generated: {output_file}")

        # Generate setup instructions
        self.generate_instructions()

    def load_schema(self):
        """Load schema from tables_and_fields_reference.csv"""
        # Find reference CSV
        csv_file = self.find_reference_csv()

        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                table_name = row['Table Name']
                field_name = row['Field Name']
                field_type = row['Field Type']
                is_required = row['Field Required?'] == 'TRUE'

                # Filter by selected tables if specified
                if self.selected_tables and table_name not in self.selected_tables:
                    continue

                if not field_name:
                    continue

                if table_name not in self.schema:
                    self.schema[table_name] = {}

                # Build column definition
                column_def = {
                    'type': field_type,
                    'required': is_required
                }

                # Add lookup info
                if 'LOOKUP' in field_type.upper():
                    column_def['lookupTable'] = row['Field Looks Up to Table (Name)']
                    column_def['lookupColumn'] = row['Field Looks Up to Field (Name)']

                self.schema[table_name][field_name] = column_def

    def extract_dependencies(self):
        """Extract table dependencies from lookup relationships"""
        for table_name, columns in self.schema.items():
            deps = set()
            for field_name, field_def in columns.items():
                if 'lookupTable' in field_def:
                    deps.add(field_def['lookupTable'])
            if deps:
                self.dependencies[table_name] = sorted(list(deps))

    def load_enum_options(self):
        """Load enum options from enum_analysis/enum_fields.csv"""
        enum_csv = self.data_model_dir / 'enum_analysis' / 'enum_fields.csv'
        if not enum_csv.exists():
            return

        with open(enum_csv, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                table_name = row['Table Name']
                column_name = row['Column Name']
                options = row['Options'].split(', ')

                if table_name not in self.enum_options:
                    self.enum_options[table_name] = {}
                self.enum_options[table_name][column_name] = options

    def generate_apps_script(self) -> str:
        """Generate the Apps Script code"""
        # Build schema JavaScript object
        schema_js = self.generate_schema_object()
        dependencies_js = self.generate_dependencies_object()

        # Read template
        template = self.get_apps_script_template()

        # Replace placeholders
        code = template.replace('{{SCHEMA}}', schema_js)
        code = code.replace('{{DEPENDENCIES}}', dependencies_js)
        code = code.replace('{{ORG_NAME}}', self.get_org_name())
        code = code.replace('{{GENERATED_DATE}}', self.get_timestamp())

        return code

    def generate_schema_object(self) -> str:
        """Generate JavaScript object for schema"""
        # Convert Python dict to JavaScript object literal
        # This is a simplified version; production would use proper JS generation
        js_lines = ['const SCHEMA = {']

        for table_name, columns in self.schema.items():
            js_lines.append(f"  '{table_name}': {{")
            js_lines.append(f"    columns: {{")

            for field_name, field_def in columns.items():
                js_lines.append(f"      '{field_name}': {{")
                js_lines.append(f"        type: '{field_def['type']}',")
                js_lines.append(f"        required: {str(field_def['required']).lower()},")

                if 'lookupTable' in field_def:
                    js_lines.append(f"        lookupTable: '{field_def['lookupTable']}',")
                    js_lines.append(f"        lookupColumn: '{field_def['lookupColumn']}',")

                # Add enum options if available
                if table_name in self.enum_options and field_name in self.enum_options[table_name]:
                    options = self.enum_options[table_name][field_name]
                    options_str = ', '.join([f"'{opt}'" for opt in options])
                    js_lines.append(f"        options: [{options_str}],")

                js_lines.append(f"      }},")

            js_lines.append(f"    }}"),
            js_lines.append(f"  }},")

        js_lines.append('};')
        return '\n'.join(js_lines)

    # ... more methods

    def generate_instructions(self):
        """Generate setup instructions"""
        instructions = f"""
# Google Sheets Validator Setup Instructions

Generated for: {self.get_org_name()}
Generated on: {self.get_timestamp()}

## Setup Steps

### 1. Create New Google Sheet
1. Go to sheets.google.com
2. Create a new blank spreadsheet
3. Name it: "DOSS Migration - {self.get_org_name()}"

### 2. Add Apps Script
1. In the sheet, click **Extensions > Apps Script**
2. Delete any existing code
3. Copy the entire contents of `google_sheets_validator.gs`
4. Paste into the Apps Script editor
5. Click **Save** (disk icon)
6. Close the Apps Script tab

### 3. Create Table Tabs
Create a new sheet (tab) for each of these tables:

{self.generate_table_list()}

For each tab:
1. Rename the tab to the exact table name (case-sensitive)
2. Add column headers in row 1 (see schema below)
3. Optionally add type hints in row 2 (will be grayed out)
4. Start data entry in row 3

### 4. Create System Tabs
Create two additional tabs:
- **Validation Errors** (will be populated by script)
- **Upload Order** (will be populated by script)

### 5. Run Validator
1. Refresh the page (or close and reopen the sheet)
2. You should see a new menu: **🔍 DOSS Migration**
3. Add data to your table tabs
4. Click **🔍 DOSS Migration > Validate All Data**
5. Review errors in the "Validation Errors" tab

## Table Schemas

{self.generate_table_schemas()}

## Notes
- The validator runs entirely in your browser (no external API calls)
- Data is validated against the hardcoded schema for {self.get_org_name()}
- Required fields are highlighted in light yellow
- ENUM fields have dropdown menus for valid values
- LOOKUP fields are validated against other tabs

## Troubleshooting
- **Menu doesn't appear**: Refresh the page, or run the `onOpen()` function manually in Apps Script
- **"Sheet not found" error**: Ensure tab names match table names exactly (case-sensitive)
- **Validation takes long time**: Reduce data set size or validate tables individually
"""

        output_file = self.data_model_dir / 'google_sheets_setup_instructions.md'
        with open(output_file, 'w') as f:
            f.write(instructions)

        print(f"✅ Generated: {output_file}")

# ... rest of implementation
```

---

## How Hard Is This To Implement?

### Complexity Assessment: **MEDIUM** ⭐⭐⭐☆☆

**Generator Script (Python):**
- **Easy**: Schema loading (reuse existing CSV parsing)
- **Easy**: JavaScript object literal generation (string templating)
- **Medium**: Apps Script template management
- **Medium**: Handling edge cases (special characters in names, etc.)

**Apps Script Template:**
- **Easy**: Basic validation logic (required, enum, lookup)
- **Medium**: Cross-tab lookup validation (building datasets)
- **Medium**: Error highlighting and formatting
- **Easy**: Topological sort (simpler than Python version)
- **Easy**: UI (custom menu, alerts)

**Overall Effort: 1-2 weeks**
- Week 1: Generator script, basic validation logic
- Week 2: Error highlighting, upload order, polish, testing

---

## Advantages of This Approach

✅ **Zero Infrastructure** - Runs entirely in Google Sheets, no servers
✅ **Familiar Interface** - Everyone knows spreadsheets
✅ **Self-Contained** - No API tokens, no external dependencies
✅ **Easy Distribution** - Share link, recipient makes a copy
✅ **Instance-Specific** - Validation hardcoded for target org (fast!)
✅ **Reproducible** - Re-generate for any org in minutes
✅ **Offline Capable** - Works without internet (after initial load)
✅ **Version Control** - Google Sheets built-in version history
✅ **Collaboration** - Multiple users can edit simultaneously

## Limitations

❌ **Google Sheets Limits** - 10M cells total, 40K rows per sheet
❌ **Performance** - Validation slower than Python for large datasets
❌ **JavaScript Required** - Can't reuse Python validation logic directly
❌ **Manual Updates** - Need to regenerate if schema changes
❌ **No Auto-Upload** - User must manually upload to DOSS after validation

---

## Next Steps

If you want to pursue this approach, I can:

1. **Build the generator script** - `generate_google_sheets_validator.py`
2. **Create Apps Script template** - Reusable validation logic
3. **Test with your Bootloader org** - Generate a working example
4. **Document edge cases** - Handle complex lookups, parent-child relationships

This is probably the **fastest and cheapest** option for your specific use case (single-instance validation). Would you like me to start building it?
