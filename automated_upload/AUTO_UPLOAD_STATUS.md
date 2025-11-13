# Auto-Upload Functionality: Complete Status & Usage Guide

**Last Updated:** October 9, 2025

## Executive Summary

ROBOPMO has **THREE upload systems**, each designed for different use cases:

1. **🆕 Auto-Upload via robopmo CLI (RECOMMENDED)** - Single-command automated workflow with parent-child support
2. **Simple Upload via robopmo CLI** - Direct, straightforward CSV uploads for standalone tables
3. **Advanced Auto-Upload Scripts** - Low-level scripts for custom workflows (now integrated into System 1)

All systems are **fully implemented and working**. **System 1 (`robopmo auto-upload`) is now the recommended approach** for most migrations.

---

## System 1: 🆕 Auto-Upload (robopmo CLI) - RECOMMENDED

### Location
- **Command:** `robopmo auto-upload`
- **Implementation:** `src/robopmo/commands/migration.py` + `src/robopmo/auto_upload_orchestrator.py`
- **Backend:** Integrates `automated_upload/scripts/` for parent-child handling

### When to Use
- ✅ **Most migrations** - This is now the recommended default approach
- ✅ Complex migrations with parent-child tables
- ✅ When you need automatic Parent Row ID population
- ✅ Large migrations requiring retry logic and dependency resolution
- ✅ Production deployments where reliability is critical

### Features
✅ **Single command** - Entire workflow in one CLI command
✅ **Automatic org directory inference** - Just pass the migration subdirectory
✅ **Timestamped output folders** - Organized artifacts in `upload_YYYYMMDD_HHMMSS/`
✅ **7-phase automated workflow** - Copy → Validate → Prep → Upload parents → Download → Populate IDs → Upload children
✅ **Parent Row ID population** - Automatic via `_PARENT_MATCH_*` columns
✅ **Dependency resolution** - Topological sorting with circular dependency detection
✅ **Retry logic** - 3 attempts with exponential backoff (1s, 2s, 4s)
✅ **Skip failed tables** - Continues with remaining tables on partial failure
✅ **Progress streaming** - Real-time phase-by-phase status output
✅ **Comprehensive reports** - `UPLOAD_SUMMARY.txt` with detailed results
✅ **Backup safety** - Original files preserved before any modifications

### Usage

```bash
# Basic usage - pass migration subdirectory path
robopmo auto-upload Oxide_Demo_20251008_090614/migration

# Upload to different org than source
robopmo auto-upload Oxide_Demo_20251008_090614/migration --org-id target-org-id
```

### How It Works

**Phase 0: Copy Original Files**
- Backs up all CSVs to `00_original_files/`

**Phase 1: Validate Migration**
- Runs full validation against schema
- Generates validation warnings and upload order
- Outputs saved to `01_validation_report/`

**Phase 2: Prep Files**
- Removes type hint rows and marker columns
- Organizes into `child_tables/` and `non_child_tables/`
- Adds "Parent Row ID" column to child tables
- Outputs saved to `02_prepped_files/`

**Phase 3: Upload Non-Child Tables**
- Uploads parents and independent tables
- Uses dependency resolution for correct order
- Retry logic with 3 attempts per table
- Reports saved to `03_upload_reports/`

**Phase 4: Download Parent Tables**
- Downloads parent tables with DOSS Row IDs
- Required for Phase 5 to match children to parents
- Data saved to `04_downloaded_parents/`

**Phase 5: Populate Child Parent IDs**
- Matches `_PARENT_MATCH_*` values to parent rows
- Populates "Parent Row ID" column in child CSVs
- Updated files saved to `05_final_child_files/`

**Phase 6: Upload Child Tables**
- Uploads child tables with populated Parent Row IDs
- Includes both parent-child AND lookup dependencies
- Same retry logic as Phase 3

**Phase 7: Generate Summary**
- Creates comprehensive `UPLOAD_SUMMARY.txt` report
- Lists all successful/failed/skipped tables
- Includes timing and phase results

### Output Structure

```
upload_20251009_120000/
├── 00_original_files/          # Backup of input CSVs
├── 01_validation_report/       # validation_warnings.csv, upload_order.txt
├── 02_prepped_files/           # Cleaned CSVs organized by type
│   ├── child_tables/
│   └── non_child_tables/
├── 03_upload_reports/          # JSON session reports
├── 04_downloaded_parents/      # Parent data with Row IDs
├── 05_final_child_files/       # Children with populated Parent Row IDs
└── UPLOAD_SUMMARY.txt          # Complete session report
```

### Prerequisites

1. **Extracted org directory** - Must have `Tables_and_Fields_Reference.csv`
2. **Migration CSVs** - In a subdirectory (e.g., `migration/`)
3. **Auth token** - Set `export DOSS_AUTH_TOKEN="your_admin_token"`
4. **Parent match columns** - For child tables, add `_PARENT_MATCH_<ColumnName>` columns

### Advantages Over Other Systems

**vs System 2 (Simple Upload):**
- ✅ Parent-child support (System 2 requires manual Parent Row ID)
- ✅ Automatic validation before upload
- ✅ Retry logic (System 2 fails on first error)
- ✅ Comprehensive reporting with timestamped artifacts

**vs System 3 (Advanced Scripts):**
- ✅ Single command vs 6 separate script invocations
- ✅ Organized output in timestamped folders
- ✅ Integrated into robopmo CLI (no need to find script paths)
- ✅ Automatic org directory inference

---

## System 2: Simple Upload (robopmo CLI)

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

## System 3: Advanced Auto-Upload Scripts (Low-Level)

### Location
- **Master Script:** `automated_upload/scripts/master_upload_all.py`
- **Documentation:** `automated_upload/README.md`
- **Modules:** `automated_upload/src/` (dependency_resolver, upload_orchestrator)

### When to Use
- ⚠️ **Not recommended for most users** - Use System 1 (`robopmo auto-upload`) instead
- Custom workflows requiring manual phase control
- Debugging individual phases of the upload process
- Advanced users who need fine-grained control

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

| Feature | System 1: Auto-Upload CLI | System 2: Simple Upload | System 3: Advanced Scripts |
|---------|--------------------------|------------------------|---------------------------|
| **Command** | `robopmo auto-upload` | `robopmo upload-to-org` | `python3 automated_upload/scripts/...` |
| **Ease of Use** | ⭐⭐⭐⭐⭐ Single command | ⭐⭐⭐⭐ Simple | ⭐⭐ Complex (6 scripts) |
| **Parent-Child Tables** | ✅ Automatic | ❌ Manual only | ✅ Automatic |
| **Dependency Resolution** | ✅ Full topological sort | ⚠️ Basic (order file) | ✅ Full topological sort |
| **Retry on Failure** | ✅ 3 attempts | ❌ Fails immediately | ✅ 3 attempts |
| **Skip Failed Tables** | ✅ Continues | ❌ Stops | ✅ Continues |
| **Validation Included** | ✅ Automatic | ❌ Manual step | ❌ Manual step |
| **Org Dir Inference** | ✅ Automatic | ❌ Manual | ❌ Manual |
| **Timestamped Output** | ✅ Organized folders | ❌ No | ⚠️ Scattered files |
| **Parent Row ID Population** | ✅ Automatic | ❌ Manual | ✅ Automatic |
| **Progress Tracking** | ✅ Phase-by-phase | ⚠️ Basic | ✅ Detailed per phase |
| **Circular Dependency Detection** | ✅ Yes | ❌ No | ✅ Yes |
| **Backup Safety** | ✅ Automatic | ❌ No | ✅ Manual backups |
| **Summary Report** | ✅ Comprehensive | ❌ No | ⚠️ Per-phase only |
| **Resume Capability** | ❌ Not needed | ❌ No | ✅ Start from any phase |
| **Interactive Mode** | ❌ Fully automatic | ❌ No prompts | ✅ Optional prompts |
| **Dry-Run Mode** | ❌ Not implemented | ❌ No | ✅ Yes |

### Recommendation

- **Use System 1** (`robopmo auto-upload`) for 95% of migrations
- **Use System 2** (`robopmo upload-to-org`) only for trivial standalone table uploads
- **Use System 3** (scripts) only for debugging or custom workflows

---

## Testing Status

### System 1: Auto-Upload CLI
✅ **Tested (October 2025)**
- CLI command registration verified
- Org directory inference working correctly
- Integrates all phases from System 3 scripts
- Output folder structure validated

### System 2: Simple Upload CLI
✅ **Tested on multiple organizations**
- Successfully uploads standalone tables
- Table name matching works correctly
- Upload order respected when file exists
- Skips empty files as expected

### System 3: Advanced Scripts
✅ **Tested on DupeBot instance (October 2025)**
- 14 parent tables identified
- 18 child tables supported
- Dependency resolution working correctly
- Cycle detection accurate
- Parent-child Row ID matching successful
- All 6 phases integrated and working

---

## Common Workflows

### Workflow 1: Complete Organization Migration (RECOMMENDED)
**Use System 1: Auto-Upload CLI** - Single command for full workflow

```bash
# Set authentication
export DOSS_AUTH_TOKEN="your-admin-token"

# 1. Extract source org schema
python3 scripts/retrieve_complete_data_model.py $SOURCE_ORG_ID

# 2. Generate migration templates
python3 scripts/generate_migration_templates.py Extracted_Orgs/Source_Org_20251008

# 3. Populate templates with your data
# (manually or via dummy data generator)

# 4. Add _PARENT_MATCH_* columns to child tables (if applicable)

# 5. Run complete auto-upload workflow
robopmo auto-upload Extracted_Orgs/Source_Org_20251008/migration

# Done! Check upload_YYYYMMDD_HHMMSS/ folder for results
```

### Workflow 2: Simple Reference Tables
**Use System 2: Simple Upload** - Quick upload for standalone tables

```bash
export TARGET_ORG_ID="abc-123"
export DOSS_AUTH_TOKEN="your-token"

robopmo upload-to-org $TARGET_ORG_ID \
  --org-dir Oxide_Demo_20251008 \
  --directory Oxide_Demo_20251008/boot_ref_tables
```

### Workflow 3: Upload to Different Organization
**Use System 1 with --org-id flag**

```bash
# 1. Extract TARGET org schema
python3 scripts/retrieve_complete_data_model.py $TARGET_ORG_ID

# 2. Copy your populated CSVs to target org's migration folder
mkdir -p Target_Org_20251008/migration
cp Source_Data/*.csv Target_Org_20251008/migration/

# 3. Add _PARENT_MATCH_* columns if needed

# 4. Run auto-upload with target org ID
robopmo auto-upload Target_Org_20251008/migration --org-id $TARGET_ORG_ID
```

### Workflow 4: Custom/Debug Workflow
**Use System 3: Advanced Scripts** - Manual phase control

```bash
# Only use if you need to debug or customize individual phases
python3 automated_upload/scripts/prep_migration_for_upload_v2.py Extracted_Orgs/Source_Org_20251008
python3 automated_upload/scripts/upload_non_child_tables.py Extracted_Orgs/Source_Org_20251008
# ... etc (see System 3 documentation)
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
