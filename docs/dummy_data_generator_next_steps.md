# Dummy Data Generator – Tomorrow’s Action Plan

## Branch & Code Snapshot
- **Branch:** `openai-structured-generator`
- **Primary packages:**
  - `dummy_data_generator/` – original Claude-based flow (intact for reference).
  - `openai_dummy_data_generator/` – new OpenAI structured-output flow (JSON Schema per batch).
- **Entry scripts:**
  - `scripts/generate_dummy_data.py` → Agentic Claude flow (currently **untested**).
  - `scripts/generate_dummy_data_openai.py` → OpenAI structured outputs (**tested, very slow**).
  - `scripts/generate_dummy_data_openai_csv.py` → OpenAI CSV prompting (**tested, needs dependency-order tweaks**).

## Approach Status Quick Reference
| # | Approach | Scripts | Current Status |
| --- | --- | --- | --- |
| 1 | Claude agentic | `dummy_data_generator/`, `scripts/generate_dummy_data.py` | Untested with latest templates; confirm Anthropic access and smoke-test. |
| 2 | OpenAI structured outputs | `openai_dummy_data_generator/agent.py`, `cli.py`, `scripts/generate_dummy_data_openai.py` | Tested but initial requests are extremely slow due to schema compilation. |
| 3 | OpenAI CSV prompting | `openai_dummy_data_generator/csv_agent.py`, `csv_cli.py`, `scripts/generate_dummy_data_openai_csv.py` | Tested; needs generation-order/prompt adjustments to fully respect lookup dependencies. |

## Environment Setup Checklist (Tomorrow)
1. Install latest dependencies:
   ```bash
   python3 -m pip install --upgrade openai
   ```
2. Export API key before running the OpenAI flow:
   ```bash
   export OPENAI_API_KEY="<your-key>"
   ```
3. (Optional) Confirm Anthropic/Claude setup if we want to compare outputs:
   ```bash
   export ANTHROPIC_API_KEY="<your-key>"
   ```

## Running the OpenAI Generator
```bash
python3 scripts/generate_dummy_data_openai.py Extracted_Orgs/<OrgDir> \
    --theme "<theme description>" \
    --rows 10 \
    --batch-size 25  # optional, must be ≤50
```
- Output CSVs land in `<OrgDir>/dummy_data_openai/`.
- Progress logs are printed per table/batch; failures surface as exceptions (no silent skips).

### CSV Prompt Variant (No Structured Outputs)
```bash
python3 scripts/generate_dummy_data_openai_csv.py Extracted_Orgs/<OrgDir> \
    --theme "<theme description>" \
    --rows 10 \
    --batch-size 25  # optional, must be ≤50
```
- Outputs land in `<OrgDir>/dummy_data_openai_csv/`.
- Reuses the same migration templates; prompts model with the CSV skeleton and parses plain text output.
- Two-attempt retry loop already wired in; errors surface quickly when header/type-hint rows do not match.

### After Generation
1. Validate with existing tooling:
   ```bash
   python3 scripts/validate_migration.py Extracted_Orgs/<OrgDir>
   ```
2. Review validator outputs and rerun generator (or individual tables) if issues appear.
3. Commit artifacts only after validation passes and confirm no API secrets are stored.

## Known Follow-ups
- **Performance Comparison:** Time both scripts (structured vs CSV) on the same table set; capture latency + token counts if possible.
- **Retry Enhancements:** Structured flow still aborts on first schema failure—mirror the CSV retry strategy with validator feedback.
- **Theme Presets:** Helpful to craft default themes (e.g., outdoor retail, biotech lab) for faster prompts.
- **Benchmarking:** Compare Claude vs OpenAI outputs for a representative org to decide long-term path.
- **Documentation:** Sync README once feature is stable; today’s docs live under `docs/dummy_data_generators_overview.md`.

## Quick Verification Commands
- Run unit tests for new package:
  ```bash
  python3 -m unittest discover openai_dummy_data_generator/tests
  ```
- Smoke-test with sample fixture (requires manual JSON answers today):
  ```bash
  python3 scripts/generate_dummy_data_openai.py dummy_data_generator/fixtures/sample_org \
      --theme "Outdoor gear launch" --rows 1 --batch-size 1
  ```
  *(Will raise API error until OPENAI_API_KEY is configured.)*

## Notes from Today
- Dynamic JSON schemas now embed any pre-filled lookup values, ensuring upstream tables receive consistent data.
- Max batch size is capped at 50 to keep prompts manageable.
- Documentation for both generators already added: `docs/dummy_data_generators_overview.md`.

Feel free to jot additional observations below before end-of-day so nothing is lost overnight.
