# CSV Download/Upload Exploration Plan

## Overview
This document outlines the plan for adding CSV download and upload functionality to interact with DOSS table data via GraphQL API.

## Current State Analysis

### What Exists
- ✅ Authentication system (config.py) - supports env vars, .env, config.json
- ✅ GraphQL API client (doss_api.py) - handles requests with auth
- ✅ Schema download capability - `downloadTableJson` query gets table structure
- ✅ Data structures for tables/columns (data_model.py)

### What's Missing
- ❌ Query to download table **data** (rows) as CSV
- ❌ Mutation to upload CSV data to existing tables
- ❌ Row-level data handling and CSV conversion utilities

## Goals

### 1. CSV Download Functionality
**Objective**: Download table data as CSV with row limits

**Requirements**:
- Query table data (rows) from DOSS GraphQL API
- Support row limit parameter (e.g., max 1000 rows)
- Convert GraphQL response to CSV format
- Handle different column types (TEXT, NUMBER, LOOKUP, DATE, ENUM, etc.)
- Handle LOOKUP columns (display values vs IDs)

**Key Questions to Answer**:
- What GraphQL query retrieves table rows?
- What's the response structure for table data?
- How are LOOKUP values represented in row data?
- Are there pagination options?
- What's a reasonable max row limit?

### 2. CSV Upload Functionality
**Objective**: Upload CSV data to existing DOSS tables

**Requirements**:
- Parse CSV file with proper data types
- Validate against table schema
- Handle LOOKUP columns (resolve names to IDs)
- Create/update rows via GraphQL mutation
- Error handling and validation feedback

**Key Questions to Answer**:
- What mutation creates/updates table rows?
- Can we batch upload multiple rows?
- How do we handle LOOKUP references in uploads?
- What's the mutation input structure?
- How are errors reported?

## Implementation Plan

### Phase 1: API Research & Testing (Current Phase)
1. **Examine GraphQL schema** - Look for queries/mutations related to:
   - Table data queries (getTableRows, tableData, etc.)
   - Row creation/update mutations (createRow, updateRow, uploadData, etc.)

2. **Test queries manually** - Use curl or GraphQL client to:
   - Download sample table data
   - Inspect response structure
   - Test with different column types

3. **Test mutations manually** - Attempt to:
   - Create a single row
   - Update an existing row
   - Batch create multiple rows

### Phase 2: Module Development
1. **Create `doss_data_api.py`** - Extend existing API client with:
   - `download_table_data(table_id, limit)` - Query table rows
   - `upload_table_data(table_id, rows)` - Upload rows to table
   - Row-level CRUD operations if needed

2. **Create `csv_handler.py`** - CSV utilities:
   - Convert GraphQL row data to CSV format
   - Parse CSV into row data structures
   - Handle type conversions
   - Resolve LOOKUP references

3. **Create test scripts**:
   - `test_download.py` - Test downloading table data
   - `test_upload.py` - Test uploading CSV data

### Phase 3: Integration & Testing
1. Test with real DOSS instance
2. Handle edge cases and errors
3. Add proper logging
4. Document usage patterns

## Directory Structure

```
DupeBot/
├── EXPLORATION_PLAN.md          # This document
├── README.md                     # Usage guide
├── src/
│   ├── doss_data_api.py         # Extended API client for data operations
│   ├── csv_handler.py           # CSV conversion utilities
│   └── data_types.py            # Data structures for rows
├── tests/
│   ├── test_download.py         # Download testing script
│   ├── test_upload.py           # Upload testing script
│   └── test_data/               # Sample CSV files for testing
└── examples/
    ├── queries/                  # Example GraphQL queries
    ├── mutations/                # Example GraphQL mutations
    └── responses/                # Sample API responses
```

## GraphQL Patterns to Research

Based on common GraphQL conventions and the existing `downloadTableJson` pattern:

### Possible Download Queries
```graphql
# Pattern 1: Direct table data query
query getTableData($tableId: ID!, $limit: Int) {
  tableData(tableId: $tableId, limit: $limit) {
    rows {
      id
      data
    }
  }
}

# Pattern 2: Table with rows
query getTableWithRows($tableId: ID!, $limit: Int) {
  table(tableId: $tableId) {
    id
    name
    rows(limit: $limit) {
      id
      values
    }
  }
}

# Pattern 3: Download as CSV directly
query downloadTableCsv($tableId: ID!, $limit: Int) {
  downloadTableCsv(tableId: $tableId, limit: $limit)
}
```

### Possible Upload Mutations
```graphql
# Pattern 1: Single row creation
mutation createRow($tableId: ID!, $data: RowInput!) {
  createRow(tableId: $tableId, data: $data) {
    id
    success
  }
}

# Pattern 2: Batch upload
mutation uploadRows($tableId: ID!, $rows: [RowInput!]!) {
  uploadRows(tableId: $tableId, rows: $rows) {
    successCount
    errors
  }
}

# Pattern 3: CSV upload
mutation uploadTableCsv($tableId: ID!, $csvData: String!) {
  uploadTableCsv(tableId: $tableId, csvData: $csvData) {
    rowsCreated
    errors
  }
}
```

## Next Steps

1. ✅ Document plan (this file)
2. ⏳ Set up DupeBot directory structure
3. ⏳ Create initial test scripts with multiple query/mutation patterns to try
4. ⏳ Get auth token and test org ID from user
5. ⏳ Test queries/mutations against real DOSS instance
6. ⏳ Identify working patterns
7. ⏳ Build proper modules based on findings
8. ⏳ Document findings and usage

## Questions for User

1. Do you have access to DOSS GraphQL schema documentation?
2. Are there any existing examples of data upload/download in DOSS?
3. What's the typical table size we should optimize for?
4. Should we handle deduplication logic (hence "DupeBot")?
5. Are there any rate limits or batch size limits we should know about?

## Notes

- Reuse authentication pattern from existing config.py
- Extend DossAPI class from existing doss_api.py
- Follow same code structure and patterns as main project
- Keep test scripts simple and well-documented for exploration phase
