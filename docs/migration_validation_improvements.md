# Migration Validation Script Improvements

## Overview
This document describes the improvements made to the `validate_migration.py` script for validating DOSS data migrations.

## Issues Fixed

### 1. BOM Character Handling
**Problem:** CSV files with UTF-8 BOM (Byte Order Mark) characters were causing column name mismatches, leading to false validation errors.

**Solution:**
- Changed file encoding from `'utf-8'` to `'utf-8-sig'` when reading CSV files
- Added `_clean_column_name()` method to strip BOM characters from column names

### 2. Lookup Validation Accuracy
**Problem:** The script was searching for lookup values in the wrong columns. For example, it was looking for organization codes in the "Name" column when they actually existed in the "Parent Organization ID" column.

**Solution:**
- Modified lookup validation to only check the specific target column specified in the relationship
- Changed from searching all columns to targeted column validation

### 3. Missing Lookup Table Generation
**Problem:** When lookup target tables were missing from the migration, the script would fail validation without providing a solution.

**Solution:**
- Added automatic generation of missing lookup tables with minimal required data
- Generated tables include all unique values referenced in the source data
- Clear documentation in upload order about which files were auto-generated

### 4. Multi-Select Enum Validation
**Problem:** Enum fields that allowed multiple selections (e.g., "Land, Sea, Air") were incorrectly flagged as invalid even when all individual values were valid options.

**Solution:**
- Added logic to split comma-separated values and validate each individually
- Only flags as error if any individual value is not in the allowed options

### 5. Missing Column Addition
**Problem:** CSV files often lacked required columns that existed in the DOSS schema.

**Solution:**
- Automatically adds missing columns to CSV files
- Creates "_updated" versions of files with added columns
- Preserves original files for reference

### 6. File Organization
**Problem:** Modified files needed clear versioning to track changes.

**Solution:**
- Original files are backed up to `migration/original_backup/` directory
- Updated files are saved with "_updated" suffix
- Generated files are saved with "_generated" suffix
- Clear naming convention prevents confusion

## Key Features Added

### 1. Comprehensive Error Reporting
- Generates `validation_warnings.csv` with detailed row-level errors
- Includes invalid values and sample valid options
- Terminal output kept concise (warnings only in CSV file)

### 2. Smart Upload Order Generation
- Uses topological sorting to respect table dependencies
- Clearly marks modified and generated files
- Includes instructions for reviewing auto-generated content

### 3. Enhanced Upload Instructions
The `upload_order_with_instructions.txt` file now includes:
- Clear sections for modified files, generated files, and upload order
- Source information for all generated files
- Column addition details for modified files
- Backup location reference

### 4. Robust Data Handling
- Handles empty cells and missing data gracefully
- Preserves all original data while adding required columns
- Maintains data integrity during transformations

## Usage Example

```bash
# Run validation on extracted data model
python3 scripts/validate_migration.py Bootloader_Complete_Data_Model_20250926_015957

# Output includes:
# - migration/original_backup/        # Backup of original files
# - migration/*_updated.csv           # Files with added columns
# - migration/*_generated.csv         # Auto-generated lookup tables
# - migration/validation_warnings.csv # Detailed validation errors
# - migration/upload_order_with_instructions.txt # Upload sequence
```

## Technical Implementation Details

### File Encoding
```python
# Use utf-8-sig to handle BOM characters
with open(file_path, 'r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
```

### Lookup Validation
```python
# Only check the specific target column
target_col = lookup_rel.target_column
if target_col and target_col.name in target_row:
    if value == target_row[target_col.name]:
        found = True
        break
```

### Multi-Select Enum Validation
```python
# Split comma-separated values for multi-select enums
if ',' in value:
    individual_values = [v.strip() for v in value.split(',')]
    all_valid = all(v in enum_col.enum_options for v in individual_values if v)
    if all_valid and individual_values:
        continue  # Valid multi-select
```

### File Backup Strategy
```python
# Create backup directory for original files
def create_backup(self):
    self.backup_dir = self.migration_dir / 'original_backup'
    self.backup_dir.mkdir(exist_ok=True)
    return self.backup_dir

# Copy original to backup before modification
backup_file = self.backup_dir / original_file.name
if not backup_file.exists():
    shutil.copy2(original_file, backup_file)
```

## Benefits

1. **Reduced False Positives:** BOM handling and targeted column validation eliminate most incorrect error reports
2. **Automated Fixes:** Missing columns and lookup tables are automatically handled
3. **Clear Audit Trail:** Original files preserved, all changes documented
4. **Better User Experience:** Concise terminal output with detailed CSV reports
5. **Production Ready:** Handles real-world data issues gracefully

## Testing

The script has been tested with:
- Files containing BOM characters
- Multi-select enum fields
- Missing lookup target tables
- Circular table dependencies
- Large datasets with hundreds of rows
- Complex schemas with 30+ columns per table

## Future Enhancements

Potential areas for further improvement:
- Add data type validation (dates, numbers, etc.)
- Support for custom validation rules
- Parallel processing for large datasets
- Integration with DOSS API for direct uploads
- Rollback functionality for failed migrations