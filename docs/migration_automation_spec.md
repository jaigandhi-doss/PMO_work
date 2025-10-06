# Migration Automation System

## Overview
- Automate the migration of CSV source data from `Source_Data/` into migration templates within an extracted organization directory.
- Coordinate analysis, data transformation, validation, and iteration by leveraging the Claude Agent SDK, reusing patterns from the dummy data generation system.
- Drive the workflow until `validate_migration.py` completes successfully without manual intervention.

### Implementation Highlights (2025-10-06)
- Added dedicated automation package under `src/migration_automation/` with organizer, orchestrator, and migrator modules plus reusable SDK helpers.
- Introduced migration-specific Claude runner (`src/migration_automation/runner.mjs`) that injects tailored prompts, repository context, and the required 1M context beta header.
- Default agent model now targets `claude-sonnet-4-5-20250929`; can be overridden via `--model` or `CLAUDE_AGENT_MODEL`.
- New CLI scripts (`scripts/run_migration_organizer.py`, `scripts/run_migration_orchestrator.py`, `scripts/run_migration_migrator.py`, `scripts/run_migration_automation.py`) prepare manifests, optionally launch sessions, and track state in `migration/automation/`.
- Validation feedback loop persists to `todo_state.json` and subproject `state.json`, recording issues discovered via `validate_migration.py` and marking tasks for rework.

## Repository Integration
- Add a new package at `src/migration_automation/`.
- Introduce CLI entry scripts:
  - `scripts/run_migration_organizer.py`
  - `scripts/run_migration_orchestrator.py`
- Reuse `src/dummy_data/core` utilities (graph, schema loader, sequencer, validators) where practical; add migration-specific helpers under `src/migration_automation/core/`.

## Directory & Artifact Layout
Within an extracted organization folder (`<OrgDir>`):

```
Source_Data/
    <TableName>.csv
migration/
    templates/
    automation/
        organizer_runs/<timestamp>/
            session_manifest.json
            claude_transcript.json
        subprojects/<subproject_id>/
            source/
            templates/
            tables_and_fields_reference.csv
            state.json
        orchestrator_runs/<timestamp>/
            master_manifest.json
            orchestrator_transcript.json
            todo_state.json
```

## Core Components

### Migration Organizer
- Single Claude session that surveys source data, templates, and the reference CSV to partition work into subprojects.
- Inputs: `Source_Data/`, `migration/templates/`, latest `tables_and_fields_reference.csv`.
- Outputs per subproject: curated source files, templates, reference CSV copies, and `state.json` metadata under `subprojects/<id>/` plus a summary for the orchestrator.
- CLI: `python scripts/run_migration_organizer.py <OrgDir> [--theme <theme>]`.
- Builds a Claude manifest (similar to dummy data runner) listing accessible directories and expected artifacts.

### Migration Orchestrator (Master Session)
- Persistent Claude session managing subprojects, workflow state, and subagent spawning.
- Responsibilities:
  1. Load organizer outputs and initialize a to-do board (`todo_state.json`).
  2. Launch sub-sessions for active tasks using tailored prompts.
  3. After each subagent run, execute `validate_migration.py <OrgDir>` and parse results.
  4. Update task states, handling cross-project dependencies and reassignments.
  5. Continue until all tasks are complete and validation passes.
- CLI: `python scripts/run_migration_orchestrator.py <OrgDir> [--resume --max-parallel <n>]`.
- Persists manifests, transcripts, and validation snapshots under `orchestrator_runs/`.

### Individual Migrators (Subagents)
- Task-focused Claude sessions operating on a single subproject directory.
- Steps:
  1. Analyze source data versus templates and perform necessary transformations.
  2. Write interim or final CSVs into the subproject or main `migration/` directory.
  3. Coordinate with orchestrator for validation; report status (`complete`, `blocked`, `needs_assistance`).
  4. Escalate dependencies when validation reveals issues in other subprojects.
- Support sequential execution initially, with room for configurable parallelism.

## Prompt & Manifest Design
- Share manifest structure with the dummy data Claude runner, adjusting `session_type`, resources, and expected outputs for organizer and orchestrator roles.
- Store prompt templates under `src/migration_automation/prompts/`.
- Prompts:
  - Organizer: emphasize discovery, grouping by dependency, and preparing subproject folders.
  - Orchestrator: focus on project management, validation loop, and success criteria.
  - Migrators: base template plus subproject metadata, success condition tied to `validate_migration.py`, and guidance for escalation.

## Session Management & SDK Integration
- Extract common Claude SDK helpers into `src/migration_automation/sdk_runner.py` (generalized from `src/dummy_data/strategies/agent_sdk`).
- Provide a `MigrationSessionManager` to build manifests, execute sessions, and capture transcripts.
- Respect existing environment variables (`CLAUDE_AGENT_SDK_BIN`, API keys).

## Validation & Iteration Loop
1. Migrator finishes edits; orchestrator triggers `validate_migration.py`.
2. Parse `validation_warnings.csv` and orchestrator console output.
3. Update subproject state:
   - No errors: mark complete.
   - Same-project errors: add to notes and re-run migrator.
   - Cross-project errors: mark origin `blocked`, target `pending` with reference note.
4. Track change history and validation snapshots in each `state.json`.

## CLI Workflow
```
# Prepare subprojects
python scripts/run_migration_organizer.py Extracted_Orgs/MyOrg --theme "Retail"

# Coordinate full migration
python scripts/run_migration_orchestrator.py Extracted_Orgs/MyOrg --max-parallel 1 --resume
```

## Configuration & Extensibility
- Centralize settings in `migration_automation/config.py` (prompt selection, timeouts, retry caps).
- Allow hooks for optional transform modules or custom preprocessors.

## Testing Strategy
- Unit tests mock Claude SDK interactions to verify manifest construction, state transitions, and validation parsing.
- Integration fixtures reuse sample organizations to simulate organizer/orchestrator flow with stubbed Claude responses.
- CLI smoke tests cover argument handling, resume behavior, and missing-data failure modes.

## Risks & Mitigations
- SDK rate limits: throttle subagent creation, capture errors, support `--resume` to recover.
- File collisions: keep edits inside subproject directories until validated.
- Validation churn: cap retries per subproject and escalate for manual review when exceeded.
