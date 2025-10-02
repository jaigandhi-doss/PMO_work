# Automated DOSS Data Upload System

Fully automated system for uploading migration data to DOSS, with complete support for parent-child table relationships and lookup dependencies.

## ✅ Status: Complete & Tested

All 6 phases implemented and tested on DupeBot instance.

## Quick Start

```bash
# Full automatic upload (no confirmations)
python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304 --auto

# Interactive mode (confirms each phase)
python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304

# Dry-run (shows what would happen)
python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304 --dry-run
```

## Directory Structure

```
automated_upload/
├── scripts/                              # Executable scripts for each phase
│   ├── master_upload_all.py             # Phase 6: Master orchestration
│   ├── prep_migration_for_upload_v2.py  # Phase 1: Organize & prep files
│   ├── upload_non_child_tables.py       # Phase 2: Upload parents/independent
│   ├── download_parent_tables.py        # Phase 3: Download with Row IDs
│   ├── populate_child_parent_ids.py     # Phase 4: Match child to parent IDs
│   └── upload_child_tables.py           # Phase 5: Upload children
├── src/                                  # Reusable modules
│   ├── dependency_resolver.py           # Topological sort & cycle detection
│   └── upload_orchestrator.py           # Retry logic & session tracking
└── test_data/                           # Sample test data
```

## The 6 Phases

### Phase 1: Prep Migration Files
**Script:** `prep_migration_for_upload_v2.py`

- Organizes CSVs into `child_tables/` and `non_child_tables/` folders
- Adds "Parent Row ID" column to child tables (initially empty)
- Removes type hint rows and marker columns
- Skips empty tables

```bash
python3 automated_upload/scripts/prep_migration_for_upload_v2.py <data_model_dir>
```

### Phase 2: Upload Non-Child Tables
**Script:** `upload_non_child_tables.py`

- Uploads parent and independent tables in dependency order
- Builds dependency graph from lookup relationships
- Detects circular dependencies (only blocks on required field cycles)
- Retry logic: 3 attempts with exponential backoff
- Generates upload session report

```bash
python3 automated_upload/scripts/upload_non_child_tables.py <data_model_dir>
python3 automated_upload/scripts/upload_non_child_tables.py <data_model_dir> --dry-run
```

### Phase 3: Download Parent Tables
**Script:** `download_parent_tables.py`

- Identifies all parent tables (tables with child tables)
- Downloads complete data with DOSS-generated Row IDs
- Saves to `downloaded_parents/` folder
- Generates download report

```bash
python3 automated_upload/scripts/download_parent_tables.py <data_model_dir>
```

### Phase 4: Populate Child Parent IDs
**Script:** `populate_child_parent_ids.py`

Uses **Approach A: Match Column Convention**

**Convention:** Add `_PARENT_MATCH_<ParentColumnName>` to child CSV

**Example:**
```csv
Parent Row ID,Ordered Quantity,Parent PO,_PARENT_MATCH_External ID
,100,PO-001,PO-001
,50,PO-001,PO-001
```

Script finds "PO-001" in parent's "External ID" column, gets Row ID, populates "Parent Row ID".

```bash
python3 automated_upload/scripts/populate_child_parent_ids.py <data_model_dir>
```

### Phase 5: Upload Child Tables
**Script:** `upload_child_tables.py`

- Verifies Parent Row ID column is populated
- Uploads child tables in dependency order
- Includes both parent-child and lookup dependencies
- Same retry logic as Phase 2

```bash
python3 automated_upload/scripts/upload_child_tables.py <data_model_dir>
python3 automated_upload/scripts/upload_child_tables.py <data_model_dir> --dry-run
```

### Phase 6: Master Orchestration
**Script:** `master_upload_all.py`

Runs all phases in sequence with options:

- `--auto`: Skip confirmation prompts
- `--start-at N`: Resume from phase N
- `--dry-run`: Show what would happen without uploading

```bash
# Interactive (confirms each phase)
python3 automated_upload/scripts/master_upload_all.py <data_model_dir>

# Automatic (no prompts)
python3 automated_upload/scripts/master_upload_all.py <data_model_dir> --auto

# Resume from phase 3
python3 automated_upload/scripts/master_upload_all.py <data_model_dir> --start-at 3
```

## Key Features

### Dependency Resolution
- **Field-level cycle detection**: Only blocks on required field cycles
- **Transitive dependencies**: Automatically finds all needed tables
- **Topological sorting**: Correct upload order guaranteed

### Error Handling
- **Retry logic**: 3 attempts with exponential backoff (1s, 2s, 4s)
- **Graceful failures**: Continue with remaining tables on partial failure
- **Resume capability**: `--start-at` flag to resume from any phase
- **Detailed reports**: JSON and CSV reports for all operations

### Parent-Child Relationships
- **Match column approach**: User-friendly `_PARENT_MATCH_*` convention
- **Automatic matching**: Finds parent Row IDs by column values
- **Verification**: Blocks upload if Parent Row IDs missing
- **Backup safety**: Creates backups before modifying files

## Testing

Tested on DupeBot test instance with:
- ✅ 14 parent tables identified
- ✅ 18 child tables supported
- ✅ Dependency resolution working
- ✅ Cycle detection correct
- ✅ Parent-child matching successful
- ✅ All phases integrated

## Error Messages & Solutions

**"Circular dependencies detected"**
- Only happens for required field cycles
- Tables with optional circular lookups are allowed
- Solution: Review validation or upload in multiple passes

**"Parent Row ID column missing/empty"**
- Run Phase 4 first: `populate_child_parent_ids.py`
- Ensure `_PARENT_MATCH_*` columns added to child CSVs

**"No _PARENT_MATCH_* column found"**
- Add match column to child CSV
- Format: `_PARENT_MATCH_<ParentColumnName>`
- Example: `_PARENT_MATCH_External ID`

## See Also

- Main project documentation: `../CLAUDE.md`
- Data model extraction: `../scripts/retrieve_complete_data_model.py`
- Migration validation: `../scripts/validate_migration.py`
