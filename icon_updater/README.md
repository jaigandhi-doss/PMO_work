# Icon Updater - Table Extraction Script

## Overview

`extract_tables.py` extracts table IDs and their associated icon IDs from the `GetIconsForOrganization.json` file for a specific organization.

## What It Does

The script:
1. Reads the `GetIconsForOrganization.json` file
2. Searches through all icons and their associated tables
3. Filters tables belonging to organization ID `b70991b4-e31d-4a19-b3bc-f62e58eb3653` (Smalls)
4. Extracts the table ID, table name, icon ID, and icon name for each match
5. Outputs results to console and saves them to `extracted_tables.csv`

## Usage

```bash
python extract_tables.py
```

## Output

The script produces:
- **Console output**: Human-readable list of all matching tables with their details
- **extracted_tables.csv**: CSV file with columns:
  - `table_id`: Unique identifier for the table
  - `table_name`: Display name of the table
  - `icon_id`: Unique identifier for the associated icon
  - `icon_name`: Filename of the icon (e.g., "user-line.svg")

## Customization

To extract tables for a different organization, modify the `TARGET_ORG_ID` variable at the top of the script.