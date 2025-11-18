#!/usr/bin/env python3
"""
Generate Google Sheets validator with pre-populated dependency data

For migrating data into a table that already has data in DOSS.
Downloads existing data from dependency tables and creates an Excel workbook
that can be uploaded to Google Sheets.

Usage:
    python3 scripts/generate_existing_table_gsheet.py <table_name> <org_id> [options]

Examples:
    # Basic usage
    python3 scripts/generate_existing_table_gsheet.py "Products" abc-123-org-id

    # With existing data model (faster)
    python3 scripts/generate_existing_table_gsheet.py "Products" abc-123 \\
        --data-model-dir ./Extracted_Orgs/Bootloader_v1.0.2/

    # Higher row limit
    python3 scripts/generate_existing_table_gsheet.py "Sales Orders" abc-123 \\
        --row-limit 5000

    # Exclude target table data (headers only)
    python3 scripts/generate_existing_table_gsheet.py "Products" abc-123 \\
        --target-only-headers
"""

import sys
import os
import json
import argparse
import csv
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Set, Optional

# Add src to path for main imports
project_root = Path(__file__).parent.parent
src_path = str(project_root / 'src')
sys.path.insert(0, src_path)

# Import from main src
from config import get_auth_token
from doss_api import DossAPI
from data_discovery import DataDiscovery
from data_model import DataModel, Table, Column, Workspace
from table_data_download import DossDataAPIV3

# Import google_sheets_validator functions using importlib to avoid conflicts
import importlib.util

gsheet_validator_script = project_root / 'google_sheets_validator' / 'generate_validator.py'
spec = importlib.util.spec_from_file_location("gsheet_generate_validator", gsheet_validator_script)
gsheet_module = importlib.util.module_from_spec(spec)

# Save current sys.path and replace with google_sheets_validator paths ONLY
old_sys_path = sys.path.copy()
gsheet_validator_path = str(project_root / 'google_sheets_validator')
gsheet_validator_src = str(project_root / 'google_sheets_validator' / 'src')

# Set sys.path to prioritize google_sheets_validator
sys.path = [gsheet_validator_src, gsheet_validator_path] + old_sys_path

# Clear any cached schema_parser to force re-import
if 'schema_parser' in sys.modules:
    del sys.modules['schema_parser']

# Execute the module (it will now use google_sheets_validator's schema_parser)
spec.loader.exec_module(gsheet_module)

# Restore original sys.path
sys.path = old_sys_path

# Get the functions we need
generate_validator = gsheet_module.generate_validator
extract_org_name = gsheet_module.extract_org_name


class ExistingTableGsheetGenerator:
    """Generate validator with pre-populated dependency data"""

    def __init__(self, table_name: str, org_id: str, data_model_dir: Optional[Path] = None, row_limit: int = 1000):
        self.table_name = table_name
        self.org_id = org_id
        self.data_model_dir = data_model_dir
        self.row_limit = row_limit
        self.timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.data_model: Optional[DataModel] = None

    def generate(self, output_dir: Path, target_only_headers: bool = False):
        """Main generation workflow"""

        print("="*70)
        print(f"EXISTING TABLE GOOGLE SHEETS VALIDATOR GENERATOR")
        print(f"Target Table: {self.table_name}")
        print("="*70)
        print()

        # Step 1: Get data model
        self.data_model = self._get_or_extract_data_model()

        # Step 2: Identify dependencies
        dependencies = self._analyze_dependencies()

        # Step 3: Download data
        include_target = not target_only_headers
        table_data = self._download_dependency_data(dependencies, include_target)

        # Step 4: Generate validator
        self._generate_validator_script(output_dir, dependencies)

        # Step 5: Create Excel workbook
        excel_path = self._create_excel_workbook(
            output_dir,
            dependencies,
            table_data,
            target_only_headers
        )

        # Step 6: Generate instructions
        self._generate_instructions(
            output_dir,
            excel_path,
            dependencies,
            table_data,
            target_only_headers
        )

        print()
        print("="*70)
        print("✅ SUCCESS!")
        print("="*70)
        print(f"Output directory: {output_dir}")
        print(f"Excel workbook: {excel_path.name}")
        print()
        print("Next steps:")
        print("  1. Upload Excel to Google Drive")
        print("  2. Open with Google Sheets (converts automatically)")
        print("  3. Add Apps Script code from .gs file")
        print("  4. Click DOSS → Setup Tables (formats everything)")
        print("  5. Add your new data below existing rows")
        print("  6. Click DOSS → Validate All Data")
        print()

    def _get_or_extract_data_model(self) -> DataModel:
        """Get data model from existing extraction or extract on-the-fly"""

        if self.data_model_dir:
            # Convert to absolute path
            data_model_path = Path(self.data_model_dir).resolve()

            if not data_model_path.exists():
                print(f"⚠️  Data model directory not found: {data_model_path}")
                print(f"Extracting data model from organization {self.org_id}...")
                return self._extract_data_model()

            print(f"Loading data model from {data_model_path}...")
            return self._load_data_model_from_dir(data_model_path)
        else:
            print(f"Extracting data model from organization {self.org_id}...")
            return self._extract_data_model()

    def _load_data_model_from_dir(self, data_model_dir: Path) -> DataModel:
        """Load data model from extracted directory"""

        # Look for the complete_data_model.json file
        json_file = data_model_dir / 'complete_data_model.json'

        if json_file.exists():
            print(f"  ✓ Loading from complete_data_model.json")
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return self._deserialize_data_model(data)
        else:
            # Also check in data_model subdirectory (alternative structure)
            json_file_alt = data_model_dir / 'data_model' / 'complete_data_model.json'
            if json_file_alt.exists():
                print(f"  ✓ Loading from data_model/complete_data_model.json")
                with open(json_file_alt, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return self._deserialize_data_model(data)

            print(f"  ⚠️  complete_data_model.json not found in {data_model_dir}")
            print(f"  Expected at: {json_file}")
            print(f"  Or at: {json_file_alt}")
            print(f"  Extracting fresh data model instead...")
            return self._extract_data_model()

    def _deserialize_data_model(self, data: Dict) -> DataModel:
        """Deserialize data model from dictionary"""

        # Create data model
        data_model = DataModel(
            organization_id=data['organization_id'],
            organization_name=data.get('organization_name')
        )

        # Reconstruct tables
        for table_id, table_data in data.get('tables', {}).items():
            table = Table(
                id=table_data['id'],
                name=table_data['name'],
                parent_table_id=table_data.get('parent_table_id'),
                parent_table_name=table_data.get('parent_table_name'),
                child_table_ids=table_data.get('child_table_ids', []),
                workspace_ids=table_data.get('workspace_ids', [])
            )

            # Reconstruct columns
            for col_data in table_data.get('columns', []):
                column = Column(
                    id=col_data['id'],
                    name=col_data['name'],
                    type=col_data['type'],
                    lookup_table_id=col_data.get('lookup_table_id'),
                    lookup_table_name=col_data.get('lookup_table_name'),
                    lookup_column_id=col_data.get('lookup_column_id'),
                    lookup_column_name=col_data.get('lookup_column_name'),
                    lookup_group_id=col_data.get('lookup_group_id'),
                    lookup_group_label=col_data.get('lookup_group_label'),
                    order=col_data.get('order', 0),
                    enum_options=col_data.get('enum_options', []),
                    index_autogenerate=col_data.get('index_autogenerate', False),
                    is_nullable=col_data.get('is_nullable', True),
                    raw_schema=col_data.get('raw_schema')
                )
                table.columns.append(column)

            data_model.add_table(table)

        # Reconstruct workspaces
        for workspace_id, workspace_data in data.get('workspaces', {}).items():
            workspace = Workspace(
                id=workspace_data['id'],
                name=workspace_data['name'],
                table_ids=workspace_data.get('table_ids', [])
            )
            data_model.add_workspace(workspace)

        return data_model

    def _extract_data_model(self) -> DataModel:
        """Extract data model from DOSS API"""

        api = DossAPI()
        discovery = DataDiscovery(api)

        data_model = discovery.discover_all_tables(self.org_id, fetch_schemas=True)

        print(f"  ✓ Extracted {len(data_model.tables)} tables")
        print()

        return data_model

    def _analyze_dependencies(self) -> Set[str]:
        """Identify all tables that target table depends on"""

        print(f"Analyzing dependencies for '{self.table_name}'...")

        # Verify table exists
        target_table = self.data_model.get_table_by_name(self.table_name)
        if not target_table:
            available = ', '.join(sorted([t.name for t in list(self.data_model.tables.values())[:10]]))
            raise ValueError(
                f"Table '{self.table_name}' not found in data model. "
                f"Available tables: {available}..."
            )

        # Get transitive dependencies
        dependencies = self._get_transitive_dependencies(target_table)

        # If target is a child table, include parent
        if target_table.parent_table_name:
            dependencies.add(target_table.parent_table_name)
            print(f"  ℹ️  '{self.table_name}' is a child of '{target_table.parent_table_name}'")

        print(f"  ✓ Found {len(dependencies)} dependency tables")
        for dep in sorted(dependencies):
            print(f"    • {dep}")
        print()

        return dependencies

    def _get_transitive_dependencies(self, table: Table) -> Set[str]:
        """Get all transitive dependencies (recursive)"""

        result = set()
        to_process = [table]
        visited = set()

        while to_process:
            current = to_process.pop()
            if current.id in visited:
                continue
            visited.add(current.id)

            # Get lookup dependencies
            for col in current.columns:
                if col.is_lookup and col.lookup_table_name:
                    if col.lookup_table_name not in result:
                        result.add(col.lookup_table_name)
                        # Add the dependency table to process queue
                        dep_table = self.data_model.get_table_by_name(col.lookup_table_name)
                        if dep_table:
                            to_process.append(dep_table)

        return result

    def _download_dependency_data(self, dependencies: Set[str], include_target: bool) -> Dict[str, List[Dict]]:
        """Download existing data from DOSS for dependency tables"""

        print(f"Downloading existing data from DOSS...")
        print(f"  Row limit: {self.row_limit} per table")
        print()

        table_data = {}
        api = DossDataAPIV3()

        # Determine which tables to download
        tables_to_download = set(dependencies)
        if include_target:
            tables_to_download.add(self.table_name)

        for table_name in sorted(tables_to_download):
            table = self.data_model.get_table_by_name(table_name)
            if not table:
                print(f"  ⚠️  Skipping {table_name}: table not found")
                continue

            print(f"  Downloading {table_name}...", end=" ", flush=True)

            try:
                # Download rows
                rows = api.download_all_table_rows(
                    table_id=table.id,
                    batch_size=500,
                    max_rows=self.row_limit
                )

                # Convert to dict format with column names
                column_map = {col.id: col.name for col in table.columns}

                formatted_rows = []
                for row in rows:
                    formatted_row = {}

                    # Add Row ID
                    formatted_row['Row ID'] = row.get('id', '')

                    # Add cell data
                    for cell in row.get('cells', []):
                        col_id = cell.get('column', {}).get('id')
                        if col_id and col_id in column_map:
                            col_name = column_map[col_id]
                            # Use userVisibleValue for display
                            formatted_row[col_name] = cell.get('userVisibleValue', '')

                    formatted_rows.append(formatted_row)

                table_data[table_name] = formatted_rows
                print(f"✓ {len(formatted_rows)} rows")

                if len(formatted_rows) >= self.row_limit:
                    print(f"    ⚠️  Truncated at {self.row_limit} rows")

            except Exception as e:
                print(f"❌ Error: {e}")
                table_data[table_name] = []

        print()
        return table_data

    def _generate_validator_script(self, output_dir: Path, dependencies: Set[str]):
        """Generate Google Sheets validator script"""

        print("Generating Google Sheets validator script...")

        # Create table filter (target + dependencies)
        table_filter = {self.table_name} | dependencies

        # Use existing validator generator
        generate_validator(
            data_model_dir=self.data_model_dir or Path('.'),  # Won't actually use this
            output_dir=output_dir,
            table_filter=table_filter,
            include_dependencies=False  # We already expanded dependencies
        )

        print()

    def _generate_type_hint(self, col: Column) -> str:
        """Generate type hint string for a column (like what goes in row 3)"""

        # Build the base type hint
        if col.is_required:
            prefix = "REQUIRED - "
        else:
            prefix = ""

        # Enum type
        if col.enum_options:
            options_str = ', '.join(col.enum_options)
            return f"{prefix}ENUM: {{{options_str}}}"

        # Lookup type
        if col.is_lookup and col.lookup_table_name and col.lookup_column_name:
            return f"{prefix}LOOKUP TO: {col.lookup_column_name} ON {col.lookup_table_name}"

        # Other types
        type_name = col.type.upper()
        if type_name == 'STRING':
            type_name = 'TEXT'
        elif type_name == 'DATE':
            return f"{prefix}DATE (YYYY-MM-DD)"

        return f"{prefix}{type_name}"

    def _create_excel_workbook(
        self,
        output_dir: Path,
        dependencies: Set[str],
        table_data: Dict[str, List[Dict]],
        target_only_headers: bool
    ) -> Path:
        """Create multi-sheet Excel with data (no formatting)"""

        print("Creating Excel workbook...")

        try:
            import openpyxl
        except ImportError:
            print("  ❌ openpyxl not installed. Install with: pip install openpyxl")
            raise

        wb = openpyxl.Workbook()
        wb.remove(wb.active)  # Remove default sheet

        # Create sheets: target first, then dependencies
        # Use dict.fromkeys() to remove duplicates while preserving order (target first)
        all_tables = list(dict.fromkeys([self.table_name] + sorted(dependencies)))

        for table_name in all_tables:
            table = self.data_model.get_table_by_name(table_name)
            if not table:
                print(f"  ⚠️  Skipping {table_name}: table not found")
                continue

            ws = wb.create_sheet(table_name[:31])  # Excel sheet name limit

            # Get columns (exclude formula and autogenerated ID)
            columns = [
                col for col in table.columns
                if not (col.raw_schema and (
                    col.raw_schema.get('isReadOnly') or
                    col.raw_schema.get('indexAutogenerate')
                ))
            ]
            columns.sort(key=lambda c: c.order)

            # Row 1: Headers
            for col_idx, col in enumerate(columns, 1):
                ws.cell(1, col_idx, col.name)

            # Row 2: Field descriptions
            for col_idx, col in enumerate(columns, 1):
                # Get description from raw_schema if available
                field_desc = ''
                if col.raw_schema and 'description' in col.raw_schema:
                    field_desc = col.raw_schema['description']
                ws.cell(2, col_idx, field_desc)

            # Row 3: Type hints
            for col_idx, col in enumerate(columns, 1):
                # Generate type hint
                type_hint = self._generate_type_hint(col)
                ws.cell(3, col_idx, type_hint)

            # Data rows (row 4+)
            is_target = (table_name == self.table_name)

            if is_target and target_only_headers:
                # Target table: headers only, no data
                print(f"  ✓ {table_name} (headers only)")
            elif table_name in table_data:
                rows = table_data[table_name]

                for row_idx, row_data in enumerate(rows, 4):  # Start at row 4 (after headers, descriptions, type hints)
                    for col_idx, col in enumerate(columns, 1):
                        value = row_data.get(col.name, '')
                        ws.cell(row_idx, col_idx, value)

                if is_target:
                    print(f"  ✓ {table_name} ({len(rows)} existing rows)")
                else:
                    print(f"  ✓ {table_name} ({len(rows)} rows)")
            else:
                print(f"  ✓ {table_name} (no data)")

        # Save workbook
        safe_name = self.table_name.replace(' ', '_').replace('/', '_')
        filename = f"{safe_name}_Migration_Data.xlsx"
        excel_path = output_dir / filename
        wb.save(excel_path)

        print(f"  ✓ Saved: {filename}")
        print()

        return excel_path

    def _generate_instructions(
        self,
        output_dir: Path,
        excel_path: Path,
        dependencies: Set[str],
        table_data: Dict[str, List[Dict]],
        target_only_headers: bool
    ):
        """Generate custom setup instructions"""

        print("Generating setup instructions...")

        org_name = self.data_model.organization_name or self.org_id
        download_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        target_row_count = len(table_data.get(self.table_name, [])) if not target_only_headers else 0

        instructions = f"""# Google Sheets Validator - Setup Instructions
## Pre-Populated Migration for: {self.table_name}

**Organization**: {org_name}
**Generated on**: {download_date}
**Target table**: {self.table_name}
**Dependency tables**: {len(dependencies)}
**Row limit per table**: {self.row_limit}

---

## Overview

This validator is pre-configured for migrating data into the **{self.table_name}** table in an organization that already has data.

**What's included:**
- Target table ({self.table_name}): {"Headers only" if target_only_headers else f"{target_row_count} existing rows"}
- Dependency tables: Pre-populated with existing DOSS data for lookup validation

---

## Setup Steps

### 1. Upload Excel to Google Drive

1. Go to [drive.google.com](https://drive.google.com)
2. Click **New → File upload**
3. Select `{excel_path.name}`
4. Wait for upload to complete

### 2. Convert to Google Sheets

1. Right-click the uploaded Excel file
2. Select **Open with → Google Sheets**
3. This creates a new Google Sheet with all your data

### 3. Add Apps Script

1. In the Google Sheet, click **Extensions → Apps Script**
2. Delete any existing code in the editor
3. Open `google_sheets_validator.gs` from the downloaded folder
4. Copy the **entire** contents
5. Paste into the Apps Script editor
6. Click **Save** (disk icon in toolbar)
7. Close the Apps Script tab

### 4. Format Tables (IMPORTANT!)

1. **Refresh the page** (Cmd+R / Ctrl+R)
2. You should see a new menu: **🔍 DOSS**
3. Click **DOSS → Setup Tables**
4. Wait for setup to complete (~30 seconds)

This will:
- Add field description rows (row 2)
- Add type hint rows (row 3)
- Apply header formatting and colors
- Gray out formula columns
- Protect read-only rows
- Your existing data moves from row 2 → row 4

### 5. Add New Data

"""

        if target_only_headers:
            instructions += f"""- **{self.table_name}** tab: Add your new rows starting at row 4
"""
        else:
            instructions += f"""- **{self.table_name}** tab: Scroll to bottom (row {target_row_count + 4}), add your new rows below existing data
"""

        instructions += f"""- **Dependency tabs**: Already populated from DOSS (for lookup validation)

### 6. Validate

1. Click **DOSS → Validate All Data**
2. Review any errors in "Validation Issues" tab
3. Fix errors and re-validate
4. When validation passes, export and upload!

---

## Table Details

### Target Table: {self.table_name}
"""

        target_table = self.data_model.get_table_by_name(self.table_name)
        if target_table:
            if target_table.is_child_table:
                instructions += f"- **Type**: Child table of {target_table.parent_table_name}\n"
            instructions += f"- **Columns**: {len(target_table.columns)}\n"
            if not target_only_headers and self.table_name in table_data:
                instructions += f"- **Existing rows**: {len(table_data[self.table_name])}\n"

        instructions += f"""

### Dependency Tables ({len(dependencies)} tables)

"""

        for dep_name in sorted(dependencies):
            dep_table = self.data_model.get_table_by_name(dep_name)
            row_count = len(table_data.get(dep_name, [])) if dep_name in table_data else 0

            if dep_table:
                instructions += f"- **{dep_name}**: {len(dep_table.columns)} columns, {row_count} rows\n"

        instructions += f"""

---

## Important Notes

⚠️ **Data Freshness**: Dependency data was downloaded on {download_date}. If DOSS data changed since then, re-run the generator.

"""

        if not target_only_headers:
            instructions += f"""⚠️ **Target Table Data**: The "{self.table_name}" tab contains {target_row_count} existing rows from DOSS (starting at row 4 after setup). Add your NEW data below the existing rows.

"""

        instructions += f"""⚠️ **Dependency Tables**: Do NOT edit these tabs unless you also want to update that data in DOSS. They're pre-populated for lookup validation only.

⚠️ **Validation**: Lookup validation checks against the pre-populated dependency data. If you reference a value that doesn't exist in the dependency tables, validation will fail.

---

## Troubleshooting

**Menu doesn't appear after step 4**
- Refresh the page again (Cmd+R / Ctrl+R)
- Or: In Apps Script, click **Run → onOpen**

**"Setup Tables" takes too long**
- This is normal for large datasets (30-60 seconds)
- Be patient, don't refresh during setup

**Validation fails for lookup values**
- Verify the value exists in the dependency table
- Check for typos or extra spaces
- Remember: lookup validation is case-insensitive

**Need more rows from a dependency table**
- Re-run the generator with `--row-limit 5000` (or higher)

---

## Re-generating

To regenerate with different options:

```bash
# Include more rows
python3 scripts/generate_existing_table_gsheet.py "{self.table_name}" {self.org_id} \\
    --row-limit 5000

# Use cached data model (faster)
python3 scripts/generate_existing_table_gsheet.py "{self.table_name}" {self.org_id} \\
    --data-model-dir {self.data_model_dir or './Extracted_Orgs/...'}

# Target table headers only (no existing data)
python3 scripts/generate_existing_table_gsheet.py "{self.table_name}" {self.org_id} \\
    --target-only-headers
```

---

**Generated by**: ROBOPMO existing-table-gsheet
**Version**: 1.0.0
"""

        instructions_file = output_dir / 'SETUP_INSTRUCTIONS.md'
        with open(instructions_file, 'w', encoding='utf-8') as f:
            f.write(instructions)

        print(f"  ✓ Saved: SETUP_INSTRUCTIONS.md")
        print()


def main():
    parser = argparse.ArgumentParser(
        description='Generate Google Sheets validator with pre-populated dependency data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    parser.add_argument(
        'table_name',
        help='Target table to migrate data into'
    )

    parser.add_argument(
        'org_id',
        help='Organization ID for data download'
    )

    parser.add_argument(
        '--data-model-dir',
        type=Path,
        help='Path to extracted data model (avoids re-extraction)'
    )

    parser.add_argument(
        '--row-limit',
        type=int,
        default=1000,
        help='Max rows to download per table (default: 1000)'
    )

    parser.add_argument(
        '--output',
        type=Path,
        help='Output directory (default: ./<table_name>_Migration_<timestamp>)'
    )

    parser.add_argument(
        '--target-only-headers',
        action='store_true',
        help='Exclude existing data from target table (headers only)'
    )

    args = parser.parse_args()

    # Create output directory
    if args.output:
        output_dir = args.output
    else:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_name = args.table_name.replace(' ', '_').replace('/', '_')
        output_dir = Path(f"{safe_name}_Migration_{timestamp}")

    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate validator
    try:
        generator = ExistingTableGsheetGenerator(
            table_name=args.table_name,
            org_id=args.org_id,
            data_model_dir=args.data_model_dir,
            row_limit=args.row_limit
        )

        generator.generate(output_dir, args.target_only_headers)

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
