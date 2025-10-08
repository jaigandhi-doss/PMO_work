# Auto-Upload Functionality: Complete Status & Usage Guide

**Last Updated:** October 8, 2025

## Executive Summary

ROBOPMO has **TWO separate upload systems**, each designed for different use cases:

1. **Simple Upload via robopmo CLI** - Direct, straightforward CSV uploads
2. **Advanced Auto-Upload System** - Full workflow with parent-child handling, dependency resolution, retry logic, and parent Row ID population

Both systems are **fully implemented and working**.

---

## System 1: Simple Upload (robopmo CLI)

### Location
- **Command:** `robopmo upload-to-org`
- **Implementation:** `src/robopmo/commands/migration.py` (lines 235-280)

### When to Use
- Uploading clean, standalone tables
- Reference tables (no parent-child relationships)
- When you don't need retry logic or dependency management
- Quick uploads for testing

### Features
✅ Direct CSV upload to DOSS tables
✅ Automatic table discovery and ID matching
✅ Upload order from validation file (if available)
✅ Skips empty files automatically
✅ Case-insensitive table name matching

❌ No retry logic on failure
❌ No parent-child Row ID population
❌ No automatic dependency resolution
❌ No confirmation prompts (uploads immediately)

### Usage

```bash
# Set your target org ID
export TARGET_ORG_ID="your-org-id-here"
export DOSS_AUTH_TOKEN="your-admin-token"

# Upload from default location (migration/prepped_for_upload)
cd YourOrg_Complete_Data_Model_20251008/
robopmo upload-to-org $TARGET_ORG_ID

# Upload from custom directory
robopmo upload-to-org $TARGET_ORG_ID \
  --org-dir YourOrg_Complete_Data_Model_20251008 \
  --directory path/to/your/csvs
```

### How It Works
1. Reads `upload_order_with_instructions.txt` from org directory (if exists)
2. Discovers all tables in target org via GraphQL
3. Matches CSV filenames to table names
4. Uploads files in order (or alphabetically if no order file)
5. Skips empty CSVs
6. Reports success/failure per table

### Limitations
- No parent-child relationship handling (you must populate Parent Row ID manually)
- No automatic retry on network errors
- Stops on first failure
- No dry-run mode

---

## System 2: Advanced Auto-Upload System

### Location
- **Master Script:** `automated_upload/scripts/master_upload_all.py`
- **Documentation:** `automated_upload/README.md`
- **Modules:** `automated_upload/src/` (dependency_resolver, upload_orchestrator)

### When to Use
- Complex migrations with parent-child tables
- When you need automatic Parent Row ID population
- Large migrations requiring retry logic
- Production deployments where reliability is critical

### Features
✅ **6-phase automated workflow** (prep → upload parents → download → populate IDs → upload children)
✅ **Parent Row ID population** via `_PARENT_MATCH_*` columns
✅ **Dependency resolution** with topological sorting
✅ **Circular dependency detection** (only blocks on required fields)
✅ **Retry logic** (3 attempts with exponential backoff: 1s, 2s, 4s)
✅ **Resume capability** (restart from any phase)
✅ **Confirmation prompts** (interactive mode) or fully automatic
✅ **Dry-run mode** (preview without uploading)
✅ **Detailed reports** (JSON session reports, CSV validation reports)
✅ **Backup safety** (creates backups before modifying files)

### The 6 Phases

#### Phase 1: Prep Migration Files
**Script:** `prep_migration_for_upload_v2.py`

- Organizes CSVs into `child_tables/` and `non_child_tables/` subdirectories
- Adds "Parent Row ID" column to child tables (empty initially)
- Removes type hint rows and marker columns
- Skips empty tables
- Creates `prepped_to_migrate/` output directory

#### Phase 2: Upload Non-Child Tables
**Script:** `upload_non_child_tables.py`

- Uploads parent tables and independent tables
- Builds dependency graph from LOOKUP relationships
- Uses topological sort for correct upload order
- Detects circular dependencies (only blocks on required field cycles)
- 3 retry attempts per table with exponential backoff
- Generates upload session report (JSON)

#### Phase 3: Download Parent Tables
**Script:** `download_parent_tables.py`

- Identifies all parent tables (tables that have children)
- Downloads complete data INCLUDING DOSS-generated Row IDs
- Saves to `downloaded_parents/` folder
- Required for Phase 4 to match child rows to parent Row IDs
- Generates download report with row counts

#### Phase 4: Populate Child Parent IDs
**Script:** `populate_child_parent_ids.py`

**Key Innovation:** Uses `_PARENT_MATCH_*` column convention

**How it works:**
1. User adds `_PARENT_MATCH_<ColumnName>` column to child CSV
2. Script matches values against downloaded parent table data
3. Populates "Parent Row ID" column with actual DOSS Row IDs

**Example:**
```csv
# Child table: PO Line Items.csv
Parent Row ID,Item,Quantity,_PARENT_MATCH_PO Number
,Widget A,100,PO-001
,Widget B,50,PO-001
```

Script finds "PO-001" in parent table's "PO Number" column, gets its Row ID, fills "Parent Row ID".

- Creates backups before modifying files
- Reports matched/unmatched counts
- Shows sample unmatched values for debugging
- Generates detailed population report (CSV)

#### Phase 5: Upload Child Tables
**Script:** `upload_child_tables.py`

- Verifies Parent Row ID column is populated (blocks if empty)
- Uploads child tables in dependency order
- Includes both parent-child AND lookup dependencies
- Same retry logic as Phase 2 (3 attempts, exponential backoff)
- Generates upload session report (JSON)

#### Phase 6: Master Orchestration
**Script:** `master_upload_all.py`

- Runs all 5 phases sequentially
- Interactive mode: confirms before each phase
- Automatic mode: no confirmations (`--auto`)
- Dry-run mode: preview without uploading (`--dry-run`)
- Resume capability: start from any phase (`--start-at N`)
- Tracks phase completion and failures
- Generates final summary report

### Usage Examples

#### Interactive Mode (Recommended for First Time)
```bash
python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/YourOrg_Complete_Data_Model_20251008
```
- Confirms before each phase
- Allows you to review outputs between phases
- Press Enter to continue or Ctrl+C to stop

#### Fully Automatic Mode
```bash
python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/YourOrg_Complete_Data_Model_20251008 --auto
```
- No confirmations
- Runs all phases sequentially
- Good for production/CI pipelines

#### Dry-Run Mode
```bash
python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/YourOrg_Complete_Data_Model_20251008 --dry-run
```
- Shows what would be uploaded
- Displays upload order
- No actual uploads performed

#### Resume from Specific Phase
```bash
# Resume from Phase 3 (skip prep and first upload)
python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/YourOrg_Complete_Data_Model_20251008 --start-at 3
```

#### Individual Phase Scripts
You can also run phases individually:

```bash
# Phase 1: Prep files
python3 automated_upload/scripts/prep_migration_for_upload_v2.py Extracted_Orgs/YourOrg_Complete_Data_Model_20251008

# Phase 2: Upload non-child tables
python3 automated_upload/scripts/upload_non_child_tables.py Extracted_Orgs/YourOrg_Complete_Data_Model_20251008

# Phase 3: Download parent tables
python3 automated_upload/scripts/download_parent_tables.py Extracted_Orgs/YourOrg_Complete_Data_Model_20251008

# Phase 4: Populate child Parent Row IDs
python3 automated_upload/scripts/populate_child_parent_ids.py Extracted_Orgs/YourOrg_Complete_Data_Model_20251008

# Phase 5: Upload child tables
python3 automated_upload/scripts/upload_child_tables.py Extracted_Orgs/YourOrg_Complete_Data_Model_20251008
```

### Directory Structure Expected

```
YourOrg_Complete_Data_Model_20251008/
├── Tables_and_Fields_Reference.csv    # Required: schema reference
├── migration/                          # Your populated CSVs go here
│   ├── Table1.csv
│   ├── Table2.csv
│   └── ...
└── (auto-generated during upload)
    ├── prepped_to_migrate/
    │   ├── non_child_tables/
    │   └── child_tables/
    ├── downloaded_parents/
    ├── upload_20251008_120000_report.json
    └── parent_id_population_report_20251008_120000.csv
```

### Authentication
```bash
# For data uploads (admin API)
export DOSS_AUTH_TOKEN="your_admin_token_from_admin.doss.com"
```

Get admin token:
1. Open https://admin.doss.com in browser
2. Open DevTools (F12) → Network tab
3. Look for GraphQL requests to `api-admin.doss.com`
4. Copy Bearer token from Authorization header

---

## Comparison Table

| Feature | robopmo CLI | Auto-Upload System |
|---------|-------------|-------------------|
| **Ease of Use** | ⭐⭐⭐⭐⭐ Simple | ⭐⭐⭐ More complex |
| **Parent-Child Tables** | ❌ Manual only | ✅ Automatic |
| **Dependency Resolution** | ⚠️ Basic (uses order file) | ✅ Full topological sort |
| **Retry on Failure** | ❌ No | ✅ 3 attempts, exponential backoff |
| **Confirmation Prompts** | ❌ Uploads immediately | ✅ Interactive mode available |
| **Dry-Run Mode** | ❌ No | ✅ Yes |
| **Resume Capability** | ❌ No | ✅ Start from any phase |
| **Parent Row ID Population** | ❌ Manual | ✅ Automatic via match columns |
| **Progress Tracking** | ⚠️ Basic console output | ✅ Detailed reports (JSON/CSV) |
| **Circular Dependency Detection** | ❌ No | ✅ Yes (smart: only blocks required) |
| **Backup Safety** | ❌ No | ✅ Creates backups |
| **Upload Reports** | ❌ No | ✅ Session reports with timestamps |

---

## Testing Status

### Auto-Upload System
✅ **Tested on DupeBot instance (October 2025)**
- 14 parent tables identified
- 18 child tables supported
- Dependency resolution working correctly
- Cycle detection accurate
- Parent-child Row ID matching successful
- All 6 phases integrated and working

### robopmo CLI Upload
✅ **Tested on multiple organizations**
- Successfully uploads standalone tables
- Table name matching works correctly
- Upload order respected when file exists
- Skips empty files as expected

---

## Common Workflows

### Workflow 1: Simple Reference Tables (e.g., boot_ref_tables)
**Use robopmo CLI** - these are standalone tables with no dependencies

```bash
export TARGET_ORG_ID="abc-123"
export DOSS_AUTH_TOKEN="your-token"

robopmo upload-to-org $TARGET_ORG_ID \
  --org-dir Oxide_Demo_20251008 \
  --directory Oxide_Demo_20251008/boot_ref_tables
```

### Workflow 2: Complete Organization Migration
**Use Auto-Upload System** - full data model with parent-child relationships

```bash
# 1. Extract source org schema
python3 scripts/retrieve_complete_data_model.py $SOURCE_ORG_ID

# 2. Generate migration templates
python3 scripts/generate_migration_templates.py Extracted_Orgs/Source_Org_20251008

# 3. Populate templates with your data
# (manually or via dummy data generator)

# 4. Validate migration
python3 scripts/validate_migration.py Extracted_Orgs/Source_Org_20251008

# 5. Add _PARENT_MATCH_* columns to child tables
# (if you have child tables)

# 6. Run auto-upload
python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/Source_Org_20251008 --auto
```

### Workflow 3: Uploading to Different Org Than Source
```bash
# 1. Extract TARGET org schema
python3 scripts/retrieve_complete_data_model.py $TARGET_ORG_ID

# 2. Copy your populated CSVs to target org's migration folder
mkdir -p Target_Org_20251008/migration
cp Source_Data/*.csv Target_Org_20251008/migration/

# 3. Validate against target schema
python3 scripts/validate_migration.py Target_Org_20251008

# 4. Run auto-upload to target org
python3 automated_upload/scripts/master_upload_all.py Target_Org_20251008 --auto
```

---

## Troubleshooting

### Error: "Circular dependencies detected"
**Cause:** Tables have required lookup fields forming a cycle
**Solution:** Only happens for required fields. Either:
1. Make some lookup fields optional in schema
2. Upload in multiple passes (upload without lookups first, then update)
3. Review if circular required lookups are truly necessary

### Error: "Parent Row ID column missing/empty"
**Cause:** Child table uploaded without populated Parent Row IDs
**Solution:**
1. Ensure Phase 3 completed (parents downloaded)
2. Add `_PARENT_MATCH_*` columns to child CSVs
3. Run Phase 4 to populate Parent Row IDs
4. Then retry Phase 5

### Error: "No _PARENT_MATCH_* column found"
**Cause:** Phase 4 can't match child rows to parents
**Solution:** Add match column to child CSV:
```csv
# Format: _PARENT_MATCH_<ParentColumnName>
Parent Row ID,Item,_PARENT_MATCH_External ID
,Widget,PO-001
```

### Upload Fails Midway
**Solution:** Use resume capability:
```bash
# If Phase 3 failed, resume from Phase 3
python3 automated_upload/scripts/master_upload_all.py YourOrg_20251008 --start-at 3
```

### Want to See What Would Upload
**Solution:** Use dry-run mode:
```bash
python3 automated_upload/scripts/upload_non_child_tables.py YourOrg_20251008 --dry-run
```

---

## Known Limitations

### Auto-Upload System
1. **Parent-Child Matching**: Requires manual addition of `_PARENT_MATCH_*` columns
2. **Match Column Values**: Must exactly match parent column values (case-sensitive)
3. **Single Parent Only**: A child table can only have one parent (DOSS limitation)
4. **Network Timeouts**: 10-minute timeout per phase (configurable in code)

### robopmo CLI Upload
1. **No Retry Logic**: Single attempt per table
2. **No Parent-Child Support**: Must populate Parent Row ID manually before upload
3. **Stops on First Error**: Doesn't continue after failure
4. **No Backups**: Doesn't create backups before operations

---

## Future Enhancements (Not Yet Implemented)

- [ ] Auto-detect parent-child relationships and suggest match columns
- [ ] Parallel table uploads (currently sequential)
- [ ] Progress bars for large file uploads
- [ ] Email notifications on completion
- [ ] Integration with CI/CD pipelines
- [ ] Incremental uploads (only changed rows)
- [ ] Rollback capability on upload failure
- [ ] Web UI for upload monitoring

---

## Related Documentation

- **Main Project Docs:** `CLAUDE.md`
- **Auto-Upload Details:** `automated_upload/README.md`
- **Data Model Extraction:** `scripts/retrieve_complete_data_model.py --help`
- **Migration Validation:** `scripts/validate_migration.py --help`
- **robopmo CLI Help:** `robopmo --help`

---

## Contact & Support

For issues or questions:
1. Check this documentation first
2. Review error messages and troubleshooting section
3. Check `automated_upload/README.md` for detailed phase information
4. Report issues at: https://github.com/anthropics/claude-code/issues
