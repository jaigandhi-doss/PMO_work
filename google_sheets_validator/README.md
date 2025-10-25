# Google Sheets Validator Generator

Generate self-contained Google Sheets validators for DOSS migration data. No servers, no APIs, no infrastructure - just a spreadsheet with embedded validation logic.

## Quick Start

### 1. Generate Validator

```bash
python google_sheets_validator/generate_validator.py <data_model_directory>
```

Example:
```bash
python google_sheets_validator/generate_validator.py \
  Extracted_Orgs/Bootloader_Complete_Data_Model_20250101/
```

This creates three files in the data model directory:
- `google_sheets_validator.gs` - Apps Script code to paste into Google Sheets
- `google_sheets_setup_instructions.md` - Step-by-step setup guide
- `google_sheets_schema_reference.json` - Human-readable schema for reference

### 2. Set Up Google Sheet

1. Go to [sheets.google.com](https://sheets.google.com)
2. Create new blank spreadsheet
3. Click **Extensions → Apps Script**
4. Delete default code, paste contents of `google_sheets_validator.gs`
5. Click **Save**, close Apps Script tab
6. Follow instructions in `google_sheets_setup_instructions.md` to create table tabs

### 3. Use Validator

1. Enter migration data in table tabs
2. Click **🔍 DOSS Migration → Validate All Data** in menu
3. Review errors in "Validation Errors" tab
4. Fix errors and re-validate
5. When validation passes, follow "Upload Order" tab to upload to DOSS

## Features

✅ **No Infrastructure** - Runs entirely in your browser, no servers required
✅ **Familiar Interface** - Standard spreadsheet, everyone knows how to use it
✅ **Visual Error Highlighting** - Invalid cells highlighted in red
✅ **Comprehensive Validation** - Required fields, enums, lookups, types
✅ **Dependency Analysis** - Automatic upload order based on table relationships
✅ **Easy Distribution** - Share Google Sheet link, recipients make a copy
✅ **Version History** - Google Sheets built-in version control
✅ **Collaboration** - Multiple users can edit simultaneously

## Command-Line Options

### Generate for Specific Tables Only

```bash
python google_sheets_validator/generate_validator.py \
  Extracted_Orgs/MyOrg_Model/ \
  --tables "Organizations" "Contacts" "Products"
```

### Generate with Custom Output Directory

```bash
python google_sheets_validator/generate_validator.py \
  Extracted_Orgs/MyOrg_Model/ \
  --output ./my-validator/
```

### View Help

```bash
python google_sheets_validator/generate_validator.py --help
```

## Validation Rules

The generated validator checks:

| Validation Type | Description | Example Error |
|----------------|-------------|---------------|
| **Required Fields** | Non-empty values in required columns | "Required field 'Name' is empty" |
| **Enum Values** | Values must be in allowed options | "Value 'Inactive' not in {Active, Pending}" |
| **Lookup References** | Values must exist in referenced table | "'Acme Corp' not found in Organizations.Name" |
| **Email Format** | Valid email address format | "'john@invalid' is not a valid email" |
| **URL Format** | Valid URL format (http/https) | "'example' is not a valid URL" |
| **Number Format** | Numeric values only | "'abc' is not a valid number" |
| **Schema Match** | All required columns present | "Column 'Contact Name' missing from CSV" |

## Google Sheet Structure

### Table Tabs
- One tab per table (exact name matching)
- Row 1: Column headers (from DOSS schema)
- Row 2: Type hints (grayed out, informational)
- Row 3+: Your migration data

### System Tabs
- **Validation Errors**: Auto-populated with validation results
- **Upload Order**: Auto-generated dependency-based upload sequence

### Custom Menu
- **🔍 DOSS Migration**
  - Validate All Data
  - Clear Error Highlighting
  - Clear Validation Errors
  - About

## Limitations

### Google Sheets Limits
- **10 million cells** total per spreadsheet
- **40,000 rows** per sheet (tab)
- **6 minute** Apps Script execution timeout

For large datasets:
- Split into multiple Google Sheets
- Validate subsets separately
- Use Python validator for final validation

### Validation Complexity
- ❌ Multi-column lookup groups not supported (v1)
- ❌ Formula field validation not supported
- ❌ Parent-child row matching not supported
- ✅ Single-column lookups fully supported
- ✅ All basic type validations supported

## Troubleshooting

### Menu Doesn't Appear
- Refresh the page (Cmd+R / Ctrl+R)
- Or: Apps Script → Run → `onOpen()`

### "Sheet not found" Error
- Ensure tab names match table names exactly (case-sensitive)
- Check for extra spaces in tab names

### Validation Timeout
- Reduce dataset size (fewer rows)
- Validate tables individually (comment out tables in SCHEMA object)

### Slow Performance
- Google Sheets slower than Python for >1000 rows
- Consider Python validator for large datasets
- Or split data into multiple sheets

## Example Workflow

```bash
# 1. Extract DOSS data model
python scripts/retrieve_complete_data_model.py <org-id>

# 2. Generate Google Sheets validator
python google_sheets_validator/generate_validator.py \
  output/MyOrg_Complete_Data_Model_20250109/

# 3. Create Google Sheet and paste validator.gs

# 4. Set up table tabs per instructions

# 5. Enter migration data

# 6. Validate → Fix errors → Re-validate

# 7. Upload to DOSS following Upload Order
```

## Development

### Project Structure

```
google_sheets_validator/
├── generate_validator.py        # Main CLI script
├── templates/
│   ├── validator_template.gs   # Apps Script template
│   └── instructions_template.md
├── src/
│   ├── schema_parser.py        # Parse DOSS schema CSVs
│   ├── js_generator.py         # Generate JavaScript code
│   ├── dependency_analyzer.py  # Extract table dependencies
│   └── template_engine.py      # Template interpolation
└── tests/
    ├── test_schema_parser.py
    └── fixtures/
```

### Running Tests

```bash
pytest google_sheets_validator/tests/
```

### Adding New Validation Rules

Edit `templates/validator_template.gs` and add validation logic to `validateTable()` function.

## FAQ

**Q: Can I edit the schema after generating?**
A: Yes! The schema is hardcoded JavaScript in the Apps Script. You can manually edit the SCHEMA object.

**Q: Can I use this for multiple DOSS orgs?**
A: Generate a separate validator for each org. Each validator is specific to one org's schema.

**Q: Can I auto-upload to DOSS from Google Sheets?**
A: Not yet (v1). You must manually download CSVs and upload using existing tools. Direct upload may be added in v2.

**Q: How do I share the validator with my team?**
A: Share the Google Sheet link with "Editor" access. They can make a copy for their own use.

**Q: Can I validate just one table?**
A: Yes! In the Apps Script, comment out other tables in the SCHEMA object, or generate a validator with `--tables` flag.

## Support

- **Documentation**: See [PROJECT_PLAN.md](PROJECT_PLAN.md) for detailed architecture
- **Issues**: Create GitHub issue in ROBOPMO repo
- **Questions**: Contact DOSS team

## License

Internal DOSS tool. Not for public distribution.
