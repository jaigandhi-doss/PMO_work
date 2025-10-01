# CSV Cleaning Script Documentation

## Overview

`clean_csv_files.py` is a Python script that automatically cleans CSV files by removing type hint rows and columns that are used for internal documentation but should not be uploaded to production systems.

## Purpose

This script addresses a common pattern in the Athena Club data model where CSV files contain:
- A **type hint column** (last column) labeled `TYPE_HINT_DELETE_BEFORE_UPLOAD`
- A **type hint row** (second row) containing data type specifications with the text `TYPE HINT ROW, DELETE BEFORE UPLOADING`

These elements are useful during development and data modeling but must be removed before uploading to the actual system.

## What It Does

The script performs the following operations:

1. **Scans** all CSV files recursively in the directory and its subdirectories
2. **Identifies** files with the type hint pattern
3. **Removes** the last column from all rows (the type hint column)
4. **Removes** the second row (the type hints row)
5. **Overwrites** the original files with the cleaned data
6. **Reports** a summary of cleaned and skipped files

## File Pattern Example

### Before Cleaning:
```csv
Name,Email,Status,TYPE_HINT_DELETE_BEFORE_UPLOAD
TEXT,TEXT,ENUM: {Active, Inactive},"TYPE HINT ROW, DELETE BEFORE UPLOADING"
John Doe,john@example.com,Active,
Jane Smith,jane@example.com,Inactive,
```

### After Cleaning:
```csv
Name,Email,Status
John Doe,john@example.com,Active
Jane Smith,jane@example.com,Inactive
```

## Requirements

- **Python 3.x** (uses standard library only)
- **Read/Write permissions** for CSV files in the directory

## Usage

### Basic Usage

```bash
python3 clean_csv_files.py
```

The script automatically:
- Runs from the directory where it's located
- Finds all `.csv` files recursively
- Processes only files with the type hint pattern
- Skips files that don't match the pattern

### From a Different Directory

```bash
cd /path/to/Athena_Club_Data_Model
python3 clean_csv_files.py
```

### Making It Executable

```bash
chmod +x clean_csv_files.py
./clean_csv_files.py
```

## Output

The script provides detailed output during execution:

```
Scanning directory: /path/to/directory

Found 82 CSV files

  ✓ Cleaned Organizations.csv
  ✓ Cleaned SKUs.csv
  ⏩ Skipping validation_warnings.csv: No type hint column found
  ✓ Cleaned Sales Orders.csv
  ...

============================================================
Summary:
  Cleaned: 58 files
  Skipped: 24 files
  Total:   82 files
============================================================
```

### Status Indicators:
- `✓` - File was successfully cleaned
- `⏩` - File was skipped (no type hint pattern found)
- `✗` - Error occurred during processing

## Files Affected

The script processes CSV files that meet **both** criteria:
1. Last column header contains `TYPE_HINT_DELETE_BEFORE_UPLOAD`
2. Has at least 2 rows (header + type hint row)

Files that don't match this pattern are automatically skipped and remain unchanged.

## Safety Features

- **Non-destructive for non-matching files**: Files without the type hint pattern are left untouched
- **Validation**: Checks for the presence of required markers before processing
- **Error handling**: Catches and reports errors without stopping the entire process
- **UTF-8 encoding**: Properly handles special characters in CSV data

## Important Notes

⚠️ **This script modifies files in place. Make sure you have backups before running if needed.**

### When to Run
- Before uploading CSV files to the production system
- After exporting data from the data modeling tools
- As part of a data migration preparation pipeline

### What Gets Preserved
- First row (headers) minus the last column
- All data rows (row 3 onwards) minus the last column
- CSV formatting and encoding
- File names and directory structure

### What Gets Removed
- Second row (type hints)
- Last column (type hint marker column)

## Example Use Cases

### Single Run Before Upload
```bash
# Navigate to data directory
cd /path/to/Athena_Club_Data_Model

# Run the cleaning script
python3 clean_csv_files.py

# Review the summary to ensure expected files were cleaned
```

### Integration with Automation
```bash
#!/bin/bash
# Automated data preparation pipeline

cd /path/to/data
python3 clean_csv_files.py

if [ $? -eq 0 ]; then
    echo "CSV files cleaned successfully"
    # Continue with upload process
else
    echo "Error cleaning CSV files"
    exit 1
fi
```

## Troubleshooting

### Script doesn't find any files
- Ensure you're running it from the correct directory
- Check that CSV files have the `.csv` extension (case-sensitive on some systems)

### Files are skipped unexpectedly
- Verify that the last column header is exactly `TYPE_HINT_DELETE_BEFORE_UPLOAD`
- Check that there are at least 2 rows in the file

### Permission errors
```bash
# Fix permission issues
chmod 644 *.csv
```

### Encoding errors
The script uses UTF-8 encoding by default. If you encounter encoding errors, ensure your CSV files are UTF-8 encoded.

## Version History

- **v1.0** - Initial release
  - Recursive CSV file scanning
  - Type hint row and column removal
  - Summary reporting

## Support

For issues or questions, refer to the main project documentation or contact the data engineering team.

---

**Last Updated**: October 2025
**Script Location**: `clean_csv_files.py`
**Python Version**: 3.x+
