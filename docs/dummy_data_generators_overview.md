# Dummy Data Generation Approaches

All dummy data tooling builds on the shared dependency graph, schema loader, and migration templates. We now maintain **three** parallel approaches, each with dedicated scripts and a tracked status so it’s clear where to pick work back up.

| Approach | Scripts & Entry Points | Current Status | Notes |
| --- | --- | --- | --- |
| **1. Agentic (Claude-based)** | `dummy_data_generator/` package, `scripts/generate_dummy_data.py` (default Anthropic agent) | **Untested** | Legacy implementation retained for reference. Requires Anthropic credentials and has not been exercised since recent refactors. |
| **2. OpenAI Structured Outputs** | `openai_dummy_data_generator/agent.py`, `openai_dummy_data_generator/cli.py`, `scripts/generate_dummy_data_openai.py` | **Tested – very slow** | Validated end-to-end but first-call latency is high because large JSON schemas must be compiled by the Responses API. Useful for strict validation, but performance tuning is needed. |
| **3. OpenAI CSV (Unstructured)** | `openai_dummy_data_generator/csv_agent.py`, `openai_dummy_data_generator/csv_cli.py`, `scripts/generate_dummy_data_openai_csv.py` | **Tested – generation order/prompting needs refinement** | Runs successfully; however lookup ordering and prompt guidance need iteration to ensure cross-table dependencies fill correctly. |

## 1. Agentic (Claude-Based System)
- **Goal:** Leverage Claude for iterative, agent-style generation with custom tools.
- **Key modules:**
  - `dummy_data_generator/agent.py` and supporting `claude_client` utilities.
  - `scripts/generate_dummy_data.py` (default mode invokes Claude flow).
- **Status:** Untested with current templates after recent repository changes. Before reactivation, confirm Anthropic API access, refresh prompt templates, and run a smoke test on a small org.

## 2. OpenAI Structured Outputs (JSON Schema)
- **Goal:** Enforce correctness via OpenAI Responses API structured outputs.
- **Key modules:**
  - Core agent: `openai_dummy_data_generator/agent.py`.
  - CLI: `openai_dummy_data_generator/cli.py` → `scripts/generate_dummy_data_openai.py`.
  - Schema builder: `openai_dummy_data_generator/schema_builder.py`.
- **Status:** Tested but **very slow** on first requests due to schema compilation overhead. Subsequent batches improve, yet still not practical for large runs. Next steps focus on reducing schema size, experimenting with smaller batch sizes, or caching schema compilations.
- **Usage:**
  ```bash
  python3 scripts/generate_dummy_data_openai.py Extracted_Orgs/<OrgDir> \
      --theme "High-end cycling gear" \
      --rows 10 \
      --batch-size 25
  ```

## 3. OpenAI CSV Prompting (Unstructured)
- **Goal:** Compare performance without schema enforcement by prompting the model to fill CSV templates directly.
- **Key modules:**
  - CSV agent: `openai_dummy_data_generator/csv_agent.py`.
  - CLI: `openai_dummy_data_generator/csv_cli.py` → `scripts/generate_dummy_data_openai_csv.py`.
- **Status:** Tested successfully, but **generation order and prompting still need refinement** to guarantee lookup resolution. Batches occasionally need manual nudges when dependencies aren’t yet populated.
- **Usage:**
  ```bash
  python3 scripts/generate_dummy_data_openai_csv.py Extracted_Orgs/<OrgDir> \
      --theme "High-end cycling gear" \
      --rows 10 \
      --batch-size 25
  ```

## Shared Post-Processing
Regardless of the generator used:
- Validate output: `python3 scripts/validate_migration.py Extracted_Orgs/<OrgDir>`.
- Inspect warnings in `validation_warnings.csv` and re-run targeted tables as needed.
- Keep API credentials (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`) out of version control.

## Active Follow-Ups
1. Benchmark all three approaches (latency, cost, validation success rate).
2. Improve lookup bootstrapping so approach #3 stays aligned with dependency ordering.
3. Add automated retries with per-row error feedback for approach #2.
4. Decide on a default experience based on findings and update the README accordingly.
