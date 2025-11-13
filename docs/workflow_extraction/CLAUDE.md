# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Workflow Extraction Suite for DOSS organizations. It's packaged as `doss-workflow-extraction` and extracts, parses, and analyzes workflows via GraphQL API, generating multiple output formats (CSV, JSON, Markdown, and visualization data).

## Architecture

### Core Components

The codebase follows a modular package architecture with clear separation of concerns:

1. **API Layer** (`src/doss_workflows/api/`): GraphQL client handling authentication and query execution
2. **Discovery Engine** (`src/doss_workflows/discovery/`): Orchestrates parallel workflow extraction and builds component relationships
3. **Parser** (`src/doss_workflows/parser/`): Extracts table/field references from complex JSON configurations
4. **Output Generator** (`src/doss_workflows/output/`): Creates multiple output formats with data enrichment
5. **Data Models** (`src/doss_workflows/models/`): Type definitions and enums for workflow components
6. **CLI Interface** (`src/doss_workflows/cli/`): Command-line interface for extraction tools

### Key Design Patterns

- **Parallel Processing**: Uses ThreadPoolExecutor for concurrent API requests
- **Error Resilience**: Continues extraction even when individual workflows fail
- **Data Enrichment**: Integrates with external data model CSVs to map IDs to names
- **Package-based Architecture**: Installable Python package with entry points

## Installation & Setup

```bash
# 1. Setup environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 2. Install the package in editable mode (REQUIRED)
pip install -e .

# This installs the doss_workflows package and CLI commands
# Changes to source code will be immediately available without reinstalling

# 3. Optional: Install development dependencies
pip install -e ".[dev]"

# 4. Optional: Install visualization dependencies
pip install -e ".[viz]"
```

## Running Extractions

After installation, you can use the extraction tool in two ways:

### Method 1: CLI Command (Recommended)
```bash
# Basic extraction
doss-extract <ORG_ID>

# Example
doss-extract 4c5b3815-2aed-437f-b7f5-8f5c2b14860f

# With data model enrichment
doss-extract <ORG_ID> --data-model-csv path/to/data_model.csv

# Test connection (dry run)
doss-extract <ORG_ID> --dry-run

# Verbose logging
doss-extract <ORG_ID> --verbose
```

### Method 2: Direct Script Execution
```bash
# Run via script path
python scripts/extraction/extract_workflows.py <ORG_ID>

# With options
python scripts/extraction/extract_workflows.py <ORG_ID> --verbose
```

### Development Tools
```bash
black src/                 # Format code
flake8 src/               # Lint code
mypy src/                 # Type checking
pytest tests/             # Run tests (when tests exist)
```

## What Gets Extracted

The extraction tool retrieves complete workflow hierarchies including:

- **Workflows** - Top-level workflow metadata and configuration
- **Actions** - All actions within each workflow
- **Steps** - Individual steps within actions (Notifications, Transitions, Calculations, etc.)
- **Configurations** - JSON configurations with parsed table/field references
- **Relationships** - Links between workflows, actions, and steps

Each component is extracted with full detail and cross-referenced in the output files.

## Environment Configuration

The module requires a DOSS API authentication token. Set via:
- Environment variable: `DOSS_AUTH_TOKEN`
- `.env` file in project root
- `--auth-token` command line parameter

## Output Structure

Extraction creates timestamped directories:
```
OrgName_Workflows_YYYYMMDD_HHMMSS/
├── workflows.csv          # Detailed component breakdown
├── workflows.json         # Complete hierarchical data
├── workflows_report.md    # Human-readable report
├── workflows_viz.json     # Graph visualization data
└── summary.txt           # Extraction summary
```

## GraphQL API Integration

The module interacts with DOSS GraphQL API endpoints:
- `workflows(organizationId:)` - List workflows
- `workflow(workflowId:)` - Get workflow with actions
- `action(actionId:)` - Get action details
- `downloadWorkflowJson(workflowId:)` - Full workflow export
- `downloadActionJson(actionId:)` - Full action export

## Error Handling Strategy

- All API failures are logged to `workflow_extraction.log`
- Individual workflow failures don't stop the extraction
- Errors are reported in output files for debugging
- Validation messages are captured and included in reports

## Troubleshooting

### ModuleNotFoundError: No module named 'doss_workflows'

**Cause**: The package hasn't been installed in editable mode.

**Solution**: Run `pip install -e .` from the project root directory with your virtual environment activated.

### Import errors after code changes

**Cause**: Sometimes Python caching can cause issues after restructuring.

**Solution**:
```bash
# Reinstall the package
pip install -e . --force-reinstall --no-deps

# Or clear Python cache
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

### Authentication errors

**Cause**: Missing or invalid DOSS_AUTH_TOKEN.

**Solution**: Ensure your `.env` file contains a valid token or set the environment variable:
```bash
export DOSS_AUTH_TOKEN="your_token_here"
```