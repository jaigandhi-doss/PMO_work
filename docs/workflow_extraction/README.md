# DOSS Workflow Extraction Suite

A comprehensive Python toolkit for extracting, analyzing, and documenting workflows from DOSS organizations via GraphQL API. This suite provides complete extraction of workflows, actions, triggers, and nested action step groups with full configuration details.

## 🚀 Features

- **Complete Workflow Discovery**: Recursively discovers all workflows, actions, and nested structures
- **Deep Extraction**: Captures action step groups within branches and maps (conditional/iterative logic)
- **Parallel Processing**: Efficient extraction using concurrent API requests
- **Multiple Output Formats**: CSV, JSON, Markdown reports, and visualization data
- **Data Model Integration**: Enriches workflow data with table/field names from data model CSV
- **Post-Processing & Consolidation**: Aggregate multiple extractions into master CSV files for cross-org analysis
- **Robust Error Handling**: Continues extraction even when individual workflows fail
- **Organized Output**: Creates well-structured directories with organization name and timestamp

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [Project Structure](#project-structure)
- [Output Format](#output-format)
- [API Documentation](#api-documentation)
- [Development](#development)
- [Troubleshooting](#troubleshooting)

## 🔧 Installation

### Prerequisites

- Python 3.8 or higher
- Access to DOSS GraphQL API
- Valid authentication token

### Setup

1. **Clone the repository:**
```bash
git clone <repository-url>
cd Extraction
```

2. **Create virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## ⚡ Quick Start

1. **Set up authentication:**
```bash
echo "your-auth-token-here" > DOSS_AUTH_TOKEN.txt
```

2. **Extract all workflows via the packaged CLI:**
```bash
doss-extract YOUR_ORG_ID
```

_Need deep action JSONs? Use the enhanced crawler:_
```bash
python scripts/extraction/extract_actions_with_groups.py YOUR_ORG_ID
```

3. **Check results:**
```bash
ls -la workflow_extractions/
cat workflow_extractions/*/summary.txt
```

## ⚙️ Configuration

### Authentication Methods

The suite supports multiple authentication methods (in order of precedence):

1. **Command line parameter:**
```bash
python script.py ORG_ID --auth-token "your-token"
```

2. **DOSS_AUTH_TOKEN.txt file:**
```bash
echo "your-token-here" > DOSS_AUTH_TOKEN.txt
```

3. **Environment variable:**
```bash
export DOSS_AUTH_TOKEN="your-token-here"
```

4. **.env file:**
```env
DOSS_AUTH_TOKEN=your-token-here
```

### API Endpoint

Default endpoint: `https://api-admin.doss.com/graphql`

To use a different endpoint:
```bash
python script.py ORG_ID --api-url "https://custom-api.doss.com/graphql"
```

## 📚 Usage Examples

### Extract Complete Workflows with Nested Structures

```bash
# Full extraction with all nested action step groups
python scripts/extraction/extract_actions_with_groups.py b70991b4-e31d-4a19-b3bc-f62e58eb3653
```

This creates:
- `workflow_extractions/OrganizationName_Actions_YYYYMMDD_HHMMSS/`
  - `summary.txt` - Quick overview
  - `extraction_report.md` - Detailed markdown report
  - `extraction_statistics.json` - Complete statistics
  - `action_index.json` - Index of all actions
  - `action_jsons/` - Individual JSON files for each action

### Basic Workflow Extraction

```bash
# Extract workflows with standard details (preferred)
doss-extract YOUR_ORG_ID

# With data model enrichment
doss-extract YOUR_ORG_ID --data-model-csv ../data_model.csv

# Script wrapper remains available
python scripts/extraction/extract_workflows.py YOUR_ORG_ID
```

### Explore Action Step Groups

```bash
# Explore nested structures in workflows
python scripts/exploration/explore_action_step_groups.py YOUR_ORG_ID

# Test specific branch step
python scripts/exploration/explore_action_step_groups.py YOUR_ORG_ID STEP_ID
```

### Test Connection

```bash
# Dry run to test authentication
python scripts/extraction/extract_workflows.py YOUR_ORG_ID --dry-run
```

### Consolidate Multiple Extractions

After extracting workflows from multiple organizations, consolidate them into master CSV files for analysis:

```bash
# Process all extractions in a directory
python scripts/postprocessing/consolidate_actions.py workflow_extractions/

# Specify custom output directory
python scripts/postprocessing/consolidate_actions.py workflow_extractions/ -o reports/

# Process specific extraction directories
python scripts/postprocessing/consolidate_actions.py . -d \
    workflow_extractions/Org1_Actions_20241002/ \
    workflow_extractions/Org2_Actions_20241002/
```

This generates:
- `actions_master.csv` - One row per action with metadata and trigger info
- `action_steps_master.csv` - One row per step with table references and validation
- `consolidation_summary.txt` - Processing summary and statistics

See [Consolidation Guide](docs/consolidation_guide.md) for detailed documentation.

### Diagnose Trigger Distribution

```bash
# Analyze trigger distribution and identify actions without triggers
python scripts/extraction/diagnose_triggers.py YOUR_ORG_ID
```

This diagnostic tool helps identify:
- Total number of actions vs trigger instances
- Actions that have no triggers configured
- Distribution of trigger types (auto, manual, frequency, API)
- Actions with multiple triggers

## 📁 Project Structure

```
Extraction/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── CLAUDE.md                         # Claude AI context file
├── .env.example                      # Environment variables template
│
├── src/                              # Core library modules
│   ├── doss_workflows/              # Primary package
│   │   ├── __init__.py
│   │   ├── api.py                   # GraphQL client + auth helpers
│   │   ├── discovery.py             # Workflow discovery engine
│   │   ├── graph.py                 # Table dependency graph builder
│   │   ├── models.py                # Dataclasses/enums for workflows
│   │   ├── outputs.py               # Multi-format output generation
│   │   └── parser.py                # Config parsing and lineage helpers
│   ├── workflow_api.py              # Legacy shim pointing to doss_workflows.api
│   ├── workflow_discovery.py        # Legacy shim pointing to doss_workflows.discovery
│   ├── workflow_output.py           # Legacy shim pointing to doss_workflows.outputs
│   ├── workflow_parser.py           # Legacy shim pointing to doss_workflows.parser
│   ├── workflow_graph.py            # Legacy shim pointing to doss_workflows.graph
│   └── workflow_model.py            # Legacy shim pointing to doss_workflows.models
│
├── scripts/                          # Executable scripts
│   ├── extraction/                  # Main extraction scripts
│   │   ├── extract_workflows.py            # Wrapper delegating to doss_workflows.cli.extract
│   │   ├── extract_actions_with_groups.py  # Enhanced extraction with nested groups
│   │   ├── extract_all_action_jsons.py     # Bulk action JSON extraction
│   │   └── diagnose_triggers.py            # Diagnostic tool for trigger analysis
│   │
│   ├── postprocessing/              # Post-processing scripts
│   │   └── consolidate_actions.py          # Consolidate extractions into master CSVs
│   │
│   ├── exploration/                 # API exploration scripts
│   │   ├── explore_action_steps.py         # Explore action step details
│   │   ├── explore_action_step_groups.py   # Explore nested structures
│   │   └── explore_detailed_queries.py     # Test GraphQL queries
│   │
│   └── utilities/                   # Helper utilities
│       ├── analyze_raw_config.py           # Analyze raw configurations
│       ├── check_downloaded_json.py        # Validate JSON files
│       └── test_api.py                     # API connection tester
│
├── docs/                             # Documentation
│   ├── action_step_extraction_findings.md  # Research findings
│   ├── api_exploration_findings.md         # API capabilities
│   └── data_model_analysis_overview.md     # Data model documentation
│
├── examples/                         # Usage examples
│   └── sample_extraction.py         # Example extraction script
│
├── config/                           # Configuration files
│   └── config.example.json          # Configuration template
│
├── tests/                            # Unit tests
│   └── test_extraction.py           # Extraction tests
│
├── Sample_GraphQL_Responses/         # Example API responses
│   ├── getActionStep_query.txt
│   ├── getActionStep_Response.txt
│   └── ...
│
└── workflow_extractions/             # Output directory (auto-created)
    └── OrgName_Actions_TIMESTAMP/
        ├── summary.txt
        ├── extraction_report.md
        ├── extraction_statistics.json
        ├── action_index.json
        └── action_jsons/
            └── *.json
```

## 📊 Output Format

### Extraction Statistics

The extraction captures:
- **Workflows**: Complete workflow definitions
- **Actions**: All actions within workflows
- **Triggers**: Auto, manual, frequency, and API triggers
- **Action Steps**: Individual steps with full configuration
- **Action Step Groups**: Nested conditional/iterative groups
- **Nested Steps**: Steps within branches and maps

### JSON Structure

Each action JSON includes:
```json
{
  "id": "action-id",
  "name": "Action Name",
  "workflow": { /* parent workflow info */ },
  "autoTrigger": { /* trigger configuration */ },
  "steps": [
    {
      "id": "step-id",
      "type": "BRANCH",
      "selectionsData": { /* complete configuration */ },
      "actionStepGroups": [
        {
          "id": "group-id",
          "name": "Condition Name",
          "actionSteps": [ /* nested steps */ ]
        }
      ]
    }
  ]
}
```

### CSV Columns

- Workflow Name, ID, Status
- Action Name, ID, Order
- Step Name, ID, Type, Order
- Table Referenced, Table ID
- Fields Referenced
- Trigger Type, Configuration
- Validation Messages

## 🔌 API Documentation

### Core API Client

```python
from doss_workflows import DossAPIConfig, WorkflowAPI

config = DossAPIConfig(
    auth_token="your-token",
    api_url="https://api-admin.doss.com/graphql",
    organization_id="org-id",
)
api = WorkflowAPI(config)
```

### Key Methods

- `list_workflows(org_id)` - List all workflows
- `get_workflow_detail(workflow_id)` - Get workflow with actions
- `get_action_detail(action_id)` - Get action with steps
- `get_action_step_groups(step_id)` - Get nested groups for branch/map
- `download_action_json(action_id)` - Get complete action JSON

## 🛠️ Development

### Running Tests

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_extraction.py::test_action_extraction

# Run with coverage
pytest --cov=src tests/
```

### Code Quality

```bash
# Format code
black src/ scripts/

# Lint code
flake8 src/ scripts/

# Type checking
mypy src/
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## 🐛 Troubleshooting

### Common Issues

#### Authentication Errors
- Verify your auth token is valid
- Check token hasn't expired
- Ensure token has necessary permissions

#### Connection Issues
- Verify API URL is correct (`api-admin.doss.com` not `api.doss.com`)
- Check network connectivity
- Look for proxy/firewall issues

#### Missing Data
- Some workflows may require additional permissions
- Check extraction logs for specific errors
- Verify organization ID is correct

#### Trigger Count Discrepancies
- Some actions may not have triggers (used as sub-actions)
- Run `diagnose_triggers.py` to identify actions without triggers
- Actions without triggers are valid and may be called by other actions

#### Rate Limiting
- Reduce `--max-workers` parameter
- Add delays between requests
- Consider extracting in smaller batches

### Debug Mode

Enable verbose logging:
```bash
python script.py ORG_ID --verbose
```

Check logs:
```bash
tail -f workflow_extraction.log
tail -f enhanced_action_extraction.log
```

## 📝 License

[Your License Here]

## 👥 Support

For issues or questions:
1. Check the extraction log files
2. Review error messages in output summary
3. Ensure you're using the latest version
4. File an issue on GitHub

## 🔄 Version History

- **v2.1.0** - Fixed import paths and added trigger diagnostic tool
- **v2.0.0** - Added complete action step group extraction
- **v1.5.0** - Enhanced output structure with org names
- **v1.0.0** - Initial release with basic extraction

---

Built with ❤️ for DOSS workflow automation