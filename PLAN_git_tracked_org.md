# Implementation Plan: Git-Tracked Organization Extraction

## Status: IMPLEMENTED

All core functionality has been implemented. Ready for testing.

## Overview

Transform `retrieve-org` and add `pull-org` commands to create and maintain git-tracked organization repositories. This enables tracking changes to DOSS orgs over time.

## Directory Structure

```
{OrgName}/
├── .git/                                   # Auto-initialized
├── .gitignore
├── .robopmo/
│   └── config.json                         # {org_id, org_name, created, last_sync}
│
├── doss-admin/                             # ══ SYNCED FROM DOSS (carefully tracked) ══
│   ├── org.json                            # getOrganization response
│   │
│   ├── tables/
│   │   ├── {table-uuid}.json               # Individual table schemas
│   │   ├── _index.json                     # Maps IDs → {name, type, parent_id}
│   │   └── _browse/                        # Symlinks for navigation (gitignored)
│   │       └── {Table Name}.json → ../{uuid}.json
│   │
│   ├── actions/
│   │   ├── {action-uuid}.json              # Full action JSON (downloadActionJson)
│   │   ├── _index.json                     # Maps IDs → {name, workflow_id, workflow_name}
│   │   └── _browse/
│   │       └── {workflow-slug}/
│   │           └── {action-slug}.json → ../../{uuid}.json
│   │
│   ├── forms/
│   │   ├── {form-uuid}.json                # v1 and v2 forms
│   │   ├── _index.json                     # Maps IDs → {name, slug, version}
│   │   └── _browse/
│   │       ├── v1/{form-slug}.json
│   │       └── v2/{form-slug}.json
│   │
│   └── workflows/
│       ├── {workflow-uuid}.json            # Workflow structure/metadata
│       └── _index.json                     # Maps IDs → {name, action_count}
│
├── local/                                  # ══ YOUR WORK (gitignored) ══
│   ├── scripts/
│   ├── notes/
│   └── migrations/
│
├── visualizations/                         # ══ TRACKED FOR GITHUB ══
│   ├── table_relationships.html            # (regenerated each sync, we don't
│   ├── table_relationships.dot             #  care about diff history)
│   └── table_relationships.png
│
├── Tables_and_Fields_Reference.csv         # ══ TRACKED FOR GITHUB ══
└── enum_fields.csv                         # (regenerated each sync)
```

### Git Tracking Strategy

| Directory/File | Tracked? | Notes |
|----------------|----------|-------|
| `doss-admin/` (except `_browse/`) | Yes | Core data - clean diff history |
| `doss-admin/**/_browse/` | No | Symlinks, regenerated each sync |
| `local/` | No | Your scratch work, testing |
| `visualizations/` | Yes | Pushed to GitHub, don't care about diffs |
| `*.csv` at root | Yes | Pushed to GitHub, don't care about diffs |
| `.robopmo/` | Yes | Config tracked |

## Commands

### `robopmo retrieve-org <org_id> [--output-dir <path>]`

**Behavior:**
1. Fetch org metadata to get name
2. Create `{OrgName}/` directory (no timestamp)
3. Initialize git repo
4. Fetch and write all data to `doss/` subdirectories
5. Generate visualizations to `generated/`
6. Create initial commit: "Initial extraction from DOSS"

**If directory exists:** Error with message to use `pull-org` instead

### `robopmo pull-org [<path>]`

**Behavior:**
1. Read `.robopmo/config.json` to get org_id
2. Check for uncommitted changes in `doss/`:
   - If found: auto-commit with "Local changes before sync"
3. Fetch fresh data from DOSS
4. Update all files in `doss/`
5. Regenerate `generated/` files
6. Commit: "Sync from DOSS: {timestamp}"
7. Print summary of changes

**Path argument:** Optional - defaults to current directory

## Implementation Tasks

### Phase 1: Core Infrastructure

1. **Create new module: `src/robopmo/git_org/`**
   - `__init__.py`
   - `config.py` - OrgConfig dataclass, read/write .robopmo/config.json
   - `repo.py` - Git operations (init, commit, status)
   - `index.py` - Index file generation and symlink creation
   - `sync.py` - Orchestrates full sync operation

2. **Refactor existing downloaders**
   - Extract common patterns from `download_actions.py` and `download_forms.py`
   - Create `base_downloader.py` with shared HTTP client, retry logic
   - Adapt to write to subdirectory structure

### Phase 2: Table Sync

3. **Create `tables.py` module**
   - Fetch all tables (top-level, child, workspace-associated)
   - Write individual `{id}.json` files with sorted keys
   - Generate `_index.json` with table metadata
   - Create `_browse/` symlinks by table name

4. **Migrate reference file generation**
   - Adapt `CSVGenerator` to write to `doss/reference/`
   - Adapt `EnumExtractor` output

### Phase 3: Actions/Forms/Workflows

5. **Integrate action downloader**
   - Adapt `download_actions.py` to `actions.py` module
   - Write to `doss/actions/` structure

6. **Integrate form downloader**
   - Adapt `download_forms.py` to `forms.py` module
   - Write to `doss/forms/` structure

7. **Create workflow metadata sync**
   - Simpler than full action JSON - just workflow structure
   - Write to `doss/workflows/`

### Phase 4: CLI Commands

8. **Update `retrieve.py` command**
   - Use new git_org modules
   - Add git initialization
   - Create initial commit

9. **Create `pull.py` command**
   - Detect existing repo
   - Auto-commit if needed
   - Run sync
   - Commit changes

### Phase 5: Polish

10. **Generate gitignore**
    - `_browse/` directories
    - `generated/` directory
    - Common patterns (`.DS_Store`, `__pycache__`)

11. **Visualization regeneration**
    - Adapt to write to `generated/visualizations/`

12. **Documentation**
    - Update CLAUDE.md
    - Add usage examples

## File Changes Summary

### New Files
- `src/robopmo/git_org/__init__.py`
- `src/robopmo/git_org/config.py`
- `src/robopmo/git_org/repo.py`
- `src/robopmo/git_org/index.py`
- `src/robopmo/git_org/sync.py`
- `src/robopmo/git_org/tables.py`
- `src/robopmo/git_org/actions.py`
- `src/robopmo/git_org/forms.py`
- `src/robopmo/git_org/workflows.py`
- `src/robopmo/commands/pull.py`

### Modified Files
- `src/robopmo/commands/retrieve.py` - Use new git_org modules
- `src/robopmo/commands/__init__.py` - Register pull command
- `CLAUDE.md` - Document new commands

### Files to Archive/Remove
- `Action-and-Form-Extraction/` - Concepts integrated, can archive

## Key Design Decisions

1. **ID-based filenames**: Ensures stable git tracking even when items are renamed in DOSS

2. **Sorted JSON keys**: `json.dump(data, f, indent=2, sort_keys=True)` for minimal diffs

3. **_index.json pattern**: Human-readable mapping tracked by git, stable across syncs

4. **_browse/ symlinks**: Gitignored, regenerated each sync, provides human navigation

5. **doss/ vs local/ separation**: Clear boundary between synced data and user work

6. **Auto-commit before pull**: Preserves any local changes to doss/ files before overwriting

## Design Decisions (Confirmed)

1. **Partial syncs**: YES - Support `--tables-only`, `--actions-only`, `--forms-only`, `--workflows-only` flags

2. **Deleted items**: Delete local file - git history preserves the content anyway

3. **Concurrency**: Default 3 workers (same as action/form downloaders)

## Testing

### Prerequisites
```bash
export DOSS_AUTH_TOKEN="your_token_here"
```

### Test Commands

**Create a new git-tracked org repository:**
```bash
robopmo retrieve-org-git <org_id>

# With verbose output
robopmo retrieve-org-git <org_id> -v

# Tables only (faster for testing)
robopmo retrieve-org-git <org_id> --tables-only
```

**Pull updates to existing repository:**
```bash
cd <OrgName>/
robopmo pull-org

# Or specify path
robopmo pull-org /path/to/OrgName/
```

**Expected output structure:**
```
<OrgName>/
├── .git/
├── .gitignore
├── .robopmo/config.json
├── doss-admin/
│   ├── org.json                    # getOrganization response
│   ├── tables/{id}.json, _index.json, _browse/
│   ├── actions/{id}.json, _index.json, _browse/
│   ├── forms/{id}.json, _index.json, _browse/
│   └── workflows/{id}.json, _index.json
├── local/                          # (gitignored)
├── visualizations/                 # (tracked for GitHub)
├── Tables_and_Fields_Reference.csv
└── enum_fields.csv
```

### Verify Git Tracking
```bash
cd <OrgName>/
git log --oneline             # Should show initial commit
git status                    # Should be clean after initial extraction
ls -la doss-admin/tables/     # Should have {uuid}.json files + _index.json
cat doss-admin/org.json       # Should have org metadata
cat .gitignore                # Should show local/ is ignored
```
