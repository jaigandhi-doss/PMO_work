# DOSS Data Migration Validator

## Overview

The migration validator script (`validate_migration.py`) helps ensure data integrity when uploading CSV files to a DOSS instance. It validates that your data matches the expected schema, checks lookup column references, validates enum values, and generates an optimal upload order based on table dependencies.

## Key Features

### 1. **Schema Validation**
- Verifies CSV columns match the target table's schema
- Identifies missing required fields
- Warns about extra columns not in the schema

### 2. **Lookup Validation**
- Ensures lookup column values exist in referenced tables
- Handles both single and array lookup types
- Validates cross-table references

### 3. **Enum Validation**
- Checks that enum column values match allowed options
- Uses enum definitions from the extracted data model
- Prevents upload errors due to invalid enum values

### 4. **Dependency Analysis**
- Analyzes table relationships and dependencies
- Generates optimal upload order
- Detects circular dependencies

## Usage

### Prerequisites

1. First, extract a complete data model using:
   ```bash
   python3 scripts/retrieve_complete_data_model.py <organization_id>
   ```

2. This creates a directory with the extracted data model, e.g.:
   ```
   Bootloader_Complete_Data_Model_20250925_162013/
   ├── Bootloader_tables_and_fields.csv
   ├── schemas/
   ├── visualizations/
   └── complete_data_model.json
   ```

### Preparing Migration Data

1. Create a `migration` subdirectory in the extracted data model folder:
   ```bash
   mkdir Bootloader_Complete_Data_Model_20250925_162013/migration
   ```

2. Add CSV files to the migration folder, named after the target tables:
   ```
   migration/
   ├── Contacts.csv
   ├── Products.csv
   ├── Orders.csv
   └── Order Items.csv
   ```

   **Important:** CSV filenames must match table names exactly (case-insensitive)

### Running Validation

```bash
python3 scripts/validate_migration.py <data_model_directory>
```

Example:
```bash
python3 scripts/validate_migration.py output/Bootloader_Complete_Data_Model_20250925_162013
```

### Output

The validator generates:

1. **Console Report** - Summary of validation results
2. **validation_errors.csv** - Detailed list of all validation errors (if any)
3. **upload_order.txt** - Recommended order for uploading files

## Example Workflow

### 1. Set Up Example Migration
```bash
# Create sample migration files for testing
python3 scripts/setup_migration_example.py output/Bootloader_Complete_Data_Model_20250925_162013
```

### 2. Run Validation
```bash
python3 scripts/validate_migration.py output/Bootloader_Complete_Data_Model_20250925_162013
```

### 3. Review Output
```
MIGRATION VALIDATION REPORT
============================================================
Data Model Directory: output/Bootloader_Complete_Data_Model_20250925_162013
Migration Directory: output/Bootloader_Complete_Data_Model_20250925_162013/migration
Tables to Migrate: 4

Migration Data Summary:
  Contacts: 3 rows
  Products: 3 rows
  Orders: 4 rows
  Order Items: 4 rows
  Total: 14 rows

Validation Results:
  ❌ Found 2 validation errors:

  LOOKUP_NOT_FOUND (2 errors):
    - Orders (row 4, column 'Customer')
      Lookup value 'CONT999' not found in Contacts.ID
    - Order Items (row 4, column 'Product')
      Lookup value 'PROD999' not found in Products.ID

============================================================
RECOMMENDED UPLOAD ORDER
============================================================

Upload the CSV files in this order to satisfy dependencies:

  1. Contacts (no dependencies)
     File: migration/Contacts.csv
  2. Products (no dependencies)
     File: migration/Products.csv
  3. Orders (depends on: Contacts)
     File: migration/Orders.csv
  4. Order Items (depends on: Orders, Products)
     File: migration/Order Items.csv
```

## Understanding Validation Errors

### LOOKUP_NOT_FOUND
**Problem:** A lookup column contains a value that doesn't exist in the referenced table.

**Example:**
```
Orders (row 4, column 'Customer')
Lookup value 'CONT999' not found in Contacts.ID
```

**Solution:** Either:
- Add the missing record to the referenced table (Contacts)
- Correct the value in the source table (Orders)
- Remove the row if it's invalid

### ENUM_INVALID
**Problem:** An enum column contains a value not in the allowed options.

**Example:**
```
Products (row 3, column 'Category')
Value 'Electronics' not in allowed enum options
Valid values: Hardware, Software, Services
```

**Solution:** Change the value to one of the allowed options.

### SCHEMA_MISMATCH
**Problem:** Required columns are missing from the CSV file.

**Example:**
```
Contacts (row 0, column 'ID')
Required column 'ID' missing from CSV
```

**Solution:** Add the missing column to your CSV file.

## Best Practices

### 1. Complete Dependencies
Include all tables that are referenced by lookup columns, even if they're not being updated:
```
✓ Include both Orders and Contacts if Orders looks up to Contacts
✗ Don't include Orders without Contacts
```

### 2. Use Consistent IDs
Ensure ID values match exactly between tables:
```
✓ Contacts.ID: "CONT001" → Orders.Customer: "CONT001"
✗ Contacts.ID: "CONT001" → Orders.Customer: "cont001" (case mismatch)
```

### 3. Validate Before Upload
Always run validation before attempting to upload to DOSS:
```bash
# Validate first
python3 scripts/validate_migration.py <data_model_dir>

# Fix any errors
# ... edit CSV files ...

# Re-validate
python3 scripts/validate_migration.py <data_model_dir>

# Upload only after validation passes
```

### 4. Follow Upload Order
Upload files in the recommended order to avoid dependency errors:
```
1. Upload parent tables first
2. Upload lookup target tables before dependent tables
3. Upload child tables after parent tables
```

## Troubleshooting

### "No tables_and_fields.csv file found"
**Solution:** Ensure you're pointing to a valid extracted data model directory.

### "No CSV files found in migration directory"
**Solution:** Create the migration subdirectory and add CSV files.

### "No table definition found for 'TableName'"
**Solution:** Check that CSV filename matches the table name exactly.

### Circular Dependencies Warning
**Solution:** Review table relationships. May need to:
1. Upload initial data without certain lookups
2. Update lookups in a second pass
3. Restructure data model if possible

## Advanced Usage

### Partial Migrations
You don't need to migrate all tables:
```
migration/
├── Contacts.csv     # Only updating these three tables
├── Orders.csv
└── Order Items.csv
```

### Handling Large Datasets
For large migrations:
1. Split data into batches
2. Validate each batch separately
3. Upload in sequence following dependencies

### Custom Validation Rules
The validator can be extended with custom rules by modifying the `MigrationValidator` class:
```python
def validate_custom_business_rules(self):
    """Add custom validation logic here"""
    # Example: Ensure all orders have at least one item
    pass
```

## Integration with DOSS Upload

After successful validation:

1. Log into DOSS admin interface
2. Navigate to the target organization
3. Upload CSV files in the order specified by `upload_order.txt`
4. Monitor upload status and handle any runtime errors
5. Verify data integrity after upload

## Limitations

- Validator assumes CSV column names match schema field names
- Formula fields are not validated (computed server-side)
- Complex validation rules defined in DOSS are not checked
- Real-time data changes in DOSS are not reflected

## Support

For issues or questions:
- Review validation error details in `validation_errors.csv`
- Check that data model is up-to-date
- Ensure CSV formatting is correct (UTF-8, proper delimiters)
- Verify table and column names match exactly