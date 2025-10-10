# DOSS Workflow Extraction Suite – Codebase Overview

## Purpose & Scope
- Orchestrates end-to-end discovery of DOSS workflows via GraphQL, enriches entities, and produces analytics-friendly exports.
- Supports exploratory tooling for diagnosing action step group structures and API behaviors, plus post-processing utilities for multi-org consolidation.
- Designed for repeatable data pulls with resilient error handling and timestamped, organization-scoped outputs.

## Architectural Layers
1. **API Client (`src/doss_workflows/api.py`)**
   - Wraps GraphQL operations, manages authentication headers, and exposes helpers to fetch workflows, actions, triggers, step groups, and full JSON exports.
   - Provides `get_auth_token()` fallback chain: env var → `DOSS_AUTH_TOKEN.txt` → `.env` → `config.json`.
2. **Data Models (`src/doss_workflows/models.py`)**
   - Dataclass definitions for workflows, actions, steps, triggers, relationships, and extraction bundles with enums for statuses and step/trigger types.
   - Centralizes the canonical shape used across discovery, parsing, and report generation.
3. **Discovery Engine (`src/doss_workflows/discovery.py`)**
   - Coordinates organization-wide pulls using `ThreadPoolExecutor` for parallel workflow processing.
   - Normalizes API payloads into dataclasses, enriches steps with parser-derived references, and builds cross-entity relationship graphs plus summary statistics.
4. **Parser (`src/doss_workflows/parser.py`)**
   - Regex-driven analyzers that mine raw configuration blobs for table/field references, inter-step dependencies, datastore usage, and simplified forms of DOSS macros.
   - Reused by discovery to annotate steps with referenced tables, fields, and dependencies.
5. **Output Generators (`src/doss_workflows/outputs.py`)**
   - Emits CSV, JSON, Markdown, visualization JSON, and text summaries, optionally enriching table/field IDs with an external data-model CSV.
   - Produces consistent timestamped directory structures under a caller-specified base path.
6. **Graph Builder (`src/doss_workflows/graph.py`)**
   - Converts workflow/action payloads into table-level dependency graphs for analysis and visualization.

## Primary Execution Flow
1. Entry scripts in `scripts/extraction/` (or `doss-extract` via `doss_workflows.cli.extract`) parse CLI options and bootstrap logging.
2. `doss_workflows.api.WorkflowAPI` authenticates and lists workflows for the target organization.
3. `WorkflowDiscovery` fetches each workflow/action in parallel, downloads full JSON when possible, and calls `WorkflowParser` to extract metadata.
4. Discovery outputs are wrapped in `WorkflowExtraction`, passed to `WorkflowOutputGenerator` for multi-format reporting, then written under `output/` (default) or `workflow_extractions/` for enhanced runs.
5. Enhanced extractor (`extract_actions_with_groups.py`) recursively walks action step groups to capture nested branch/map structures and emits detailed reports plus per-action JSON dumps.

## CLI Tooling
### Extraction (`scripts/extraction/`)
- `extract_workflows.py`: Main pipeline with optional data-model enrichment, configurable worker count, verbose logging, and dry-run connectivity check.
- `extract_actions_with_groups.py`: Deep action crawler that records nested branch/map groups, generates stats, and stores JSON per action, summary, report, and index files.
- `extract_all_action_jsons.py`: Targets bulk download of action JSON payloads without full analytics.
- `diagnose_triggers.py`: Profiles trigger coverage across actions to flag missing or duplicate trigger definitions.

### Exploration (`scripts/exploration/`)
- GraphQL probing utilities for ad-hoc inspection of steps, nested groups, and query structures (`explore_action_step_groups.py`, `explore_action_steps.py`, `explore_detailed_queries.py`, `explore_query_details.py`).
- Emit auxiliary logs/reports under `action_step_groups_exploration/` for later analysis.

### Post-Processing (`scripts/postprocessing/`)
- `consolidate_actions.py`: Aggregates multiple extraction directories into master CSVs (`actions_master.csv`, `action_steps_master.csv`) with roll-up statistics and optional custom output path.

### Utilities (`scripts/utilities/`)
- Sanity checks and diagnostics such as `analyze_raw_config.py`, `check_downloaded_json.py`, and `test_api.py` for spot validation of downloaded payloads and API reachability.

## Output Anatomy
- **Standard Extraction (`extract_workflows.py`)**: `output/<Org>_Workflows_<timestamp>/`
  - `workflows.csv`, `workflows.json`, `workflows_report.md`, `workflows_viz.json`, `summary.txt`.
- **Enhanced Action Extraction**: `workflow_extractions/<Org>_Actions_<timestamp>/`
  - `summary.txt`, `extraction_report.md`, `extraction_statistics.json`, `action_index.json`, `action_jsons/<action_id>.json`.
- Consolidation steps create master CSVs plus summaries under the specified destination folder.

## Configuration & Secrets
- Authentication: prefer environment variable `DOSS_AUTH_TOKEN`; fallbacks include `DOSS_AUTH_TOKEN.txt`, `.env`, or `config.json` (ensure excluded from version control).
- CLI flags: `--auth-token`, `--api-url`, `--data-model-csv`, `--output-dir`, `--max-workers`, `--dry-run`, `--verbose`.
- Sample configs: `config/config.example.json`, `.env.example`.

## Dependency Highlights (`requirements.txt`)
- Core: `requests`, `python-dotenv`.
- Data/analytics: `pandas`, `jsonschema`.
- Visualization: `networkx`, `matplotlib` (optional).
- Developer tooling: `pytest`, `pytest-cov`, `black`, `flake8`, `mypy`, `pre-commit`.
- Utilities: `tqdm`, `colorama`, `tabulate`.

## Logging, Errors & Resilience
- `workflow_extraction.log`, `enhanced_action_extraction.log`, and script-specific logs capture runtime diagnostics.
- API layer logs GraphQL errors and HTTP failures before raising exceptions.
- Discovery accumulates errors/warnings on the `WorkflowExtraction` object so reporting surfaces partial failures without halting the run.

## Testing & Quality
- Tests currently live under `tests/` (scaffolded, minimal coverage). Recommended commands: `pytest`, `black src/ scripts/`, `flake8 src/ scripts/`, `mypy src/`.
- Pre-commit hooks supported via listed dev dependencies.

## Directory Reference
- `src/`: Core library modules (primary package lives under `doss_workflows/`; top-level `workflow_*.py` files now serve as backward-compatible shims).
- `scripts/`: Executable entry points grouped by purpose (extraction, exploration, postprocessing, utilities).
- `docs/`: Research notes, guides, and this overview for onboarding.
- `examples/`: `sample_extraction.py` demonstrates programmatic usage.
- `workflow_extractions/`, `output/`, `consolidated_output/`: Generated artifacts from various runs.
- `config/`, `.env*`: Configuration templates.

## Extension Considerations
- **Adding new GraphQL queries**: Extend `WorkflowAPI` with dedicated methods to keep authentication/session handling consistent.
- **Custom enrichment**: Modify `WorkflowParser` or `WorkflowDiscovery` to compute additional metadata, ensuring new fields are represented in `workflow_model` dataclasses.
- **Alternative outputs**: Implement additional exporters in `workflow_output.py`, reusing the enriched dataclasses.
- **Rate limiting**: Adjust `max_workers` in discovery/extractor scripts or introduce throttling if API quotas tighten.

---
Use this document as a high-level map when planning enhancements, debugging extraction issues, or integrating new tooling around the DOSS Workflow Extraction Suite.
