# Dummy Data Generator – Project Overview

## Mission
Automate creation of themed, schema-compliant dummy data for DOSS organizations. The tool ingests an extracted org directory, respects lookup dependencies, and iteratively prompts an LLM to populate migration templates so that existing validation tooling (`scripts/validate_migration.py`) passes without manual edits.

## Key Components
- `graph.py`: Parses the `*_tables_and_fields.csv` reference file and builds a lookup dependency DAG (`DependencyGraph`).
- `schema_loader.py`: Reads migration templates to extract column names, type hints, and required flags (`TableSchema`).
- `data_store.py`: Tracks generated rows, handles placeholder creation for lookup backflow, and merges agent outputs.
- `sequencer.py`: Chooses the next table ready for generation based on dependency resolution while prioritising high fan-out tables.
- `validators.py`: Performs lightweight type coercion/required-field checks before delegating to the full migration validator.
- `agent_interface.py`: Defines the agent context/result abstractions, a console adapter for manual testing, and an Anthropic ClaudeCode adapter (awaiting API key).
- `cli.py`: Orchestrates the full workflow, wiring graph, schemas, data store, sequencer, and agent together. Supports `--agent console|claude`, `--rows`, `--theme`, optional custom prompts, and writes populated CSVs to `<extracted_dir>/dummy_data/`.
- `system_prompt.txt`: Canonical system prompt consumed by the CLI (auto-loaded when present). Customize to adjust model guidance.
- `fixtures/sample_org`: Minimal test fixture covering Orders→Customers dependency for smoke testing. Generated data validated via `scripts/validate_migration.py`.
- `tests/test_sequencer.py`: Unit test ensuring dependency backflow behaves as expected.

## Current Status
- End-to-end pipeline works with `--agent console` (manual JSON input). Generated sample data passes `validate_migration.py`.
- Claude adapter created but untested (awaiting API key). Requires `anthropic` package installation in runtime environment.
- System prompt extracted to standalone file for easier iteration.
- No persistence of agent conversation history beyond per-table context; retries on agent errors currently abort execution (future enhancement opportunity).

## Remaining Work (Post-API Key)
1. Install/verify Anthropic SDK (`pip install anthropic`) in the runtime used tomorrow.
2. Export `ANTHROPIC_API_KEY` (or `CLAUDE_API_KEY`) before running with `--agent claude`.
3. Run `python3 scripts/generate_dummy_data.py <extracted_dir> --theme "..." --rows N --agent claude` on a real org directory.
4. Validate output via `python3 scripts/validate_migration.py <extracted_dir>` and address any reported mismatches.
5. Iterate on prompt tweaks (edit `system_prompt.txt`) if the model struggles with required fields/lookup reuse. Re-run CLI after updates.
6. (Optional) Add retry loop and automated feedback to agent by feeding validator errors back into the prompt.

## Quick Usage Reference
```bash
# Manual console dry-run (already validated):
python3 scripts/generate_dummy_data.py dummy_data_generator/fixtures/sample_org \
    --theme "Outdoor gear launch" --rows 1 --agent console

# Expected tomorrow once API key is available:
export ANTHROPIC_API_KEY="<key>"
python3 scripts/generate_dummy_data.py Extracted_Orgs/<OrgDir> \
    --theme "High-end cycling accessories" --rows 5 --agent claude

# Validate results (always run after generation):
python3 scripts/validate_migration.py Extracted_Orgs/<OrgDir>
```

## Troubleshooting Notes
- **Module import errors:** Ensure repo root is on `PYTHONPATH` (CLI script already prepends root).
- **Missing templates:** Run `scripts/generate_migration_templates.py` for the target org before dummy data generation.
- **Agent retries:** Currently a single failure exits. For quick manual retry rerun the CLI; consider extending to capture validator output for re-prompting.
- **Lookup coverage:** Data store creates placeholders when child tables introduce new lookup values. Ensure parent tables later fill those values completely.

## Contact Points
- System prompt & agent behaviour: `dummy_data_generator/system_prompt.txt`
- Core orchestrator: `dummy_data_generator/cli.py`
- Dependency/backflow logic: `dummy_data_generator/data_store.py`, `dummy_data_generator/sequencer.py`
- Existing validation pipeline: `scripts/validate_migration.py`
