# Workflow Extraction Consolidation Guide

## Overview

The consolidation script (`scripts/postprocessing/consolidate_actions.py`) provides post-processing functionality to aggregate multiple workflow extraction directories into master CSV files for analysis and reporting.

## Purpose

After running workflow extractions for multiple organizations, you often need to:
- Compare actions and steps across different organizations
- Generate organization-wide reports
- Analyze patterns and trends across multiple workflows
- Create master datasets for business intelligence tools

This script consolidates individual extraction JSONs into two normalized master CSV files:
1. **actions_master.csv** - One row per action with comprehensive action metadata
2. **action_steps_master.csv** - One row per action step with detailed step information

## Features

- ✅ **Auto-Discovery**: Automatically finds all extraction directories containing `action_index.json`
- ✅ **Batch Processing**: Processes multiple extraction directories in a single run
- ✅ **Normalized Output**: Flattens nested JSON structures into queryable CSV format
- ✅ **Validation Tracking**: Captures trigger and step validation errors/warnings
- ✅ **Source Tracking**: Records which extraction directory each record came from
- ✅ **Error Resilience**: Continues processing even if individual extractions fail

## Usage

### Basic Usage

Process all extraction directories in a parent folder:

```bash
python scripts/postprocessing/consolidate_actions.py workflow_extractions/
```

This will:
1. Scan `workflow_extractions/` for subdirectories containing `action_index.json`
2. Process all found extraction directories
3. Generate master CSVs in `./consolidated_output/`

### Custom Output Directory

Specify a custom output location:

```bash
python scripts/postprocessing/consolidate_actions.py workflow_extractions/ -o my_reports/
```

### Process Specific Directories

Process only specific extraction directories:

```bash
python scripts/postprocessing/consolidate_actions.py . -d \
  workflow_extractions/Org1_Actions_20241002/ \
  workflow_extractions/Org2_Actions_20241002/
```

### Command-Line Options

```
positional arguments:
  extraction_path       Path to extraction directory or parent directory
                       containing multiple extractions

optional arguments:
  -h, --help           Show help message and exit
  -o, --output-dir DIR Output directory for master CSVs
                       (default: ./consolidated_output)
  -d, --dirs DIR [DIR ...]
                       Specific extraction directories to process
                       (overrides auto-discovery)
```

## Output Files

### 1. actions_master.csv

One row per action containing:

| Column | Description |
|--------|-------------|
| `source_extraction` | Name of extraction directory this action came from |
| `organization_id` | DOSS organization UUID |
| `organization_name` | Organization display name |
| `workflow_id` | Parent workflow UUID |
| `workflow_name` | Workflow display name |
| `action_id` | Action UUID |
| `action_name` | Action display name |
| `action_slug` | URL-safe action identifier |
| `action_description` | Action description text |
| `action_status` | ACTIVE, INACTIVE, etc. |
| `action_order` | Execution order within workflow |
| `alert_slack` | Boolean: Send Slack alerts on error |
| `show_notification` | Boolean: Show UI notifications |
| `trigger_type` | Primary trigger (e.g., "auto:UPDATE_CELL", "manual", "frequency") |
| `trigger_status` | Trigger validation status (ACTIVE, INVALID, etc.) |
| `trigger_validation_errors` | Count of trigger validation errors |
| `auto_triggers` | Count of auto triggers (0 or 1) |
| `manual_triggers` | Count of manual trigger buttons |
| `frequency_triggers` | Count of scheduled triggers |
| `api_triggers` | Count of API triggers (0 or 1) |
| `total_steps` | Number of steps in action |
| `datastore_variables` | Number of datastore variables defined |

### 2. action_steps_master.csv

One row per action step containing:

| Column | Description |
|--------|-------------|
| `source_extraction` | Name of extraction directory |
| `organization_id` | DOSS organization UUID |
| `organization_name` | Organization display name |
| `workflow_id` | Parent workflow UUID |
| `workflow_name` | Workflow display name |
| `action_id` | Parent action UUID |
| `action_name` | Action display name |
| `action_slug` | Action URL-safe identifier |
| `step_id` | Step UUID |
| `step_name` | Step display name |
| `step_slug` | Step URL-safe identifier |
| `step_order` | Execution order within action |
| `step_type` | Step type (TABLE_QUERY, UPDATE_TABLE_ROW, BRANCH, etc.) |
| `step_status` | ACTIVE, INACTIVE, etc. |
| `table_id` | Referenced table UUID (if applicable) |
| `table_slug` | Referenced table slug (if available) |
| `has_action_step_group` | Boolean: Step contains nested step group |
| `has_integration` | Boolean: Step uses external integration |
| `integration_type` | Integration type (e.g., "QUICKBOOKS", "STRIPE") |
| `validation_errors` | Count of validation errors |
| `validation_warnings` | Count of validation warnings |
| `validation_messages` | Semicolon-separated validation messages |

### 3. consolidation_summary.txt

Summary report containing:
- Timestamp of consolidation
- Number of directories processed
- Total actions and steps processed
- List of processed extraction directories
- Any errors encountered

## Example Workflow

### Step 1: Extract workflows from multiple organizations

```bash
# Extract from Organization 1
python extract_workflows.py org-id-1

# Extract from Organization 2
python extract_workflows.py org-id-2

# Extract from Organization 3
python extract_workflows.py org-id-3
```

This creates timestamped directories:
```
workflow_extractions/
├── Org1_Actions_20241002_120000/
├── Org2_Actions_20241002_130000/
└── Org3_Actions_20241002_140000/
```

### Step 2: Consolidate all extractions

```bash
python scripts/postprocessing/consolidate_actions.py workflow_extractions/ -o reports/
```

### Step 3: Analyze with your preferred tools

Load the CSV files into:
- Excel/Google Sheets for manual analysis
- Pandas for data science workflows
- Tableau/PowerBI for visualization
- SQL databases for querying

## Example Analysis Use Cases

### Finding Actions with Validation Errors

```python
import pandas as pd

actions = pd.read_csv('consolidated_output/actions_master.csv')

# Find actions with trigger validation errors
invalid_triggers = actions[actions['trigger_validation_errors'] > 0]
print(f"Actions with invalid triggers: {len(invalid_triggers)}")
```

### Step Type Distribution

```python
steps = pd.read_csv('consolidated_output/action_steps_master.csv')

# Count step types across all organizations
step_counts = steps['step_type'].value_counts()
print(step_counts)
```

### Organization Comparison

```python
# Compare action counts by organization
org_stats = actions.groupby('organization_name').agg({
    'action_id': 'count',
    'total_steps': 'sum'
}).rename(columns={'action_id': 'action_count'})
print(org_stats)
```

## Input Requirements

The script expects extraction directories with this structure:

```
extraction_directory/
├── action_index.json          # Required: Index of all actions
├── action_jsons/              # Required: Directory of action JSONs
│   ├── action-uuid-1.json
│   ├── action-uuid-2.json
│   └── ...
├── extraction_report.md       # Optional
└── extraction_statistics.json # Optional
```

Each action JSON must follow the DOSS GraphQL schema with fields:
- `id`, `name`, `slug`, `status`, `order`
- `workflow` (with nested `organization`)
- `autoTrigger`, `manualTriggers`, `frequencyTriggers`, `apiTrigger`
- `steps` (array of step objects)
- `datastoreVariables`

## Performance Considerations

- **Processing Speed**: Typically processes 50-100 actions per second
- **Memory Usage**: Minimal - processes one extraction directory at a time
- **File Size**: Master CSVs grow approximately:
  - Actions: ~350 bytes per action
  - Steps: ~600 bytes per step

Example: 1,000 actions with 3,000 steps ≈ 2.1 MB total CSV size

## Troubleshooting

### No extraction directories found

**Problem**: Script reports "No extraction directories found"

**Solution**: Ensure directories contain `action_index.json` files:
```bash
ls -la workflow_extractions/*/action_index.json
```

### Missing action JSON files

**Problem**: Warning "Action JSON not found: {path}"

**Solution**: Verify the `action_jsons/` subdirectory exists and contains JSON files matching the `action_index.json` filenames.

### Empty output CSVs

**Problem**: CSV files are created but contain only headers

**Solution**: Check the consolidation log for extraction errors. Verify that action JSONs contain the expected schema.

## Integration with Existing Tools

### Use with extract_workflows.py

The main extraction script creates compatible directory structures:

```bash
python extract_workflows.py org-id
# Creates: OrgName_Workflows_TIMESTAMP/
# Compatible with consolidate_actions.py
```

### Use with extract_all_action_jsons.py

The dedicated action extraction script also creates compatible structures:

```bash
python scripts/extraction/extract_all_action_jsons.py org-id
# Creates: action_jsons_TIMESTAMP/ with action_index.json
# Compatible with consolidate_actions.py
```

## Future Enhancements

Potential improvements for future versions:
- [ ] Add filtering options (e.g., only ACTIVE actions, specific workflows)
- [ ] Include nested step group flattening for BRANCH/MAP steps
- [ ] Add field-level reference extraction
- [ ] Support for incremental consolidation (append to existing CSVs)
- [ ] Excel output format with multiple sheets
- [ ] Summary statistics dashboard generation

## Related Documentation

- [Main README](../README.md) - Project overview and setup
- [Extraction Guide](../QUICKSTART.md) - How to run workflow extractions
- [API Documentation](./README.md) - GraphQL API details
- [CLAUDE.md](../CLAUDE.md) - Development guidelines
