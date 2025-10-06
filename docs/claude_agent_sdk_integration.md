# Claude Agent SDK Integration Notes

## Overview

We extended the dummy-data generator to support Anthropic's Claude Agent SDK as a new provider (`agent`). This flow prepares a session manifest describing the extracted organization, writes agent run artifacts under `dummy_data/agent_runs/`, and invokes an SDK runner that streams the session output.

The implementation keeps the existing manual/OpenAI strategies intact and layers the agent option on top of the unified CLI (`scripts/generate_dummy_data.py`).

## Prerequisites

1. **Node.js 18+** – the SDK ships as a Node package.
2. **Claude Agent SDK package** – install locally in the repo:
   ```bash
   npm install @anthropic-ai/claude-agent-sdk
   ```
3. **Anthropic API key** – export it (and any other required Anthropic environment variables) in the shell _before_ launching the generator. The runner inherits the current process environment.

## Key Components

| File | Purpose |
| --- | --- |
| `scripts/generate_dummy_data.py` | Normalizes CLI arguments and delegates to `dummy_data.cli.main` without forcing the `manual` provider. |
| `src/dummy_data/strategies/agent_sdk/cli.py` | Prepares the session directory, writes the manifest, resolves the runner command, and launches it when `--launch` is set. |
| `src/dummy_data/strategies/agent_sdk/runner.mjs` | Node entrypoint that loads the manifest, synthesizes the agent prompt, and streams messages from `@anthropic-ai/claude-agent-sdk`. |
| `src/dummy_data/strategies/tests/test_agent_sdk_cli.py` | Exercises manifest generation and custom runner invocation in tests. |

## What Worked

- **Manifest preparation** – Collecting reference CSV, migration directory, output directory, and metadata (theme, rows, model) provided enough context for the agent to operate autonomously.
- **Runner fallback discovery** – When explicit binaries were unavailable, detecting the SDK's `cli.js` via `node` allowed us to launch without requiring a global install.
- **Process spawning** – Forcing the runner to pass `process.execPath` as the SDK `executable` made the spawned Claude process inherit the same Node runtime that started the runner.
- **Environment propagation** – Copying `process.env` forward ensured Anthropic credentials (and any repo-specific settings) flowed into the agent subprocess.
- **Testing coverage** – The Python unit tests give quick feedback on manifest creation and CLI resolution, preventing regressions while iterating on the runner.

## What Did Not Work (and Fixes)

| Issue | Symptom | Resolution |
| --- | --- | --- |
| **`--manifest` flag mismatch** | The initial assumption was that the SDK CLI accepted `claude-agent run --manifest <file>`. The command errored with `unknown option '--manifest'`. | Replaced the direct CLI invocation with a dedicated `runner.mjs` that calls the SDK programmatically via `query()` and only expects the manifest path as an argument. |
| **Binary auto-discovery** | Local `npm install` did not expose a `claude-agent` binary on PATH, causing `CLI executable not found` errors. | Added a resolution cascade: explicit `--agent-cli`, `CLAUDE_AGENT_SDK_BIN`, system `which` for `claude-agent`/`anthropic-agent`, and finally `node node_modules/@anthropic-ai/claude-agent-sdk/cli.js`. |
| **Node spawning failure (`spawn node ENOENT`)** | The SDK attempted to spawn its own `node` executable but could not locate it when `PATH` differed inside the subprocess. | Set `executable: process.execPath` in the runner options so the SDK reuses the already-resolved Node binary. |
| **Lost environment variables** | The runner originally overwrote the `env` object, causing `Invalid API key` replies. | Merge `process.env` before appending helper variables so Anthropic credentials persist. |

## Usage Workflow

1. Ensure prerequisites are installed and environment variables exported.
2. From the repo root, run:
   ```bash
   python scripts/generate_dummy_data.py agent \
     <ExtractedOrgDir> \
     --theme "<theme>" \
     --rows <n> \
     --launch
   ```
3. The command creates `dummy_data/agent_runs/session_<timestamp>/agent_manifest.json` and streams the agent's output to the console.
4. Generated CSVs and validator artifacts are written into the chosen output directory (default: `<extracted_dir>/dummy_data`).

## Notes for Future Agent Workflows

- The runner prompt is currently tailored for dummy data generation; reuse the manifest pattern but adjust the instructions when applying Claude agents to other tasks.
- Keep the SDK version in sync with Anthropic updates—breaking changes may alter CLI shape or SDK method signatures.
- If you need custom MCP servers or additional tools, populate the `agents`/`additionalDirectories` fields within the manifest and extend `runner.mjs` accordingly.
- For multi-step agent debugging, inspect the JSON transcript emitted in the session directory; it mirrors the console stream but is easier to search programmatically.
