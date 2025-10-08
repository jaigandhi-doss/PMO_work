# Dummy Data Agent Workflow

## Overview

`robopmo generate-dummy-data` now defaults to the Claude Agent SDK workflow and the tooling is centered around a `data_templates/` workspace that supports lookup backfilling and validator-driven iterations. The command initializes prompts, reference data, creation order guidance, and launches the agent-runner manifest automatically.

## Workspace Initialization

- Generates or updates `dummy_data/` with a prompt template, a copy of the tables-and-fields reference CSV, a `data_templates/` folder (migrated from legacy `migration/` when present), a lookup-driven `creation_order.txt`, and `.backfill_backups/` when the agent writes data.
- Creation order is computed by reversing the dependency graph derived from the reference CSV; cycle-detection notes are appended when necessary.

## CLI & Manifest Changes

- `robopmo generate-dummy-data` defaults to the agent provider (`--provider agent`); manual (`--provider manual`) and OpenAI (`--provider openai`) remain available.
- All strategies now resolve template directories via `data_templates/` with fallbacks for legacy structures.
- The agent manifest records the extracted org path, reference CSV, templates directory, creation order file, session/output folders, and agent metadata (model, max steps).
- The runner prompt instructs the agent to edit CSV templates in place (manual edits or Python scripts), consult `creation_order.txt`, run `robopmo backfill-values <templates_dir>`, then `python scripts/validate_migration.py <org_dir>`, iterating until clean.

## Testing & Validation

- Unit regression: `python3 -m pytest src/dummy_data/strategies/tests/test_agent_sdk_cli.py`.
- Syntax checks via `python3 -m compileall` over modified modules.
- Manual flows verified by launching the agent runner manifest and ensuring backfill/validator commands are embedded in the prompt.
- `scripts/validate_migration.py` now defaults to **validation-only** mode. It reports schema, lookup, and enum issues without modifying input CSVs. When automated fixes are desired, rerun with `--force-correct`; the tool copies the data model directory to `<name>-FORCED_VALID`, applies column additions and lookup backfills there, and leaves the original workspace untouched.
- Validation warnings for lookup groups now focus on consistency (non-empty values must match a target row) rather than completeness.

## Node & SDK Setup Notes

- Node must be on `PATH` for Python’s `shutil.which('node')` to succeed (NVM-managed installations require sourcing `nvm.sh` and running `nvm use` in shells before invoking `robopmo`).
- Install the SDK once under the active Node version: `npm install @anthropic-ai/claude-agent-sdk` (global or project-level).
- Optional override: set `CLAUDE_AGENT_SDK_BIN` to `"node /path/to/runner.mjs"` if PATH resolution remains problematic.

## Troubleshooting Summary

- **Success cases:** Installing Node via NVM, running `nvm use`, and reinstalling the SDK within that Node context allowed `robopmo` to detect the runner automatically.
- **Failure cases:** Installing the SDK without Node, installing under a different Node version than the active shell, or invoking the command before `nvm use` led to “Using Claude Agent SDK runner: not found.”
- **Fallback:** Users can pass `--agent-cli "<node path> <runner.mjs>"` or switch to manual mode with `--provider manual` while troubleshooting.

## Summary

`generate-dummy-data` now provisions a `data_templates` workspace with reverse dependency guidance, orchestrates `backfill-values` plus validator loops, and assumes the Claude Agent SDK path once Node and the SDK are visible. Manual/OpenAI providers continue to function with the new directory layout, and explicit instructions are provided for setting up Node and the SDK when PATH issues arise.

## Rerunning Agent Sessions

- Update `dummy_data/Dummy Data Gen Prompt.md` (or pass `--initial-prompt-text`) with new guidance and run `robopmo generate-dummy-data <workspace>/dummy_data --provider agent --launch`.
- The CLI reuses existing templates, drops a new `agent_runs/session_*` folder, and resumes iterative edits without regenerating the workspace.
