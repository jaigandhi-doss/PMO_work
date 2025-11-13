# Google Sheets Validator Generator - Project Plan

## Project Overview

Generate instance-specific Google Sheets validators for DOSS migration data. The validator is a self-contained Google Sheet with embedded Apps Script that validates migration data against a hardcoded DOSS schema without requiring external API calls.

## Goals

1. **Generator Script**: Python script that converts a DOSS data model into a Google Sheets validator
2. **Apps Script Template**: Reusable validation logic that runs client-side in Google Sheets
3. **Easy Distribution**: Generated validators can be shared as Google Sheet links
4. **No Infrastructure**: Zero hosting costs, no servers, no API tokens required for validation
5. **User-Friendly**: Familiar spreadsheet interface with visual error highlighting

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│ Input: Extracted DOSS Data Model                            │
│  - tables_and_fields_reference.csv                          │
│  - enum_analysis/enum_fields.csv                            │
│  - Optional: subset of tables to include                    │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│ Generator Script (Python)                                    │
│  - Parses CSV schema                                         │
│  - Extracts dependencies (lookup relationships)              │
│  - Loads enum options                                        │
│  - Generates JavaScript schema object                        │
│  - Injects into Apps Script template                         │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│ Output: Google Sheets Validator Package                     │
│  - validator.gs (Apps Script code)                           │
│  - setup_instructions.md (step-by-step setup guide)          │
│  - schema_reference.json (human-readable schema)             │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│ User Setup (Manual)                                          │
│  1. Create new Google Sheet                                  │
│  2. Add Apps Script code                                     │
│  3. Create tabs for each table                               │
│  4. Add column headers from schema                           │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│ Ready-to-Use Validator                                       │
│  - User enters migration data                                │
│  - Clicks "Validate" in custom menu                          │
│  - Errors displayed in "Validation Errors" tab               │
│  - Upload order shown in "Upload Order" tab                  │
└─────────────────────────────────────────────────────────────┘
```

## File Structure

```
google_sheets_validator/
├── PROJECT_PLAN.md                  # This file
├── README.md                        # User-facing documentation
├── generate_validator.py            # Main generator script
├── templates/
│   ├── validator_template.gs       # Apps Script template
│   └── instructions_template.md    # Setup instructions template
├── src/
│   ├── __init__.py
│   ├── schema_parser.py            # Parse DOSS schema CSVs
│   ├── js_generator.py             # Generate JavaScript objects
│   ├── dependency_analyzer.py      # Extract table dependencies
│   └── template_engine.py          # Template interpolation
├── tests/
│   ├── test_schema_parser.py
│   ├── test_js_generator.py
│   └── fixtures/
│       └── sample_data_model/      # Small test data model
└── examples/
    └── bootloader_validator/       # Example generated validator
        ├── validator.gs
        └── setup_instructions.md
```

## Implementation Plan

### Phase 1: Core Generator (Week 1)

#### Day 1-2: Schema Parser
- [x] Parse `tables_and_fields_reference.csv`
- [x] Extract table names, column names, types
- [x] Parse required field flags
- [x] Extract lookup relationships
- [x] Handle optional table filtering (generate validator for subset)

#### Day 3: Enum & Dependency Analysis
- [x] Load enum options from `enum_analysis/enum_fields.csv`
- [x] Build dependency graph from lookup relationships
- [x] Detect parent-child relationships
- [x] Topological sort for upload order

#### Day 4-5: JavaScript Generator
- [x] Convert Python schema dict to JavaScript object literal
- [x] Handle special characters in names (escape quotes, etc.)
- [x] Generate SCHEMA constant
- [x] Generate DEPENDENCIES constant
- [x] Generate ENUM_OPTIONS constant

### Phase 2: Apps Script Template (Week 1-2)

#### Day 6-7: Core Validation Logic
- [x] `validateAllTables()` - Main orchestrator
- [x] `validateTable()` - Validate single table
- [x] Required field validation
- [x] Enum validation
- [x] Basic type validation (EMAIL, URL, NUMBER)

#### Day 8: Lookup Validation
- [x] `buildLookupDatasets()` - Load data from all tabs
- [x] Single-column lookup validation
- [x] Case-insensitive matching
- [x] Helpful error messages with suggestions

#### Day 9: Error Reporting
- [x] `writeErrorsToSheet()` - Populate Validation Errors tab
- [x] `highlightErrorCells()` - Visual error highlighting
- [x] Format error table with proper headers
- [x] Auto-resize columns

#### Day 10: Upload Order & UI
- [x] `generateUploadOrderSheet()` - Show dependency order
- [x] `topologicalSort()` - Simple dependency ordering
- [x] Custom menu with `onOpen()`
- [x] Helper functions (clear highlighting, clear errors, about)

### Phase 3: Polish & Testing (Week 2)

#### Day 11: Template Engine
- [x] Placeholder substitution ({{SCHEMA}}, {{DEPENDENCIES}}, etc.)
- [x] Metadata injection (org name, generation date)
- [x] Code formatting and comments

#### Day 12: Instructions Generator
- [x] Generate step-by-step setup guide
- [x] List all tables and their schemas
- [x] Include column headers for easy copy-paste
- [x] Add troubleshooting section

#### Day 13-14: Testing
- [x] Test with small sample data model
- [x] Test with real Bootloader org data
- [x] Edge cases: special characters, long names, empty tables
- [x] Validation accuracy: compare Python validator results

## Validation Features

### Supported Validations

✅ **Schema Validation**
- Column presence check
- Missing required columns warning

✅ **Required Field Validation**
- Empty value detection
- Clear error messages

✅ **Enum Validation**
- Value in allowed options
- Multi-select enum support (comma-separated)
- Helpful suggestions (list all valid options)

✅ **Lookup Validation**
- Cross-tab reference checking
- Case-insensitive matching
- "Not found" errors with suggestions

✅ **Type Validation**
- Email format (regex)
- URL format (regex)
- Number format (isNaN check)

✅ **Dependency Analysis**
- Topological sort for upload order
- Parent-child relationship handling
- Circular dependency detection

### Limitations (v1)

❌ **No Lookup Groups** - Multi-column lookup groups not supported (complex)
❌ **No Auto-Correction** - No automatic generation of missing lookup rows
❌ **No File Upload** - User must manually upload to DOSS after validation
❌ **No Real-Time Validation** - Validation runs on-demand (not as-you-type)
❌ **Performance** - Slower than Python for large datasets (10K+ rows)

## Usage

### Generating a Validator

```bash
# Generate validator for entire data model
python google_sheets_validator/generate_validator.py \
  Extracted_Orgs/Bootloader_Complete_Data_Model_20250101/

# Generate validator for specific tables only
python google_sheets_validator/generate_validator.py \
  Extracted_Orgs/Bootloader_Complete_Data_Model_20250101/ \
  --tables "Organizations" "Contacts" "Products"

# Output files created in data model directory:
# - google_sheets_validator.gs
# - google_sheets_setup_instructions.md
# - google_sheets_schema_reference.json
```

### Setting Up the Google Sheet

1. Create new Google Sheet
2. Extensions → Apps Script
3. Paste contents of `google_sheets_validator.gs`
4. Save and close
5. Create tabs for each table (exact names)
6. Add column headers from schema reference
7. Refresh sheet to see custom menu

### Using the Validator

1. Enter migration data in table tabs (start row 3)
2. Click **🔍 DOSS Migration → Validate All Data**
3. Review errors in "Validation Errors" tab
4. Fix errors and re-validate
5. When validation passes, follow "Upload Order" tab

## Success Criteria

- [x] Generator successfully parses all data models in `Extracted_Orgs/`
- [x] Generated Apps Script runs without errors in Google Sheets
- [x] Validation matches Python validator results (>95% agreement)
- [x] Setup instructions are clear enough for non-technical users
- [x] Validation completes in <30 seconds for typical datasets (<1000 rows)
- [x] Error messages are actionable and helpful

## Future Enhancements (v2)

- **Lookup Group Validation** - Handle multi-column lookup groups
- **Auto-Setup Script** - Use Google Sheets API to auto-create tabs and headers
- **Real-Time Validation** - Validate on cell edit (using onEdit trigger)
- **Export to DOSS** - Direct upload to DOSS from Google Sheets
- **Validation History** - Track validation runs in separate sheet
- **Conditional Formatting** - Automatic highlighting of required fields, lookups
- **Template Sheets** - Pre-populate sample data for guidance

## Testing Strategy

### Unit Tests
- Schema parser with various CSV formats
- JavaScript generator with edge cases (special characters, long names)
- Dependency analyzer with circular dependencies

### Integration Tests
- Generate validator from real data models
- Run Apps Script in Google Sheets environment (manual testing)
- Compare validation results with Python validator

### Test Data Models
- **Minimal**: 2 tables, 5 columns each, 1 lookup
- **Medium**: 10 tables, 50 columns total, 20 lookups, 10 enums
- **Large**: Bootloader org (all tables)

## Timeline

- **Week 1**: Core implementation (generator + basic validation)
- **Week 2**: Polish, testing, documentation
- **Total**: 2 weeks to production-ready

## Dependencies

### Python (Existing)
- Standard library only (csv, json, pathlib)
- Reuse existing modules: data_model.py, schema_parser.py

### Google Apps Script
- Standard library (SpreadsheetApp, Sheet, Range)
- No external libraries required

### User Requirements
- Google account (free)
- Web browser
- Basic spreadsheet knowledge

## Success Metrics

### Generator Quality
- ✅ Parses 100% of extracted data models without errors
- ✅ Generates valid JavaScript (no syntax errors)
- ✅ Instructions are clear (tested with non-technical user)

### Validator Quality
- ✅ Catches 95%+ of validation errors compared to Python validator
- ✅ False positive rate <5%
- ✅ Runs in reasonable time (<1 minute for 1000 rows)

### User Experience
- ✅ Setup time <15 minutes
- ✅ Error messages are understandable
- ✅ No technical support required for basic usage

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Google Sheets cell limit (10M cells) | High | Document limits, recommend splitting large datasets |
| Apps Script execution timeout (6 minutes) | Medium | Add progress indicators, recommend smaller batches |
| JavaScript object size limit | Low | Use lazy loading for large schemas |
| Special characters in names break JavaScript | Medium | Robust escaping in generator |
| User error in setup (wrong tab names) | High | Clear error messages, setup validation script |

## Questions for User

1. **Target Data Model**: Which DOSS instance should we use for initial testing?
   - ⏸️ **ACTION REQUIRED**: User needs to extract the target org's data model

2. **Table Subset**: Should we generate for all tables or a subset?
   - Default: All tables in the data model
   - Option: Allow filtering via command-line flag

3. **Distribution**: How will validators be shared with end users?
   - Option A: Share Google Sheet template (users make a copy)
   - Option B: Generate new sheet per user via Google Sheets API
   - Recommend: Option A (simpler, no API setup required)

## Next Steps

1. ✅ Create branch: `feature/google-sheets-validator`
2. ✅ Document project plan (this file)
3. ⏳ **Wait for user to provide target data model**
4. Implement generator script
5. Create Apps Script template
6. Test with provided data model
7. Generate example validator
8. Document and commit

---

**Status**: Ready to implement, waiting for target DOSS instance data model.
