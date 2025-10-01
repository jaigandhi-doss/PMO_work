# CSV Download/Upload Findings

## Status: ✅ Both Download & Upload Complete

## Download Implementation (COMPLETED)

### Working Query Pattern

The DOSS API uses `paginatedTableRows` to fetch table data:

```graphql
query getTableRows($input: PaginatedTableRowsInput!) {
  paginatedTableRows(input: $input) {
    offset
    hasNext
    totalCount
    rows {
      id
      order
      cells {
        id
        userVisibleValue  # Human-readable value
        data              # Typed data object
        column {
          id
          order
          type
          indexType
          innerType
        }
        lookupCells {     # For LOOKUP columns
          id
          userVisibleValue
        }
      }
    }
  }
}
```

**Input Variables:**
```json
{
  "input": {
    "tableId": "table-id-here",
    "pagination": {
      "limit": 500,    // Max recommended: 500
      "offset": 0
    }
  }
}
```

### Key Discoveries

1. **Pagination**: Use `limit` and `offset` for pagination. Default batch size: 500 rows.

2. **Column Names**: Schema columns don't have IDs, so we match by order:
   - Fetch schema using `downloadTableJson` query
   - Extract column names from `columns` array
   - Match to cell data by column order

3. **Cell Values**: Each cell has two values:
   - `userVisibleValue`: Display value (use this for CSV export)
   - `data.data`: Raw typed value

4. **Data Types Supported**:
   - ID, STRING, NUMBER, DATE, BOOLEAN
   - ENUM (single value)
   - ARRAY (multiple values, e.g., ARRAY<ENUM>)
   - LOOKUP (with references to other tables)

5. **Lookup Columns**:
   - Have `lookupCells` array with referenced row info
   - `userVisibleValue` shows the looked-up value
   - Useful for display, but upload will need ID resolution

### Implementation Files

- **`src/doss_data_api_v3.py`**: Core API client
  - `download_table_rows()`: Single batch fetch
  - `download_all_table_rows()`: Auto-pagination
  - `download_table_as_csv()`: Complete CSV export

- **`download_table.py`**: User-friendly CLI script

### Usage Example

```bash
# Download entire table
python3 DupeBot/download_table.py 85b8aefc-54ac-484c-8e51-721cd5418dfe

# Download to specific file
python3 DupeBot/download_table.py <table_id> output.csv

# Download limited rows
python3 DupeBot/download_table.py <table_id> output.csv 100
```

### CSV Output Format

- **Headers**: Column names from schema (e.g., "Incoterm", "Description")
- **Values**: Human-readable `userVisibleValue` for all cells
- **Arrays**: Comma-separated within the cell (e.g., "Land, Sea, Air")
- **Empty cells**: Blank string

### Performance

- **Batch size**: 500 rows per request (recommended)
- **Large tables**: Auto-pagination handles tables of any size
- **Schema fetch**: One-time cost at beginning

## Upload Implementation (COMPLETED) ✅

### Working Mutation Pattern

The DOSS API uses `uploadTableDataCsv` with **multipart/form-data** file upload:

```graphql
mutation uploadTableDataCsv($input: UploadTableDataCsvInput!) {
  uploadTableDataCsv(input: $input) {
    id
    __typename
  }
}
```

**Input Variables:**
```json
{
  "input": {
    "tableId": "table-id-here",
    "file": null,              // Replaced by multipart file
    "delimiter": ",",
    "dateLocale": "en-US",
    "numberLocale": "en-US"
  }
}
```

### Multipart Request Structure

The request uses **3-part multipart/form-data**:

1. **Part: "operations"** (application/json)
   - Contains the GraphQL query and variables
   - `variables.input.file` set to `null`

2. **Part: "map"** (application/json)
   - Maps file reference to variable path
   - `{"1": ["variables.input.file"]}`

3. **Part: "1"** (text/csv)
   - The actual CSV file content
   - Filename and content-type included

### Key Discoveries

1. **File Upload**: Uses GraphQL multipart request spec (not base64 encoding)

2. **Automatic Processing**:
   - Server automatically parses CSV
   - Creates rows in table
   - Auto-generates Row IDs
   - Auto-generates indexed column values (e.g., DEPT-1, DEPT-2)

3. **CSV Format Requirements**:
   - Must have header row with column names
   - Column names must match table schema
   - UTF-8 encoding (handles BOM with utf-8-sig)
   - Standard CSV escaping rules

4. **No Manual Mapping Needed**:
   - Server handles type conversion automatically
   - LOOKUP columns resolved by name or ID
   - ENUM values validated automatically
   - Date/number parsing uses provided locales

5. **Response**: Simple success with table ID, or errors array

### Implementation Files

- **`src/csv_uploader.py`**: Core upload client
  - `upload_csv_file()`: Multipart file upload
  - `validate_csv_structure()`: Pre-upload validation

- **`upload_table.py`**: User-friendly CLI script

### Usage Example

```bash
# Upload CSV to table
python3 DupeBot/upload_table.py <table_id> <csv_file>

# Example
python3 DupeBot/upload_table.py 01e7eccc-f88d-4cb6-b35c-6baaa9de2c9f Departments.csv
```

### Upload Workflow

1. **Validate CSV**: Check file exists, read headers and row count
2. **Confirm**: Prompt user to proceed
3. **Upload**: Send multipart request with file
4. **Verify**: Optionally download to confirm upload

### Tested With

- **File**: Departments.csv (16 rows, 3 columns)
- **Table**: 01e7eccc-f88d-4cb6-b35c-6baaa9de2c9f
- **Result**: ✅ All 16 rows uploaded successfully
- **Row IDs**: Auto-generated UUIDs
- **Department IDs**: Auto-generated indexed IDs (DEPT-1, DEPT-2, etc.)

### Error Handling

The API returns structured errors in response:
```json
{
  "errors": [
    {
      "message": "Error description",
      ...
    }
  ]
}
```

Common errors:
- Invalid table ID
- Column name mismatch
- Invalid data type
- ENUM value not allowed
- LOOKUP reference not found

## Sample Data

All test files in `DupeBot/`:
- `getTableRows_query.txt` - Working query from GUI
- `getTableRows_response.json` - Sample response structure
- `incoterms_final.csv` - Successfully exported CSV
- `test_script.csv` - Test export with row limit

## References

- Original exploration: `examples/responses/download_test_*.json`
- API client: `src/doss_data_api_v3.py`
- Base API: `../src/doss_api.py`
