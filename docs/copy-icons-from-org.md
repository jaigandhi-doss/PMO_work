# Copy Icons Between Organizations

## Overview

The icon-copy workflow mirrors table icons from one DOSS organization to another. It runs the existing data-model discovery pipeline, augments table metadata with icon IDs, fetches the global icon catalog from `https://api.doss.com/graphql`, matches tables by name or slug, and applies icon updates in the target organization.

## Components

- `DossAPI.fetch_all_icons()` retrieves the global icon dataset (icons and every table using each icon) with your configured `DOSS_AUTH_TOKEN`.
- `robopmo.icons.copy_icons_between_orgs()` orchestrates schema discovery, table matching, icon comparison, and optional mutations.
- `robopmo/commands/icons.py` exposes the CLI command `copy-icons-from-org` with dry-run support and summary reporting.
- `Table.icon_id` tracks the current icon on tables so changes can be reported precisely.

## CLI Usage

```bash
# Review planned changes without updating icons
python -m robopmo copy-icons-from-org <source-org-id> <target-org-id> --dry-run

# Copy icons from source to target
python -m robopmo copy-icons-from-org <source-org-id> <target-org-id>
```

Workflow steps:
1. Fetch global icon usage from `https://api.doss.com/graphql`.
2. Build full data models for both organizations.
3. Match tables by case-insensitive name with slug fallbacks; flag ambiguities.
4. Compare icons, list unchanged/missing/ambiguous matches, and update the target unless `--dry-run` is set.

## Programmatic API

```python
from robopmo.icons import copy_icons_between_orgs
from doss_api import DossAPI

api = DossAPI()
summary = copy_icons_between_orgs(api, source_org_id, target_org_id, dry_run=True)

for update in summary.updates:
    print(update.table_name, update.previous_icon_id, "->", update.source_icon_id)
```

`IconCopySummary` exposes:
- `updates`: tables that will change (with before/after icon IDs)
- `unchanged`: tables already matching
- `missing_matches`: source tables with no unique target counterpart
- `ambiguous_matches`: duplicate matches that need manual resolution
- `missing_icons`: source tables lacking an icon in the global dataset

## Authentication

Set `DOSS_AUTH_TOKEN` with a token captured from **app.doss.com**; it is reused for both admin (`https://api-admin.doss.com/graphql`) and public (`https://api.doss.com/graphql`) requests:

```bash
export DOSS_AUTH_TOKEN="your_token_here"
```

Tokens expire frequently, so refresh before running the command.

## Error Handling

- Icon fetch and schema discovery stop on request failures.
- Ambiguous or missing table matches are reported without halting the run.
- Icon updates are attempted individually; network failures are logged and the process continues.

This covers how to run the copy-icons workflow from the CLI or integrate it into custom tooling.
