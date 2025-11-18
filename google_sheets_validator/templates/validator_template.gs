/**
 * DOSS Migration Validator - Google Apps Script
 *
 * Auto-generated validator for: {{ORG_NAME}}
 * Generated on: {{GENERATED_DATE}}
 * Version: {{VERSION}}
 *
 * This script validates migration data against a hardcoded DOSS schema.
 * No external API calls required - runs entirely in your browser.
 */

// ============================================================================
// SCHEMA DEFINITION (Auto-generated)
// ============================================================================

{{SCHEMA}}

{{DEPENDENCIES}}

{{PARENT_CHILD}}

{{METADATA}}

// ============================================================================
// VALIDATION LOGIC
// ============================================================================

/**
 * Main validation orchestrator
 * Called when user clicks "Validate All Data" in custom menu
 */
function validateAllTables() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const ui = SpreadsheetApp.getUi();

  // Show progress message
  const progressSheet = showProgressMessage('Validating migration data...');

  try {
    const errors = [];
    const warnings = [];

    // First, verify all expected sheets exist
    const missingSheets = checkRequiredSheets();
    if (missingSheets.length > 0) {
      errors.push(...missingSheets);
    }

    // Build lookup datasets once (for performance)
    const lookupData = buildLookupDatasets();

    // Validate each table
    for (const tableName in SCHEMA) {
      const sheet = ss.getSheetByName(tableName);
      if (!sheet) {
        continue; // Already reported in checkRequiredSheets
      }

      updateProgressMessage(progressSheet, `Validating ${tableName}...`);

      // Validate table structure and data
      const tableErrors = validateTable(tableName, sheet, lookupData);
      errors.push(...tableErrors);
    }

    // Clear progress message
    if (progressSheet) {
      ss.deleteSheet(progressSheet);
    }

    // Write results
    writeErrorsToSheet(errors);
    highlightErrorCells(errors);

    // Show results dialog
    if (errors.length === 0) {
      ui.alert(
        '✅ Validation Passed!',
        'All data is valid. Use "Generate Upload Order" from menu to see upload sequence.',
        ui.ButtonSet.OK
      );
    } else {
      ui.alert(
        `⚠️ Validation Failed`,
        `Found ${errors.length} error(s). See "Validation Issues" tab for details.`,
        ui.ButtonSet.OK
      );
    }

  } catch (error) {
    if (progressSheet) {
      ss.deleteSheet(progressSheet);
    }
    ui.alert('Error', `Validation failed: ${error.message}`, ui.ButtonSet.OK);
    Logger.log('Validation error: ' + error.stack);
  }
}

/**
 * Check that all required table sheets exist
 */
function checkRequiredSheets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const errors = [];

  for (const tableName in SCHEMA) {
    const sheet = ss.getSheetByName(tableName);
    if (!sheet) {
      errors.push({
        table: tableName,
        row: 0,
        column: '',
        errorType: 'SHEET_NOT_FOUND',
        message: `Sheet "${tableName}" not found in workbook`,
        value: '',
        suggestion: `Create a sheet (tab) with the exact name: ${tableName}`
      });
    }
  }

  return errors;
}

/**
 * Validate a single table
 */
function validateTable(tableName, sheet, lookupData) {
  const errors = [];
  const schema = SCHEMA[tableName];

  // Get headers
  const lastCol = sheet.getLastColumn();
  if (lastCol === 0) {
    errors.push({
      table: tableName,
      row: 0,
      column: '',
      errorType: 'EMPTY_SHEET',
      message: `Sheet "${tableName}" is empty`,
      value: '',
      suggestion: 'Add column headers in row 1'
    });
    return errors;
  }

  const headers = sheet.getRange(1, 1, 1, lastCol).getValues()[0];

  // Check for missing required columns
  const missingColumns = checkMissingColumns(tableName, headers, schema);
  errors.push(...missingColumns);

  // Get data (skip row 1=headers, row 2=descriptions, row 3=type hints)
  const lastRow = sheet.getLastRow();
  if (lastRow <= 3) {
    // No data rows, not an error
    return errors;
  }

  // Detect if row 3 is type hints (new format with descriptions)
  // Data starts at row 4 in new format, row 3 in legacy format, row 2 if no type hints
  const startRow = hasTypeHintRow(sheet, headers) ? 4 : (lastRow >= 2 ? 2 : 1);

  if (lastRow < startRow) {
    // No data rows
    return errors;
  }

  const dataRange = sheet.getRange(startRow, 1, lastRow - startRow + 1, lastCol);
  const data = dataRange.getValues();

  // Validate each row
  for (let i = 0; i < data.length; i++) {
    const rowNum = i + startRow;
    const row = data[i];

    // Skip completely empty rows
    if (row.every(cell => cell === '' || cell === null)) {
      continue;
    }

    // Validate each column
    for (let j = 0; j < headers.length; j++) {
      const columnName = headers[j];
      const columnSchema = schema.columns[columnName];

      if (!columnSchema) {
        continue; // Unknown column, not an error
      }

      const value = row[j];
      const cellErrors = validateCell(
        tableName,
        rowNum,
        columnName,
        value,
        columnSchema,
        lookupData
      );
      errors.push(...cellErrors);
    }
  }

  return errors;
}

/**
 * Check for type hint row in row 3 (with description row in row 2)
 * Also supports legacy format with type hints in row 2
 */
function hasTypeHintRow(sheet, headers) {
  if (sheet.getLastRow() < 3) {
    return false;
  }

  const row3 = sheet.getRange(3, 1, 1, headers.length).getValues()[0];

  // Check if row 3 contains type hint patterns
  const typeHintPatterns = [
    'LOOKUP TO:',
    'ENUM:',
    'REQUIRED -',
    'TEXT',
    'NUMBER',
    'DATE (',
    'EMAIL',
    'URL',
    'TRUE/FALSE'
  ];

  let matches = 0;
  let nonEmpty = 0;

  for (let value of row3) {
    if (value && String(value).trim() !== '') {
      nonEmpty++;
      const valueUpper = String(value).toUpperCase();
      for (let pattern of typeHintPatterns) {
        if (valueUpper.includes(pattern)) {
          matches++;
          break;
        }
      }
    }
  }

  // If >50% of non-empty cells match type hint patterns, it's a type hint row
  return nonEmpty > 0 && matches >= nonEmpty * 0.5;
}

/**
 * Check for missing required columns
 */
function checkMissingColumns(tableName, headers, schema) {
  const errors = [];
  const expectedColumns = Object.keys(schema.columns);
  const actualColumns = headers.filter(h => h !== '');

  for (const expectedCol of expectedColumns) {
    if (!actualColumns.includes(expectedCol)) {
      errors.push({
        table: tableName,
        row: 0,
        column: expectedCol,
        errorType: 'MISSING_COLUMN',
        message: `Required column "${expectedCol}" not found in sheet`,
        value: '',
        suggestion: `Add column "${expectedCol}" to header row`
      });
    }
  }

  return errors;
}

/**
 * Validate a single cell
 */
function validateCell(tableName, rowNum, columnName, value, columnSchema, lookupData) {
  const errors = [];

  // Check required fields
  if (columnSchema.required && (value === '' || value === null || value === undefined)) {
    errors.push({
      table: tableName,
      row: rowNum,
      column: columnName,
      errorType: 'REQUIRED_FIELD',
      message: `Required field "${columnName}" is empty`,
      value: '',
      suggestion: 'This field must have a value'
    });
    return errors;
  }

  // Skip validation for empty optional fields
  if (value === '' || value === null || value === undefined) {
    return errors;
  }

  // Validate by type
  const fieldType = columnSchema.type.toUpperCase();

  if (fieldType === 'ENUM' || columnSchema.options) {
    errors.push(...validateEnum(tableName, rowNum, columnName, value, columnSchema));
  } else if (fieldType.includes('LOOKUP')) {
    errors.push(...validateLookup(tableName, rowNum, columnName, value, columnSchema, lookupData));
  } else if (fieldType === 'EMAIL') {
    errors.push(...validateEmail(tableName, rowNum, columnName, value));
  } else if (fieldType === 'URL') {
    errors.push(...validateUrl(tableName, rowNum, columnName, value));
  } else if (fieldType === 'NUMBER' || fieldType === 'INTEGER') {
    errors.push(...validateNumber(tableName, rowNum, columnName, value));
  }

  return errors;
}

/**
 * Validate enum value
 */
function validateEnum(tableName, rowNum, columnName, value, columnSchema) {
  const errors = [];

  if (!columnSchema.options || columnSchema.options.length === 0) {
    return errors; // No options defined, skip
  }

  const valueStr = String(value).trim();

  // Check for comma-separated multi-select
  if (valueStr.includes(',')) {
    const values = valueStr.split(',').map(v => v.trim());
    const invalidValues = values.filter(v => v && !columnSchema.options.includes(v));

    if (invalidValues.length > 0) {
      errors.push({
        table: tableName,
        row: rowNum,
        column: columnName,
        errorType: 'ENUM_INVALID',
        message: `Invalid enum value(s): ${invalidValues.join(', ')}`,
        value: valueStr,
        suggestion: `Must be one or more of: ${columnSchema.options.join(', ')}`
      });
    }
  } else {
    // Single value
    if (!columnSchema.options.includes(valueStr)) {
      errors.push({
        table: tableName,
        row: rowNum,
        column: columnName,
        errorType: 'ENUM_INVALID',
        message: `Value "${valueStr}" not in allowed options`,
        value: valueStr,
        suggestion: `Must be one of: ${columnSchema.options.join(', ')}`
      });
    }
  }

  return errors;
}

/**
 * Validate lookup reference
 */
function validateLookup(tableName, rowNum, columnName, value, columnSchema, lookupData) {
  const errors = [];

  if (!columnSchema.lookupTable || !columnSchema.lookupColumn) {
    return errors; // No lookup target defined
  }

  const lookupTable = columnSchema.lookupTable;
  const lookupColumn = columnSchema.lookupColumn;
  const valueStr = String(value).trim();

  // Get available values from lookup table
  const availableValues = lookupData[lookupTable]?.[lookupColumn] || [];

  if (availableValues.length === 0) {
    errors.push({
      table: tableName,
      row: rowNum,
      column: columnName,
      errorType: 'LOOKUP_TABLE_EMPTY',
      message: `Lookup table "${lookupTable}" has no data in column "${lookupColumn}"`,
      value: valueStr,
      suggestion: `Add data to ${lookupTable} sheet first`
    });
    return errors;
  }

  // Check if value exists (case-insensitive)
  const valueLower = valueStr.toLowerCase();
  const found = availableValues.some(av => String(av).toLowerCase() === valueLower);

  if (!found) {
    // Provide helpful suggestions (first 3 values)
    const suggestions = availableValues.slice(0, 3).join(', ');
    const more = availableValues.length > 3 ? ` (and ${availableValues.length - 3} more)` : '';

    errors.push({
      table: tableName,
      row: rowNum,
      column: columnName,
      errorType: 'LOOKUP_NOT_FOUND',
      message: `Value "${valueStr}" not found in ${lookupTable}.${lookupColumn}`,
      value: valueStr,
      suggestion: `Add "${valueStr}" to ${lookupTable} first, or use existing: ${suggestions}${more}`
    });
  }

  return errors;
}

/**
 * Validate email format
 */
function validateEmail(tableName, rowNum, columnName, value) {
  const errors = [];
  const valueStr = String(value).trim();

  // Simple email regex
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  if (!emailRegex.test(valueStr)) {
    errors.push({
      table: tableName,
      row: rowNum,
      column: columnName,
      errorType: 'INVALID_FORMAT',
      message: `"${valueStr}" is not a valid email address`,
      value: valueStr,
      suggestion: 'Use format: user@example.com'
    });
  }

  return errors;
}

/**
 * Validate URL format
 */
function validateUrl(tableName, rowNum, columnName, value) {
  const errors = [];
  const valueStr = String(value).trim();

  // Simple URL regex (requires http/https)
  const urlRegex = /^https?:\/\/.+/;

  if (!urlRegex.test(valueStr)) {
    errors.push({
      table: tableName,
      row: rowNum,
      column: columnName,
      errorType: 'INVALID_FORMAT',
      message: `"${valueStr}" is not a valid URL`,
      value: valueStr,
      suggestion: 'Use format: https://example.com'
    });
  }

  return errors;
}

/**
 * Validate number format
 */
function validateNumber(tableName, rowNum, columnName, value) {
  const errors = [];

  // Check if value is numeric
  if (isNaN(Number(value))) {
    errors.push({
      table: tableName,
      row: rowNum,
      column: columnName,
      errorType: 'INVALID_FORMAT',
      message: `"${value}" is not a valid number`,
      value: String(value),
      suggestion: 'Enter numeric value only'
    });
  }

  return errors;
}

/**
 * Build lookup datasets for validation
 * Returns: { tableName: { columnName: [values...] } }
 */
function buildLookupDatasets() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const datasets = {};

  for (const tableName in SCHEMA) {
    const sheet = ss.getSheetByName(tableName);
    if (!sheet) {
      continue;
    }

    datasets[tableName] = {};

    const lastRow = sheet.getLastRow();
    const lastCol = sheet.getLastColumn();

    if (lastRow <= 1 || lastCol === 0) {
      continue; // No data
    }

    const headers = sheet.getRange(1, 1, 1, lastCol).getValues()[0];

    // Detect if row 3 is type hints (new format)
    // Data starts at row 4 in new format
    const startRow = hasTypeHintRow(sheet, headers) ? 4 : 2;

    if (lastRow < startRow) {
      continue;
    }

    const data = sheet.getRange(startRow, 1, lastRow - startRow + 1, lastCol).getValues();

    // Build set of unique values per column
    for (let j = 0; j < headers.length; j++) {
      const columnName = headers[j];
      if (!columnName) continue;

      const values = [];
      for (let i = 0; i < data.length; i++) {
        const value = data[i][j];
        if (value !== '' && value !== null && value !== undefined) {
          const valueStr = String(value).trim();
          if (!values.includes(valueStr)) {
            values.push(valueStr);
          }
        }
      }

      datasets[tableName][columnName] = values;
    }
  }

  return datasets;
}

// ============================================================================
// OUTPUT GENERATION
// ============================================================================

/**
 * Write errors to Validation Issues sheet
 */
function writeErrorsToSheet(errors) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName('Validation Issues');

  if (!sheet) {
    sheet = ss.insertSheet('Validation Issues');
  } else {
    sheet.clear();
  }

  // Header
  const headers = ['Table', 'Row', 'Column', 'Error Type', 'Message', 'Invalid Value', 'Suggestion'];
  sheet.getRange(1, 1, 1, headers.length)
    .setValues([headers])
    .setFontWeight('bold')
    .setBackground('#f3f3f3')
    .setWrap(true);

  if (errors.length === 0) {
    sheet.getRange(2, 1, 1, headers.length)
      .merge()
      .setValue('✅ No errors found! All data is valid.')
      .setFontColor('#0f9d58')
      .setFontWeight('bold')
      .setHorizontalAlignment('center');
  } else {
    // Write errors
    const rows = errors.map(e => [
      e.table,
      e.row || '',
      e.column || '',
      e.errorType,
      e.message,
      e.value || '',
      e.suggestion || ''
    ]);

    sheet.getRange(2, 1, rows.length, headers.length).setValues(rows);

    // Auto-resize columns
    for (let i = 1; i <= headers.length; i++) {
      sheet.autoResizeColumn(i);
    }

    // Set max widths
    sheet.setColumnWidth(5, Math.min(sheet.getColumnWidth(5), 400)); // Message
    sheet.setColumnWidth(7, Math.min(sheet.getColumnWidth(7), 400)); // Suggestion

    // Enable text wrapping
    sheet.getRange(2, 1, rows.length, headers.length).setWrap(true);
  }

  // Freeze header row
  sheet.setFrozenRows(1);
}

/**
 * Generate upload order based on dependencies
 */
function generateUploadOrderSheet() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName('Upload Order');

  if (!sheet) {
    sheet = ss.insertSheet('Upload Order');
  } else {
    sheet.clear();
  }

  // Title
  sheet.getRange(1, 1)
    .setValue('UPLOAD ORDER')
    .setFontWeight('bold')
    .setFontSize(14);

  sheet.getRange(2, 1, 1, 2)
    .merge()
    .setValue('Upload tables in this order to satisfy dependencies:')
    .setWrap(true);

  // Perform topological sort
  const order = topologicalSort(DEPENDENCIES);

  // Write order
  let row = 4;
  for (let i = 0; i < order.length; i++) {
    const tableName = order[i];
    const deps = DEPENDENCIES[tableName] || [];

    sheet.getRange(row, 1).setValue(`${i + 1}. ${tableName}`);

    if (deps.length > 0) {
      sheet.getRange(row, 2)
        .setValue(`(depends on: ${deps.join(', ')})`)
        .setFontColor('#666666');
    } else {
      sheet.getRange(row, 2)
        .setValue('(no dependencies)')
        .setFontColor('#999999');
    }

    row++;
  }

  // Add instructions
  row += 2;
  sheet.getRange(row, 1, 1, 2)
    .merge()
    .setValue('⚠️  Upload parent tables before child tables')
    .setFontWeight('bold');

  sheet.getRange(row + 1, 1, 1, 2)
    .merge()
    .setValue('✅ Follow this order to avoid lookup errors');

  // Auto-resize
  sheet.autoResizeColumn(1);
  sheet.autoResizeColumn(2);
}

/**
 * Simple topological sort
 */
function topologicalSort(dependencies) {
  const sorted = [];
  const visited = new Set();

  function visit(tableName) {
    if (visited.has(tableName)) {
      return;
    }
    visited.add(tableName);

    const deps = dependencies[tableName] || [];
    for (const dep of deps) {
      visit(dep);
    }

    sorted.push(tableName);
  }

  // Visit all tables
  for (const tableName in SCHEMA) {
    visit(tableName);
  }

  return sorted;
}

/**
 * Highlight error cells with red background
 */
function highlightErrorCells(errors) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  // First, clear all highlighting in data rows only (preserve header rows 1-3)
  // Also preserve formula and autogenerated ID column backgrounds
  for (const tableName in SCHEMA) {
    const sheet = ss.getSheetByName(tableName);
    if (!sheet) continue;

    const lastRow = sheet.getLastRow();
    const lastCol = sheet.getLastColumn();

    // Only clear backgrounds in data rows (starting from row 4)
    if (lastRow >= 4 && lastCol > 0) {
      const dataRowCount = lastRow - 3;
      const headers = sheet.getRange(1, 1, 1, lastCol).getValues()[0];
      const tableSchema = SCHEMA[tableName];

      // Clear backgrounds column by column, skipping formula and autogenerated ID columns
      for (let colIndex = 1; colIndex <= lastCol; colIndex++) {
        const columnName = headers[colIndex - 1];
        const columnSchema = tableSchema?.columns[columnName];

        // Skip formula and autogenerated ID columns (they have gray backgrounds that should be preserved)
        if (columnSchema && (columnSchema.isFormula || columnSchema.isAutogeneratedId)) {
          continue;
        }

        // Clear background for this column's data rows
        sheet.getRange(4, colIndex, dataRowCount, 1).setBackground(null);
      }
    }
  }

  // Highlight error cells
  for (const error of errors) {
    if (!error.table || !error.column || !error.row || error.row === 0) {
      continue; // Skip structural errors
    }

    const sheet = ss.getSheetByName(error.table);
    if (!sheet) {
      continue;
    }

    const headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
    const colIndex = headers.indexOf(error.column) + 1;

    if (colIndex > 0) {
      sheet.getRange(error.row, colIndex).setBackground('#f4c7c3'); // Light red
    }
  }
}

// ============================================================================
// PROGRESS INDICATOR
// ============================================================================

/**
 * Show progress message in temporary sheet
 */
function showProgressMessage(message) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  // Check if progress sheet already exists
  let sheet = ss.getSheetByName('_Progress_');
  if (sheet) {
    ss.deleteSheet(sheet);
  }

  sheet = ss.insertSheet('_Progress_');
  sheet.getRange(1, 1)
    .setValue(message)
    .setFontSize(14)
    .setFontWeight('bold');

  SpreadsheetApp.flush();
  return sheet;
}

/**
 * Update progress message
 */
function updateProgressMessage(sheet, message) {
  if (sheet) {
    sheet.getRange(1, 1).setValue(message);
    SpreadsheetApp.flush();
  }
}

// ============================================================================
// AUTO-SETUP
// ============================================================================

/**
 * Create table summary sheet with descriptions
 */
function createTableSummarySheet(ss) {
  // Check if summary sheet already exists
  let summarySheet = ss.getSheetByName('📋 Table Summary');
  if (summarySheet) {
    ss.deleteSheet(summarySheet);
  }

  summarySheet = ss.insertSheet('📋 Table Summary');

  // Title
  summarySheet.getRange(1, 1, 1, 3)
    .merge()
    .setValue('DOSS Migration - Table Summary')
    .setFontWeight('bold')
    .setFontSize(14)
    .setBackground('#4a86e8')
    .setFontColor('#ffffff')
    .setHorizontalAlignment('center');

  // Headers
  summarySheet.getRange(2, 1, 1, 3)
    .setValues([['Table Name', 'Description', 'Columns']])
    .setFontWeight('bold')
    .setBackground('#f3f3f3')
    .setHorizontalAlignment('center');

  // Collect table data
  const tableData = [];
  for (const tableName in SCHEMA) {
    const tableSchema = SCHEMA[tableName];
    const columnCount = Object.keys(tableSchema.columns).length;
    const description = tableSchema.description || '(no description)';
    tableData.push([tableName, description, columnCount]);
  }

  // Sort by table name
  tableData.sort((a, b) => a[0].localeCompare(b[0]));

  // Write data
  if (tableData.length > 0) {
    summarySheet.getRange(3, 1, tableData.length, 3).setValues(tableData);
  }

  // Auto-resize columns
  summarySheet.autoResizeColumn(1);
  summarySheet.autoResizeColumn(2);
  summarySheet.autoResizeColumn(3);

  // Set reasonable max widths
  if (summarySheet.getColumnWidth(1) > 250) {
    summarySheet.setColumnWidth(1, 250);
  }
  if (summarySheet.getColumnWidth(2) > 500) {
    summarySheet.setColumnWidth(2, 500);
  }

  // Enable text wrapping for description column
  summarySheet.getRange(3, 2, tableData.length, 1).setWrap(true);

  // Freeze header rows
  summarySheet.setFrozenRows(2);

  // Move to front
  ss.setActiveSheet(summarySheet);
  ss.moveActiveSheet(1);

  return summarySheet;
}

/**
 * Automatically create all table tabs with headers and type hints
 * Called when user clicks "Setup Tables" in menu
 */
function setupAllTables() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const ui = SpreadsheetApp.getUi();

  // Confirm with user
  const response = ui.alert(
    'Setup Tables',
    `This will create ${Object.keys(SCHEMA).length} table tabs with headers and type hints.\n\n` +
    'Existing tabs will NOT be modified.\n\n' +
    'Continue?',
    ui.ButtonSet.YES_NO
  );

  if (response !== ui.Button.YES) {
    return;
  }

  const progressSheet = showProgressMessage('Setting up tables...');
  let tabsCreated = 0;
  let tabsSkipped = 0;

  try {
    // Create table summary sheet
    updateProgressMessage(progressSheet, 'Creating table summary...');
    createTableSummarySheet(ss);
    tabsCreated++;

    // Create table tabs
    for (const tableName in SCHEMA) {
      updateProgressMessage(progressSheet, `Creating tab: ${tableName}...`);

      // Check if sheet already exists
      let sheet = ss.getSheetByName(tableName);
      if (sheet) {
        tabsSkipped++;
        continue;
      }

      // Create new sheet
      sheet = ss.insertSheet(tableName);

      // Get schema
      const tableSchema = SCHEMA[tableName];
      const allColumnNames = Object.keys(tableSchema.columns);

      // Sort all columns by their order property
      const sortedColumnNames = allColumnNames.sort((a, b) => {
        const orderA = tableSchema.columns[a].order || 0;
        const orderB = tableSchema.columns[b].order || 0;
        return orderA - orderB;
      });

      // Further organize by type: autogenerated IDs, regular IDs, regular columns, formula columns
      // But maintain relative order within each category
      const autogeneratedIdColumns = [];
      const regularIdColumns = [];
      const regularColumns = [];
      const formulaColumns = [];

      for (const colName of sortedColumnNames) {
        const colSchema = tableSchema.columns[colName];
        if (colSchema.isAutogeneratedId) {
          autogeneratedIdColumns.push(colName);
        } else if (colSchema.isFormula) {
          formulaColumns.push(colName);
        } else if (colSchema.type === 'ID') {
          // Regular ID column (not autogenerated)
          regularIdColumns.push(colName);
        } else {
          regularColumns.push(colName);
        }
      }

      const columns = [...autogeneratedIdColumns, ...regularIdColumns, ...regularColumns, ...formulaColumns];

      // Identify lookup groups for color highlighting
      const lookupGroups = {}; // groupId -> [column indices]
      for (let i = 0; i < columns.length; i++) {
        const colName = columns[i];
        const colSchema = tableSchema.columns[colName];
        if (colSchema.lookupGroupId) {
          if (!lookupGroups[colSchema.lookupGroupId]) {
            lookupGroups[colSchema.lookupGroupId] = [];
          }
          lookupGroups[colSchema.lookupGroupId].push(i + 1); // 1-indexed
        }
      }

      // Assign colors to lookup groups
      const groupColors = [
        '#fce5cd', // Light orange
        '#d9ead3', // Light green
        '#d0e0e3', // Light blue
        '#f4cccc', // Light red
        '#ead1dc', // Light purple
        '#fff2cc', // Light yellow
        '#cfe2f3', // Light sky blue
        '#d9d2e9'  // Light lavender
      ];

      // Row 1: Headers
      const headers = columns;
      if (headers.length > 0) {
        sheet.getRange(1, 1, 1, headers.length)
          .setValues([headers])
          .setFontWeight('bold')
          .setBackground('#f3f3f3')
          .setHorizontalAlignment('center');

        // Apply lookup group colors to header
        let colorIndex = 0;
        for (const groupId in lookupGroups) {
          const colIndices = lookupGroups[groupId];
          const color = groupColors[colorIndex % groupColors.length];

          for (const colIndex of colIndices) {
            sheet.getRange(1, colIndex).setBackground(color);
          }

          colorIndex++;
        }
      }

      // Row 2: Field descriptions
      const descriptions = columns.map(colName => {
        const colSchema = tableSchema.columns[colName];
        return colSchema.fieldDescription || '';
      });

      if (descriptions.length > 0) {
        sheet.getRange(2, 1, 1, descriptions.length)
          .setValues([descriptions])
          .setFontColor('#444444')
          .setFontSize(9)
          .setBackground('#fafafa')
          .setWrap(true);

        // Protect description row
        const descProtection = sheet.getRange(2, 1, 1, descriptions.length).protect();
        descProtection.setDescription('Field description row - for reference only');
        descProtection.setWarningOnly(true);
      }

      // Row 3: Type hints
      const typeHints = columns.map(colName => {
        const colSchema = tableSchema.columns[colName];
        return colSchema.description || colSchema.type;
      });

      if (typeHints.length > 0) {
        sheet.getRange(3, 1, 1, typeHints.length)
          .setValues([typeHints])
          .setFontColor('#666666')
          .setFontStyle('italic')
          .setBackground('#f9f9f9')
          .setWrap(true);

        // Protect type hint row (users can still edit, but with warning)
        const protection = sheet.getRange(3, 1, 1, typeHints.length).protect();
        protection.setDescription('Type hint row - for reference only');
        protection.setWarningOnly(true);
      }

      // Row 4: Empty data row (for reference)
      if (headers.length > 0) {
        const emptyRow = new Array(headers.length).fill('');
        sheet.getRange(4, 1, 1, headers.length).setValues([emptyRow]);
      }

      // Auto-resize columns with padding
      for (let i = 1; i <= headers.length; i++) {
        sheet.autoResizeColumn(i);
        // Add 20px padding
        const currentWidth = sheet.getColumnWidth(i);
        const paddedWidth = currentWidth + 20;
        // Set max width to 400px
        const finalWidth = Math.min(paddedWidth, 400);
        sheet.setColumnWidth(i, finalWidth);
      }

      // Freeze header row
      sheet.setFrozenRows(1);

      // Gray out and protect ONLY autogenerated ID and formula columns
      // Regular ID columns (type='ID' but not autogenerated) remain editable
      for (let i = 0; i < columns.length; i++) {
        const colName = columns[i];
        const colSchema = tableSchema.columns[colName];
        const colIndex = i + 1;

        if (colSchema.isFormula || colSchema.isAutogeneratedId) {
          // Gray out entire column (from row 1 to last row, extend to 1000 rows)
          sheet.getRange(1, colIndex, 1000, 1).setBackground('#e8e8e8');

          // Add protection with warning
          const protection = sheet.getRange(1, colIndex, 1000, 1).protect();
          if (colSchema.isFormula) {
            protection.setDescription(`Formula column "${colName}" - computed automatically, do not edit`);
          } else if (colSchema.isAutogeneratedId) {
            protection.setDescription(`Auto-generated ID column "${colName}" - system managed, do not edit`);
          }
          protection.setWarningOnly(true);
        }
        // Note: Regular ID columns (type='ID' but not autogenerated) are NOT grayed out or protected
      }

      tabsCreated++;
    }

    // Create system tabs
    updateProgressMessage(progressSheet, 'Creating system tabs...');

    // Validation Issues tab
    if (!ss.getSheetByName('Validation Issues')) {
      const errorsSheet = ss.insertSheet('Validation Issues');
      errorsSheet.getRange(1, 1)
        .setValue('Click "Validate All Data" in the menu to run validation')
        .setFontStyle('italic')
        .setFontColor('#666666');
      errorsSheet.setTabColor('#ff0000');
      tabsCreated++;
    }

    // Upload Order tab
    if (!ss.getSheetByName('Upload Order')) {
      const orderSheet = ss.insertSheet('Upload Order');
      orderSheet.getRange(1, 1)
        .setValue('Click "Validate All Data" to generate upload order')
        .setFontStyle('italic')
        .setFontColor('#666666');
      orderSheet.setTabColor('#0000ff');
      tabsCreated++;
    }

    // Move system tabs to the front
    const validationSheet = ss.getSheetByName('Validation Issues');
    const orderSheet = ss.getSheetByName('Upload Order');
    if (validationSheet) {
      ss.setActiveSheet(validationSheet);
      ss.moveActiveSheet(1);
    }
    if (orderSheet) {
      ss.setActiveSheet(orderSheet);
      ss.moveActiveSheet(2);
    }

    // Clean up progress sheet
    if (progressSheet) {
      ss.deleteSheet(progressSheet);
    }

    // Show success message
    ui.alert(
      '✅ Setup Complete!',
      `Created ${tabsCreated} new tabs\n` +
      `Skipped ${tabsSkipped} existing tabs\n\n` +
      'You can now:\n' +
      '1. Enter data in the table tabs (starting in row 4)\n' +
      '2. Click "Validate All Data" in DOSS menu when ready\n' +
      '3. Export tables to CSV for upload to DOSS',
      ui.ButtonSet.OK
    );

  } catch (error) {
    if (progressSheet) {
      ss.deleteSheet(progressSheet);
    }
    ui.alert('Error', `Setup failed: ${error.message}`, ui.ButtonSet.OK);
    Logger.log('Setup error: ' + error.stack);
  }
}

// ============================================================================
// CSV EXPORT
// ============================================================================

/**
 * Export current tab to DOSS-compatible CSV format
 * Excludes autogenerated ID columns and formula columns
 * Adds "Parent Row ID" column for child tables
 */
function exportCurrentTabToCsv() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getActiveSheet();
  const ui = SpreadsheetApp.getUi();
  const tableName = sheet.getName();

  // Check if this is a system sheet
  const systemSheets = ['Validation Issues', 'Upload Order', '📋 Table Summary', '_Progress_'];
  if (systemSheets.includes(tableName)) {
    ui.alert(
      '⚠️ Cannot Export System Sheet',
      `"${tableName}" is a system sheet and cannot be exported.\n\nPlease select a data table tab to export.`,
      ui.ButtonSet.OK
    );
    return;
  }

  // Check if table exists in schema
  if (!SCHEMA[tableName]) {
    ui.alert(
      '⚠️ Unknown Table',
      `"${tableName}" is not a recognized table in the schema.\n\nPlease select a valid data table tab.`,
      ui.ButtonSet.OK
    );
    return;
  }

  const tableSchema = SCHEMA[tableName];
  const isChildTable = PARENT_CHILD_RELATIONSHIPS[tableName] !== undefined;
  const parentTableName = PARENT_CHILD_RELATIONSHIPS[tableName] || null;

  // Build list of columns to include (excluding autogenerated IDs and formulas)
  const exportColumns = [];

  // For child tables, add "Parent Row ID" as first column
  if (isChildTable) {
    exportColumns.push('Parent Row ID');
  }

  // Add user-editable columns only (exclude autogenerated IDs and formulas)
  for (const colName in tableSchema.columns) {
    const colSchema = tableSchema.columns[colName];
    // Exclude autogenerated IDs and formula columns
    if (!colSchema.isAutogeneratedId && !colSchema.isFormula) {
      exportColumns.push(colName);
    }
  }

  // Get data from sheet (skip headers, description, type hints)
  const lastRow = sheet.getLastRow();
  const lastCol = sheet.getLastColumn();

  if (lastRow <= 3) {
    ui.alert(
      '⚠️ No Data to Export',
      `Table "${tableName}" has no data rows.\n\nAdd data starting in row 4 before exporting.`,
      ui.ButtonSet.OK
    );
    return;
  }

  const headers = sheet.getRange(1, 1, 1, lastCol).getValues()[0];

  // Detect data start row (row 4 if type hints present, else row 2)
  const startRow = hasTypeHintRow(sheet, headers) ? 4 : 2;

  if (lastRow < startRow) {
    ui.alert(
      '⚠️ No Data to Export',
      `Table "${tableName}" has no data rows.`,
      ui.ButtonSet.OK
    );
    return;
  }

  const data = sheet.getRange(startRow, 1, lastRow - startRow + 1, lastCol).getValues();

  // Build export data with filtered columns
  const exportData = [exportColumns]; // Start with headers

  for (let i = 0; i < data.length; i++) {
    const row = data[i];
    const exportRow = [];

    // For child tables, add empty Parent Row ID column
    if (isChildTable) {
      exportRow.push(''); // User needs to fill this manually
    }

    // Add data for each export column
    for (const colName of exportColumns.slice(isChildTable ? 1 : 0)) {
      const colIndex = headers.indexOf(colName);
      if (colIndex >= 0) {
        const value = row[colIndex];
        // Convert to string, handling nulls and empty values
        exportRow.push(value === null || value === undefined ? '' : String(value));
      } else {
        exportRow.push(''); // Column not found in sheet
      }
    }

    // Only include non-empty rows
    if (exportRow.some(cell => cell !== '')) {
      exportData.push(exportRow);
    }
  }

  // Convert to CSV string
  const csvContent = exportData.map(row =>
    row.map(cell => {
      // Escape quotes and wrap in quotes if contains comma, quote, or newline
      const cellStr = String(cell);
      if (cellStr.includes(',') || cellStr.includes('"') || cellStr.includes('\n')) {
        return `"${cellStr.replace(/"/g, '""')}"`;
      }
      return cellStr;
    }).join(',')
  ).join('\n');

  // Create downloadable blob
  const blob = Utilities.newBlob(csvContent, 'text/csv', `${tableName}.csv`);

  // Show download dialog with instructions
  let message = `CSV file prepared for "${tableName}".\n\n`;
  message += `Columns included: ${exportData[0].length}\n`;
  message += `Data rows: ${exportData.length - 1}\n\n`;

  if (isChildTable) {
    message += `⚠️ CHILD TABLE WARNING:\n\n`;
    message += `This is a child table of "${parentTableName}".\n\n`;
    message += `Before uploading to DOSS:\n`;
    message += `1. The "Parent Row ID" column has been added as the first column\n`;
    message += `2. You MUST fill in the Parent Row ID for each row\n`;
    message += `3. Get the Row IDs from the parent table in DOSS\n`;
    message += `4. Match each child row to its parent using the DOSS Row ID\n\n`;
    message += `Without valid Parent Row IDs, the upload will fail.\n\n`;
  }

  message += `Excluded columns:\n`;
  message += `- Auto-generated ID fields (system managed)\n`;
  message += `- Formula/computed fields (calculated by DOSS)\n\n`;

  message += `The file is ready to download. Click OK to proceed.`;

  const response = ui.alert('📥 Export to CSV', message, ui.ButtonSet.OK_CANCEL);

  if (response === ui.Button.OK) {
    // Create a temporary sheet with the export data
    const exportSheetName = `_EXPORT_${tableName}_`;
    let exportSheet = ss.getSheetByName(exportSheetName);

    // Delete if exists
    if (exportSheet) {
      ss.deleteSheet(exportSheet);
    }

    exportSheet = ss.insertSheet(exportSheetName);

    // Write export data to sheet
    exportSheet.getRange(1, 1, exportData.length, exportData[0].length).setValues(exportData);

    // Format header row
    exportSheet.getRange(1, 1, 1, exportData[0].length)
      .setFontWeight('bold')
      .setBackground('#4a86e8')
      .setFontColor('#ffffff');

    // Highlight Parent Row ID column if child table
    if (isChildTable) {
      exportSheet.getRange(1, 1, exportData.length, 1)
        .setBackground('#fff2cc')
        .setNote('⚠️ REQUIRED: Fill in Parent Row IDs from DOSS before uploading');
    }

    // Auto-resize columns
    for (let i = 1; i <= exportData[0].length; i++) {
      exportSheet.autoResizeColumn(i);
    }

    // Activate the export sheet
    ss.setActiveSheet(exportSheet);

    ui.alert(
      '✅ Export Ready',
      `Export sheet "${exportSheetName}" has been created.\n\n` +
      `To download as CSV:\n` +
      `1. Go to File → Download → Comma Separated Values (.csv)\n` +
      `2. The file will be named based on your sheet title\n` +
      `3. Upload to DOSS\n\n` +
      (isChildTable ? `⚠️ Don't forget to fill in the Parent Row ID column (highlighted in yellow)!\n\n` : '') +
      `You can delete this export sheet after downloading.`,
      ui.ButtonSet.OK
    );
  }
}

// ============================================================================
// CUSTOM MENU
// ============================================================================

/**
 * Create custom menu on open
 */
function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('🔍 DOSS')
    .addItem('🔧 Setup Tables', 'setupAllTables')
    .addSeparator()
    .addItem('✅ Validate All Data', 'validateAllTables')
    .addItem('📊 Generate Upload Order', 'generateUploadOrderSheet')
    .addSeparator()
    .addItem('📥 Export Current Tab to CSV', 'exportCurrentTabToCsv')
    .addSeparator()
    .addItem('Clear Error Highlighting', 'clearHighlighting')
    .addItem('Clear Validation Issues', 'clearValidationIssues')
    .addSeparator()
    .addItem('About', 'showAbout')
    .addToUi();
}

/**
 * Clear error highlighting
 */
function clearHighlighting() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  for (const tableName in SCHEMA) {
    const sheet = ss.getSheetByName(tableName);
    if (!sheet) continue;

    const lastRow = sheet.getLastRow();
    const lastCol = sheet.getLastColumn();

    // Only clear backgrounds in data rows (starting from row 4)
    // Also preserve formula and autogenerated ID column backgrounds
    if (lastRow >= 4 && lastCol > 0) {
      const dataRowCount = lastRow - 3;
      const headers = sheet.getRange(1, 1, 1, lastCol).getValues()[0];
      const tableSchema = SCHEMA[tableName];

      // Clear backgrounds column by column, skipping formula and autogenerated ID columns
      for (let colIndex = 1; colIndex <= lastCol; colIndex++) {
        const columnName = headers[colIndex - 1];
        const columnSchema = tableSchema?.columns[columnName];

        // Skip formula and autogenerated ID columns (they have gray backgrounds that should be preserved)
        if (columnSchema && (columnSchema.isFormula || columnSchema.isAutogeneratedId)) {
          continue;
        }

        // Clear background for this column's data rows
        sheet.getRange(4, colIndex, dataRowCount, 1).setBackground(null);
      }
    }
  }

  SpreadsheetApp.getUi().alert('✅ Error highlighting cleared');
}

/**
 * Clear validation issues sheet
 */
function clearValidationIssues() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName('Validation Issues');

  if (sheet) {
    sheet.clear();
  }

  SpreadsheetApp.getUi().alert('✅ Validation issues cleared');
}

/**
 * Show about dialog
 */
function showAbout() {
  const ui = SpreadsheetApp.getUi();

  const message = `DOSS Migration Validator

Organization: ${METADATA.organizationName}
Generated: ${METADATA.generatedDate}
Tables: ${METADATA.tableCount}
Columns: ${METADATA.columnCount}
Version: ${METADATA.version}

This spreadsheet validates migration data against the DOSS schema.

How to use:
📋 Add data to table tabs
✅ Click "Validate All Data" in DOSS menu
📊 Generate upload order when ready
📥 Export tables to CSV for DOSS upload

For support, contact DOSS team.`;

  ui.alert('DOSS Migration Validator', message, ui.ButtonSet.OK);
}
