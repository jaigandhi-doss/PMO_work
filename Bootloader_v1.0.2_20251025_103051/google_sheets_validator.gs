/**
 * DOSS Migration Validator - Google Apps Script
 *
 * Auto-generated validator for: Bootloader v1.0.2
 * Generated on: 2025-10-25 10:39:06
 * Version: 1.0.0
 *
 * This script validates migration data against a hardcoded DOSS schema.
 * No external API calls required - runs entirely in your browser.
 */

// ============================================================================
// SCHEMA DEFINITION (Auto-generated)
// ============================================================================

const SCHEMA = {
  'Additional Contact Info': {
    columns: {
      'Contact': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'Bill of Materials': {
    columns: {
      'Line Total - Standard': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Parent SKU': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'REQUIRED - LOOKUP TO: SKU ON SKUs'
      },
      'Quantity': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'SKU': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'REQUIRED - LOOKUP TO: SKU ON SKUs'
      },
      'Standard Cost': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Standard Unit Cost',
        description: 'LOOKUP TO: Standard Unit Cost ON SKUs'
      },
      'Stock Keeping Unit Qty': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Stock Units / Component': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU Type',
        description: 'LOOKUP TO: SKU Type ON SKUs'
      },
      'UOM': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'UoM',
        description: 'LOOKUP TO: UoM ON SKUs'
      },
    }
  },

  'COGS Systems': {
    columns: {
      'Systems': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Consumption Line Items': {
    columns: {
      'Adjustment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Manual Adjustments',
        lookupColumn: 'Adjustment ID',
        description: 'LOOKUP TO: Adjustment ID ON Manual Adjustments'
      },
      'Consumed Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Consumption ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Consumption Unit Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Date': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Description': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Fulfillment Request ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'FR ID',
        description: 'LOOKUP TO: FR ID ON Fulfillment Requests'
      },
      'Is Scrap': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Lot(s) Consumed': {
        type: 'ARRAY<LOOKUP>',
        required: false,
        lookupTable: 'Inventory Lots',
        lookupColumn: 'Lot ID',
        description: 'LOOKUP TO: Lot ID ON Inventory Lots'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'OUT Shipment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'OUT Shipment ID',
        description: 'LOOKUP TO: OUT Shipment ID ON Outbound Shipments'
      },
      'OUT Shipment Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'OUT Shipment Status',
        description: 'LOOKUP TO: OUT Shipment Status ON Outbound Shipments'
      },
      'Parent SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'Primary Reference ID': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Prior Consumed Quantity (WO)': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Quantity UoM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Reference Transaction': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Remaining Quantity to Consume': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'RowID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'SKU': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'REQUIRED - LOOKUP TO: SKU ON SKUs'
      },
      'Sales Order - Customer Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Sales Orders'
      },
      'Sales Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO ID',
        description: 'LOOKUP TO: SO ID ON Sales Orders'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'To Consume Quantity': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
      'Work Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'WO ID',
        description: 'LOOKUP TO: WO ID ON Work Orders'
      },
    }
  },

  'Consumption Line Items by Item Group': {
    columns: {
      'Consumed Quantity by Lot': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Consumption Line Item ID': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'Consumption ID',
        description: 'REQUIRED - LOOKUP TO: Consumption ID ON Consumption Line Items'
      },
      'Description': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON Consumption Line Items'
      },
      'FO': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'Fulfillment Request ID',
        description: 'LOOKUP TO: Fulfillment Request ID ON Consumption Line Items'
      },
      'LOT': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Inventory Lots',
        lookupColumn: 'Lot ID',
        description: 'REQUIRED - LOOKUP TO: Lot ID ON Inventory Lots'
      },
      'Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'Ship From Location',
        description: 'REQUIRED - LOOKUP TO: Ship From Location ON Consumption Line Items'
      },
      'Lot Unit Cost': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory Lots',
        lookupColumn: 'Landed Unit Cost',
        description: 'LOOKUP TO: Landed Unit Cost ON Inventory Lots'
      },
      'OUT': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'OUT Shipment ID',
        description: 'LOOKUP TO: OUT Shipment ID ON Consumption Line Items'
      },
      'Quantity UoM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON Consumption Line Items'
      },
      'Sales Order - Customer Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'Sales Order - Customer Order ID',
        description: 'LOOKUP TO: Sales Order - Customer Order ID ON Consumption Line Items'
      },
      'Sales Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'Sales Order ID',
        description: 'LOOKUP TO: Sales Order ID ON Consumption Line Items'
      },
      'TO': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Consumption Line Items'
      },
      'Total Consumed Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'WO': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Consumption Line Items',
        lookupColumn: 'Work Order ID',
        description: 'LOOKUP TO: Work Order ID ON Consumption Line Items'
      },
    }
  },

  'Contacts': {
    columns: {
      'Contact ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Email': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'First Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Full Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Last Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Location(s)': {
        type: 'ARRAY<LOOKUP>',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Middle Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Organization': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Organizations'
      },
      'Phone': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Role': {
        type: 'ARRAY',
        required: false,
        description: 'ARRAY'
      },
      'Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Title': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Corporate Address Information': {
    columns: {
      'Billing Address 1': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Address 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Attention': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing City': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Country': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing State': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing ZIP': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Company Legal Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Company Short Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Organization': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Organizations'
      },
    }
  },

  'Countries': {
    columns: {
      'Address Format': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Business Hours': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Country': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Country Calling Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Currency Code': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Currencies',
        lookupColumn: 'Currency Code',
        description: 'LOOKUP TO: Currency Code ON Currencies'
      },
      'Currency Symbol': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Currencies',
        lookupColumn: 'Symbol',
        description: 'LOOKUP TO: Symbol ON Currencies'
      },
      'Date Format': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Default for Organization': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'ISO 3 Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'ISO Code': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Language': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Phone Number Format': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Postal Code Format': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Tax ID Format': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Time Zone': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Week Start Day': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Currencies': {
    columns: {
      'Currency Code': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Currency ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Currency Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Default for Org': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Symbol': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Customer Invoice Line Items': {
    columns: {
      'Description': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'REQUIRED - LOOKUP TO: Description ON SKUs'
      },
      'Discount Percent': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Invoice ID': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Customer Invoices',
        lookupColumn: 'Invoice ID',
        description: 'REQUIRED - LOOKUP TO: Invoice ID ON Customer Invoices'
      },
      'Invoiced Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Invoiced Quantity UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Line Amount Total': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Line Number': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Lot Number': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory Lots',
        lookupColumn: 'Lot ID',
        description: 'LOOKUP TO: Lot ID ON Inventory Lots'
      },
      'Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Sales Orders'
      },
      'QBO Description': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'QBO SKU': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'Unit Price': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Customer Invoices': {
    columns: {
      'Additional Discount': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Aging Category': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Amount Paid': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Balance Outstanding': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Currency': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Currencies',
        lookupColumn: 'Currency Code',
        description: 'LOOKUP TO: Currency Code ON Currencies'
      },
      'Customer': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Days Overdue': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Discount Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Discount Terms (Days)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Days for Calculation',
        description: 'LOOKUP TO: Days for Calculation ON Payment Terms'
      },
      'Discount Terms (Percent)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Discount Percentage',
        description: 'LOOKUP TO: Discount Percentage ON Payment Terms'
      },
      'Early Payment Discount': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'FR ID': {
        type: 'ARRAY<LOOKUP>',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'FR ID',
        description: 'LOOKUP TO: FR ID ON Fulfillment Requests'
      },
      'Generate Invoice File': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Invoice Amount': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Invoice Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Invoice Discount Due Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Invoice Due Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Invoice Email Sent': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Invoice File': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
      'Invoice ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Invoice Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Invoice Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Net Invoice Due': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'OUT Shipment ID': {
        type: 'ARRAY<LOOKUP>',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'OUT Shipment ID',
        description: 'LOOKUP TO: OUT Shipment ID ON Outbound Shipments'
      },
      'Paid Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Parent Organization': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Organizations'
      },
      'Payment Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Payment Terms (Days)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Days for Calculation',
        description: 'LOOKUP TO: Days for Calculation ON Payment Terms'
      },
      'SO Customer Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Sales Orders'
      },
      'SO Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Order Status',
        description: 'LOOKUP TO: Order Status ON Sales Orders'
      },
      'Send Customer Invoice Email': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Successful Import to QBO': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Today (Date)': {
        type: 'DATE',
        required: true,
        description: 'REQUIRED - DATE (YYYY-MM-DD)'
      },
      'Write Invoice to QBO': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
    }
  },

  'Customer Payment Allocations': {
    columns: {
      'Actual Invoice Application': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Application Date': {
        type: 'DATE',
        required: true,
        description: 'REQUIRED - DATE (YYYY-MM-DD)'
      },
      'Application Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Applied By': {
        type: 'USER',
        required: true,
        description: 'REQUIRED - USER'
      },
      'Currency': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Customer Payments',
        lookupColumn: 'Currency',
        description: 'REQUIRED - LOOKUP TO: Currency ON Customer Payments'
      },
      'Early Payment Discount Taken': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Invoice ID': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Customer Invoices',
        lookupColumn: 'Invoice ID',
        description: 'REQUIRED - LOOKUP TO: Invoice ID ON Customer Invoices'
      },
      'Net Remittance Applied': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Payment ID': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Customer Payments',
        lookupColumn: 'Payment ID',
        description: 'REQUIRED - LOOKUP TO: Payment ID ON Customer Payments'
      },
      'Payment Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Customer Payments',
        lookupColumn: 'Status',
        description: 'LOOKUP TO: Status ON Customer Payments'
      },
      'Remittance Amount': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Write Off Amount': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
    }
  },

  'Customer Payments': {
    columns: {
      'Applied Amount': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Auto Apply': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Bank Deposit': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Cleared Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Currency': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Currencies',
        lookupColumn: 'Currency Code',
        description: 'REQUIRED - LOOKUP TO: Currency Code ON Currencies'
      },
      'Customer': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Customer Memo': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Internal Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Organization': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Organizations'
      },
      'Payment Amount': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Payment Date': {
        type: 'DATE',
        required: true,
        description: 'REQUIRED - DATE (YYYY-MM-DD)'
      },
      'Payment ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Payment Method': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Reference Number': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Unapplied Amount': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
    }
  },

  'Departments': {
    columns: {
      'Department Description': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Department ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Department Name': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'DossARP Bulk Automations': {
    columns: {
      'Automation ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Description': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Last Ran': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Migration Automation': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Outcomes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Prerequisites': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Run Automation?': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
    }
  },

  'Email Outbox': {
    columns: {
      'Delivered Date': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Email ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Email Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Error Message': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'External Email ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Max Retries': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Opened Date': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Priority': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Recipient Email': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Recipient Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Retry Count': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Sent Date': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Source Transaction ID': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Source Transaction Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Subject': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
    }
  },

  'Email Send From Settings': {
    columns: {
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Reply to Email': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Send From Email Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Signature: Company': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Signature: Email': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Signature: Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Signature: Phone': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Signature: Title': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'Employee Directory': {
    columns: {
      'Date Joined': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Date of Birth': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Department': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Departments',
        lookupColumn: 'Department Name',
        description: 'REQUIRED - LOOKUP TO: Department Name ON Departments'
      },
      'Doss User Account': {
        type: 'USER',
        required: false,
        description: 'USER'
      },
      'Email': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Employee ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'First Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Full Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Initials': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Last Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Location': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Middle Initial': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Preferred Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Role': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Roles',
        lookupColumn: 'Role Name',
        description: 'LOOKUP TO: Role Name ON Roles'
      },
      'Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'FR Line Items': {
    columns: {
      'Description': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'FR ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'FR ID',
        description: 'LOOKUP TO: FR ID ON Fulfillment Requests'
      },
      'Item Group': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory Lots',
        lookupColumn: 'Lot ID',
        description: 'LOOKUP TO: Lot ID ON Inventory Lots'
      },
      'Line Item Subtotal': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Line Number': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Ordered Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Pending Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Requested Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Requested Quantity UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'SO Customer Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Fulfillment Requests'
      },
      'SO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'SO ID',
        description: 'LOOKUP TO: SO ID ON Fulfillment Requests'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'Ship From Location',
        description: 'LOOKUP TO: Ship From Location ON Fulfillment Requests'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'Ship To Location',
        description: 'LOOKUP TO: Ship To Location ON Fulfillment Requests'
      },
      'Shipped Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Shipped Quantity UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Fulfillment Requests'
      },
      'Unit Price': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Fiscal Calendar': {
    columns: {
      'End Date': {
        type: 'DATE',
        required: true,
        description: 'REQUIRED - DATE (YYYY-MM-DD)'
      },
      'Month': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Next Period Number': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Period Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Period Number': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Start Date': {
        type: 'DATE',
        required: true,
        description: 'REQUIRED - DATE (YYYY-MM-DD)'
      },
      'Year': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
    }
  },

  'Fulfillment Requests': {
    columns: {
      'Created At Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'FR File': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
      'FR ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Fulfillment Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Generate Pick Ticket File': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'SO Channel': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Sales Channel',
        description: 'LOOKUP TO: Sales Channel ON Sales Orders'
      },
      'SO Channel Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Sales Channel Type',
        description: 'LOOKUP TO: Sales Channel Type ON Sales Orders'
      },
      'SO Customer Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Sales Orders'
      },
      'SO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO ID',
        description: 'LOOKUP TO: SO ID ON Sales Orders'
      },
      'SO Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Order Status',
        description: 'LOOKUP TO: Order Status ON Sales Orders'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Short Fulfill Flag': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Remaining Items to Fulfill': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
      'Transfer Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer Status',
        description: 'LOOKUP TO: Transfer Status ON Transfers'
      },
      'Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'Inbound Shipments': {
    columns: {
      'Customs Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Est. Arrival Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Freight Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'IS ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Inbound BOL #': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Inbound Shipment Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Outstanding Line Items to Receive': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Outstanding Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Primary Reference ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Purchase Order #': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'Receive in Full': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Received Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Return Order #': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Returns',
        lookupColumn: 'Return ID',
        description: 'LOOKUP TO: Return ID ON Returns'
      },
      'Send ASN to WMS': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Ship Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Ship From - Parent Organization': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Parent Organization Name',
        description: 'LOOKUP TO: Parent Organization Name ON Locations'
      },
      'Ship From Full Address': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Ship From Location ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Location ID',
        description: 'LOOKUP TO: Location ID ON Locations'
      },
      'Ship To Address 1': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Ship To Address 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship To City': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship To Country (ISO 2)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'ISO Code',
        description: 'LOOKUP TO: ISO Code ON Countries'
      },
      'Ship To Country (Name)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'Country',
        description: 'LOOKUP TO: Country ON Countries'
      },
      'Ship To Full Address': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Ship To Location ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Location ID',
        description: 'LOOKUP TO: Location ID ON Locations'
      },
      'Ship To Postal Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship To State': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipment File': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
      'Shipment Total Inventory Value': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Shipment Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Shipping Total Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Tax Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Total Shipped Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Transfer Order #': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
    }
  },

  'Inbound Shipments: Line Items': {
    columns: {
      'Inbound Shipment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inbound Shipments',
        lookupColumn: 'IS ID',
        description: 'LOOKUP TO: IS ID ON Inbound Shipments'
      },
      'Inventory Value / Unit': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Outstanding Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'PO Original Order Qty': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'PO Total SKU Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'PO Unit Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Purchase Order': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'Received Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'SKU ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'ID',
        description: 'LOOKUP TO: ID ON SKUs'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inbound Shipments',
        lookupColumn: 'Ship To Location',
        description: 'LOOKUP TO: Ship To Location ON Inbound Shipments'
      },
      'Shipment Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inbound Shipments',
        lookupColumn: 'Inbound Shipment Status',
        description: 'LOOKUP TO: Inbound Shipment Status ON Inbound Shipments'
      },
      'Shipped Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'TO Unit Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Inventory Value': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Transfer Order': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
      'Weighted Shipment Distribution Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Weighted Shipment Distribution Cost / Unit': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
    }
  },

  'Incoterms': {
    columns: {
      'Description': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Incoterm': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Shipment Modes': {
        type: 'ARRAY',
        required: true,
        description: 'REQUIRED - ARRAY'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Transfer of Risk': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
    }
  },

  'Input Line Items': {
    columns: {
      'Actual Line Cost - Delta': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Actual Line Cost - Total': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Actual Unit Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Buildable Inventory': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Consumed Lots': {
        type: 'ARRAY<LOOKUP>',
        required: false,
        lookupTable: 'Inventory Lots',
        lookupColumn: 'Lot ID',
        description: 'LOOKUP TO: Lot ID ON Inventory Lots'
      },
      'Consumed Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Consumed Quantity Delta': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Cost Delta': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Currency': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'Currency',
        description: 'LOOKUP TO: Currency ON Work Orders'
      },
      'Demanded Quantity Outstanding': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Disposition Method': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Excess Quantity to Disposition': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Fulfillment Completion Check': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Inventory Is Tracked': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Inventory Tracked',
        description: 'LOOKUP TO: Inventory Tracked ON SKUs'
      },
      'Item': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'REQUIRED - LOOKUP TO: Description ON SKUs'
      },
      'Line Number': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Line Production Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Lot Selection Method': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Parent SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'Production Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Quantity Available at Production Location': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Quantity to Complete Outstanding': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Quantity to Produce': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'Shipset Quantity': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Standard Line Cost - Total': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Standard Unit Cost': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Total Quantity Demanded': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU Type',
        description: 'LOOKUP TO: SKU Type ON SKUs'
      },
      'UOM': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'WO ID': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Work Orders',
        lookupColumn: 'WO ID',
        description: 'REQUIRED - LOOKUP TO: WO ID ON Work Orders'
      },
      'WO Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'Status',
        description: 'LOOKUP TO: Status ON Work Orders'
      },
    }
  },

  'Installment Schedule': {
    columns: {
      'Date Type': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Installment Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Installment Number': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Payment Percentage': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Inventory': {
    columns: {
      'Average Unit Cost at Location': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Committed': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'In Transit': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Inventory ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Inventory SOT': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Is Inventory Location',
        description: 'LOOKUP TO: Is Inventory Location ON Locations'
      },
      'Last Adjusted': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Last Updated': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Location ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Location ID',
        description: 'LOOKUP TO: Location ID ON Locations'
      },
      'Location Name': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'On Hand - Formula': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'On Hand Flag': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'SKU': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'REQUIRED - LOOKUP TO: SKU ON SKUs'
      },
      'Scheduled': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Inventory Value': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'True Available': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'True On Hand': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU Type',
        description: 'LOOKUP TO: SKU Type ON SKUs'
      },
      'UOM': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'UoM',
        description: 'LOOKUP TO: UoM ON SKUs'
      },
      'UPC': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'UPC',
        description: 'LOOKUP TO: UPC ON SKUs'
      },
      'WIP': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'WMS': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'WMS Name',
        description: 'LOOKUP TO: WMS Name ON Locations'
      },
      'WMS Facility ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'WMS Facility ID',
        description: 'LOOKUP TO: WMS Facility ID ON Locations'
      },
      '[C] Available': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      '[C] On Hand': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      '[R] Available': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      '[R] On Hand': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Inventory Keeping SKUs': {
    columns: {
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Ref SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
    }
  },

  'Inventory Ledger': {
    columns: {
      'Adjustment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Manual Adjustments',
        lookupColumn: 'Adjustment ID',
        description: 'LOOKUP TO: Adjustment ID ON Manual Adjustments'
      },
      'Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Datetime': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'FR ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'FR ID',
        description: 'LOOKUP TO: FR ID ON Fulfillment Requests'
      },
      'IN Shipment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inbound Shipments',
        lookupColumn: 'IS ID',
        description: 'LOOKUP TO: IS ID ON Inbound Shipments'
      },
      'Inventory ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory',
        lookupColumn: 'Inventory ID',
        description: 'LOOKUP TO: Inventory ID ON Inventory'
      },
      'Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Log ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Lot': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory Lots',
        lookupColumn: 'Lot ID',
        description: 'LOOKUP TO: Lot ID ON Inventory Lots'
      },
      'Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'OUT Shipment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'OUT Shipment ID',
        description: 'LOOKUP TO: OUT Shipment ID ON Outbound Shipments'
      },
      'On Hand +/-': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'PO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'Primary Reference ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'RT ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Receiving Tickets',
        lookupColumn: 'Receiving Ticket ID',
        description: 'LOOKUP TO: Receiving Ticket ID ON Receiving Tickets'
      },
      'Reference Transaction': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Return ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Returns',
        lookupColumn: 'Return ID',
        description: 'LOOKUP TO: Return ID ON Returns'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'SO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Sales Orders'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
      'Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU Type',
        description: 'LOOKUP TO: SKU Type ON SKUs'
      },
      'WO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'WO ID',
        description: 'LOOKUP TO: WO ID ON Work Orders'
      },
    }
  },

  'Inventory Lots': {
    columns: {
      'Created At': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Current Lot Total Value': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Expiration Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Initial Lot Total Value': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Inventory ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory',
        lookupColumn: 'Inventory ID',
        description: 'LOOKUP TO: Inventory ID ON Inventory'
      },
      'Landed Unit Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Location ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Location ID',
        description: 'LOOKUP TO: Location ID ON Locations'
      },
      'Location Name': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Lot ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'PO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'Primary Reference ID': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Quantity Available': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Quantity Consumed': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Quantity Received': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'RT ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Receiving Tickets',
        lookupColumn: 'Receiving Ticket ID',
        description: 'LOOKUP TO: Receiving Ticket ID ON Receiving Tickets'
      },
      'Reference Transaction': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Return ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Returns',
        lookupColumn: 'Return ID',
        description: 'LOOKUP TO: Return ID ON Returns'
      },
      'SKU': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'REQUIRED - LOOKUP TO: SKU ON SKUs'
      },
      'System Landed Unit Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
      'WO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'WO ID',
        description: 'LOOKUP TO: WO ID ON Work Orders'
      },
      '[OVERRIDE] Landed Unit Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Invoice Email Recipients': {
    columns: {
      'Email': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Contacts',
        lookupColumn: 'Email',
        description: 'LOOKUP TO: Email ON Contacts'
      },
      'Full Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Contacts',
        lookupColumn: 'Full Name',
        description: 'LOOKUP TO: Full Name ON Contacts'
      },
      'Recipient Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'Line Items - WMS Receiving Notification Staging Table': {
    columns: {
      'Matched SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'Meta Data Field 1': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Meta Data Field 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Reported Physical Lot ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Reported Received Qty': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Reported SKU': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'SKU Match found?': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
    }
  },

  'Locations': {
    columns: {
      'Billing Address (Full)': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Address 1': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Address 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Attention': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing City': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Country': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'Country',
        description: 'LOOKUP TO: Country ON Countries'
      },
      'Billing Country (ISO)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'ISO Code',
        description: 'LOOKUP TO: ISO Code ON Countries'
      },
      'Billing Postal Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing State/Province': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Channel Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Channels',
        lookupColumn: 'Channel Name',
        description: 'LOOKUP TO: Channel Name ON Sales Channels'
      },
      'Channel Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Channels',
        lookupColumn: 'Channel Type',
        description: 'LOOKUP TO: Channel Type ON Sales Channels'
      },
      'Default Billing Contact(s)': {
        type: 'ARRAY<LOOKUP>',
        required: false,
        lookupTable: 'Contacts',
        lookupColumn: 'Email',
        description: 'LOOKUP TO: Email ON Contacts'
      },
      'Default Currency': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Currencies',
        lookupColumn: 'Currency Code',
        description: 'LOOKUP TO: Currency Code ON Currencies'
      },
      'Default Discount Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Default Freight Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Incoterms',
        lookupColumn: 'Incoterm',
        description: 'LOOKUP TO: Incoterm ON Incoterms'
      },
      'Default Logistic(s) Contacts': {
        type: 'ARRAY<LOOKUP>',
        required: false,
        lookupTable: 'Contacts',
        lookupColumn: 'Email',
        description: 'LOOKUP TO: Email ON Contacts'
      },
      'Default Payment Method': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Default Payment Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Default Procurement Contact(s)': {
        type: 'ARRAY<LOOKUP>',
        required: false,
        lookupTable: 'Contacts',
        lookupColumn: 'Full Name',
        description: 'LOOKUP TO: Full Name ON Contacts'
      },
      'Default Sales Contact(s)': {
        type: 'ARRAY<LOOKUP>',
        required: false,
        lookupTable: 'Contacts',
        lookupColumn: 'Full Name',
        description: 'LOOKUP TO: Full Name ON Contacts'
      },
      'Default Shipping/Handling Instructions': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Discount Terms (Days)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Days for Calculation',
        description: 'LOOKUP TO: Days for Calculation ON Payment Terms'
      },
      'Discount Terms (Percent)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Discount Percentage',
        description: 'LOOKUP TO: Discount Percentage ON Payment Terms'
      },
      'Inventory Source of Truth': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'WMS Info',
        lookupColumn: 'Inventory Source of Truth',
        description: 'LOOKUP TO: Inventory Source of Truth ON WMS Info'
      },
      'Is Inventory Location': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Location ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Parent Organization ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Org Code',
        description: 'LOOKUP TO: Org Code ON Organizations'
      },
      'Parent Organization Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Organizations'
      },
      'Parent Organization Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Type',
        description: 'LOOKUP TO: Type ON Organizations'
      },
      'Payment Terms (Days)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Days for Calculation',
        description: 'LOOKUP TO: Days for Calculation ON Payment Terms'
      },
      'Price Tier': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sale Price Tiers',
        lookupColumn: 'Price Tier Name',
        description: 'LOOKUP TO: Price Tier Name ON Sale Price Tiers'
      },
      'Procurement Email(s)': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Address (Full)': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Address 1': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Address 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Attention': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping City': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Country': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'Country',
        description: 'LOOKUP TO: Country ON Countries'
      },
      'Shipping Country (ISO)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'ISO Code',
        description: 'LOOKUP TO: ISO Code ON Countries'
      },
      'Shipping Postal Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping State/Province': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'WMS Facility ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'WMS Info',
        lookupColumn: 'Facility ID',
        description: 'LOOKUP TO: Facility ID ON WMS Info'
      },
      'WMS ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'WMS Info',
        lookupColumn: 'ID',
        description: 'LOOKUP TO: ID ON WMS Info'
      },
      'WMS Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'WMS Info',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON WMS Info'
      },
    }
  },

  'Manual Adjustments': {
    columns: {
      'Adjustment ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Date and Time': {
        type: 'DATE_TIME',
        required: true,
        description: 'REQUIRED - DATE_TIME'
      },
      'Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Logged By': {
        type: 'USER',
        required: false,
        description: 'USER'
      },
      'Name of Adjuster': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'On Hand +/-': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Reason': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'SKU': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'REQUIRED - LOOKUP TO: SKU ON SKUs'
      },
    }
  },

  'Org Assets': {
    columns: {
      'Asset': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Description': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Preview': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
    }
  },

  'Organization Bank Routing Info': {
    columns: {
      'Account Number': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Bank Address': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Bank Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Beneficiary Address': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Beneficiary Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Organization': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Organizations'
      },
      'Routing Number': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Organization Types': {
    columns: {
      'Organization Type': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Organizations': {
    columns: {
      'Billing Address 1': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Address 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing City': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Country': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Countries',
        lookupColumn: 'Country',
        description: 'REQUIRED - LOOKUP TO: Country ON Countries'
      },
      'Billing Country (ISO Code)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'ISO Code',
        description: 'LOOKUP TO: ISO Code ON Countries'
      },
      'Billing Post Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing State/Province': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing: ATTN': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Channel Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Channels',
        lookupColumn: 'Channel Name',
        description: 'LOOKUP TO: Channel Name ON Sales Channels'
      },
      'Channel Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Channels',
        lookupColumn: 'Channel Type',
        description: 'LOOKUP TO: Channel Type ON Sales Channels'
      },
      'Created At': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Created By': {
        type: 'USER',
        required: false,
        description: 'USER'
      },
      'Currency': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Currencies',
        lookupColumn: 'Currency Code',
        description: 'LOOKUP TO: Currency Code ON Currencies'
      },
      'Default Freight/Incoterms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Incoterms',
        lookupColumn: 'Incoterm',
        description: 'LOOKUP TO: Incoterm ON Incoterms'
      },
      'Default Payment Method': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Discount Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Discount Terms (Days)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Days for Calculation',
        description: 'LOOKUP TO: Days for Calculation ON Payment Terms'
      },
      'Discount Terms (Percent)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Discount Percentage',
        description: 'LOOKUP TO: Discount Percentage ON Payment Terms'
      },
      'Legal Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Org Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Organization ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Payment Terms': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'REQUIRED - LOOKUP TO: Term ON Payment Terms'
      },
      'Payment Terms (Days)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Days for Calculation',
        description: 'LOOKUP TO: Days for Calculation ON Payment Terms'
      },
      'Price Tier': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sale Price Tiers',
        lookupColumn: 'Price Tier Name',
        description: 'LOOKUP TO: Price Tier Name ON Sale Price Tiers'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Tax ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Taxable': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Type': {
        type: 'ARRAY',
        required: false,
        description: 'ARRAY'
      },
      'Website': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Outbound Shipment Line Items': {
    columns: {
      'Description': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'FR ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'FR ID',
        description: 'LOOKUP TO: FR ID ON Outbound Shipments'
      },
      'Line Item Subtotal': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Line Item Tax': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Line Item Total': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Line Number': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Ordered Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Ordered Quantity UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Outbound Shipment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'OUT Shipment ID',
        description: 'LOOKUP TO: OUT Shipment ID ON Outbound Shipments'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'SO Customer Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Outbound Shipments'
      },
      'SO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'SO ID',
        description: 'LOOKUP TO: SO ID ON Outbound Shipments'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'Ship From Location',
        description: 'LOOKUP TO: Ship From Location ON Outbound Shipments'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'Ship To Location',
        description: 'LOOKUP TO: Ship To Location ON Outbound Shipments'
      },
      'Shipped Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Shipped Quantity UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Outbound Shipments'
      },
      'Unit Price': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Outbound Shipments': {
    columns: {
      'BOL File': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
      'Created At Date': {
        type: 'DATE',
        required: true,
        description: 'REQUIRED - DATE (YYYY-MM-DD)'
      },
      'Delivery Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'FR ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'FR ID',
        description: 'LOOKUP TO: FR ID ON Fulfillment Requests'
      },
      'Freight Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Incoterms',
        lookupColumn: 'Incoterm',
        description: 'LOOKUP TO: Incoterm ON Incoterms'
      },
      'OUT Shipment ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'OUT Shipment Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'OUT Shipment Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Outbound BOL#': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Primary Reference ID': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Remaining Items to Ship': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'SO Customer Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Sales Orders'
      },
      'SO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO ID',
        description: 'LOOKUP TO: SO ID ON Sales Orders'
      },
      'SO Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Order Status',
        description: 'LOOKUP TO: Order Status ON Sales Orders'
      },
      'Send Delivered Email': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Send Shipped Email': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Ship Date': {
        type: 'DATE',
        required: true,
        description: 'REQUIRED - DATE (YYYY-MM-DD)'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Shipment Weight': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Shipment Weight UOM': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Shipping Broker': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Carrier': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Shipping Option': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Shipping Size': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Total Shipping Item Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Tracking Link': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Tracking PRO#': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
      'Transfer Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer Status',
        description: 'LOOKUP TO: Transfer Status ON Transfers'
      },
    }
  },

  'Output Line Items': {
    columns: {
      'Actual Line Total': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Actual Unit Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Actual Unit Cost - Delta': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Actual Unit Cost 2': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Buildable Inventory': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Completed Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Completed Quantity Delta': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Cost Delta': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Currency': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'Currency',
        description: 'LOOKUP TO: Currency ON Work Orders'
      },
      'Enough to Produce': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Input Fulfillment Check': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Inventory Is Tracked': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Inventory Tracked',
        description: 'LOOKUP TO: Inventory Tracked ON SKUs'
      },
      'Item': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'REQUIRED - LOOKUP TO: Description ON SKUs'
      },
      'Last Event Date': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Line Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Line Number': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Line Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Lot Expiry Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Output Lot ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory Lots',
        lookupColumn: 'Lot ID',
        description: 'LOOKUP TO: Lot ID ON Inventory Lots'
      },
      'Production Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Production SKU': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'REQUIRED - LOOKUP TO: SKU ON SKUs'
      },
      'Quantity Outstanding': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Scrapped Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Standard Line Total': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Standard Unit Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Target Quantity': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'WO ID': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Work Orders',
        lookupColumn: 'WO ID',
        description: 'REQUIRED - LOOKUP TO: WO ID ON Work Orders'
      },
      'WO Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'Status',
        description: 'LOOKUP TO: Status ON Work Orders'
      },
    }
  },

  'PO Email Recipients': {
    columns: {
      'Email': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Contacts',
        lookupColumn: 'Email',
        description: 'LOOKUP TO: Email ON Contacts'
      },
      'Full Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Contacts',
        lookupColumn: 'Full Name',
        description: 'LOOKUP TO: Full Name ON Contacts'
      },
      'Recepient Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'PO Line Items': {
    columns: {
      'Allocate across Inventory': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Description': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'In Transit Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Inventory Is Tracked': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Inventory Tracked',
        description: 'LOOKUP TO: Inventory Tracked ON SKUs'
      },
      'Invoiced Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ordered Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Parent PO': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'Quantity Ordered and Not Invoiced': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Quantity Received and Not Invoiced': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Received Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Remaining Quantity to Receive': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'SKU Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU Type',
        description: 'LOOKUP TO: SKU Type ON SKUs'
      },
      'Scheduled Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Est. Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'UOM': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Unit Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Payment Terms': {
    columns: {
      'Date Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Date for Discount Calculation': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Days for Calculation': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Discount Percentage': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Term': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
    }
  },

  'Product Catalog': {
    columns: {
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Product Code': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Product Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Purchase Orders': {
    columns: {
      'Created At Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Email Notification Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Email PO to Vendor': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'External ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Generate PO File': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Incoterms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Incoterms',
        lookupColumn: 'Incoterm',
        description: 'LOOKUP TO: Incoterm ON Incoterms'
      },
      'Issue Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Origin Address': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'PO Acknowledgement': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'PO Acknowledgement File': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
      'PO File': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
      'PO File Instructions': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'PO ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'PO Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Payment Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Remaining Line Items to Ship': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Requested Delivery By': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Ship From Address 1': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Ship From Address 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship From City': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Ship From Country (ISO)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'ISO Code',
        description: 'LOOKUP TO: ISO Code ON Countries'
      },
      'Ship From Country (Name)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'Country',
        description: 'LOOKUP TO: Country ON Countries'
      },
      'Ship From Postal Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship From State': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship To Address 1': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Ship To Address 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship To City': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Ship To Country (ISO)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'ISO Code',
        description: 'LOOKUP TO: ISO Code ON Countries'
      },
      'Ship To Country (Name)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Countries',
        lookupColumn: 'Country',
        description: 'LOOKUP TO: Country ON Countries'
      },
      'Ship To Full Address': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Ship To Location ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Location ID',
        description: 'LOOKUP TO: Location ID ON Locations'
      },
      'Ship To Postal Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship To State': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Total Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total IN Shipments for PO': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Ordered Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Quantity Scheduled to Ship': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Received Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Shipped Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Vendor Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Vendor Location ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Location ID',
        description: 'LOOKUP TO: Location ID ON Locations'
      },
      'Vendor Organization': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Parent Organization Name',
        description: 'LOOKUP TO: Parent Organization Name ON Locations'
      },
    }
  },

  'Purchasing Matrix': {
    columns: {
      'Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Date Created': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Description': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Expiration Date': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Is Active?': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'MOQ': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'SKU / Cost / Vendor / MOQ': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Vendor': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Primary Vendor',
        description: 'LOOKUP TO: Primary Vendor ON SKUs'
      },
    }
  },

  'Receiving Ticket Line Items': {
    columns: {
      'Adjustment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Manual Adjustments',
        lookupColumn: 'Adjustment ID',
        description: 'LOOKUP TO: Adjustment ID ON Manual Adjustments'
      },
      'Adjustment Unit Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Allocated Shipment Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Date': {
        type: 'DATE_TIME',
        required: true,
        description: 'REQUIRED - DATE_TIME'
      },
      'Expiration Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'IN Shipment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inbound Shipments',
        lookupColumn: 'IS ID',
        description: 'LOOKUP TO: IS ID ON Inbound Shipments'
      },
      'Lot': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory Lots',
        lookupColumn: 'Lot ID',
        description: 'LOOKUP TO: Lot ID ON Inventory Lots'
      },
      'PO Received Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'PO Unit Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Primary Reference ID': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Purchase Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'RT Line Items ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Received Quantity': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Receiving Ticket ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Receiving Tickets',
        lookupColumn: 'Receiving Ticket ID',
        description: 'LOOKUP TO: Receiving Ticket ID ON Receiving Tickets'
      },
      'Receiving Ticket Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Receiving Tickets',
        lookupColumn: 'Receiving Ticket Status',
        description: 'LOOKUP TO: Receiving Ticket Status ON Receiving Tickets'
      },
      'Reference Transaction': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Return ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Returns',
        lookupColumn: 'Return ID',
        description: 'LOOKUP TO: Return ID ON Returns'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Shipment Unit Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Manufactured Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Unit Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
      'WO Output Unit Cost [Deprecated]': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'WO Percentage Completed [Deprecated]': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'WO Quantity [Deprecated]': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'WO Unit Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Work Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'WO ID',
        description: 'LOOKUP TO: WO ID ON Work Orders'
      },
    }
  },

  'Receiving Tickets': {
    columns: {
      'Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Location ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Location ID',
        description: 'LOOKUP TO: Location ID ON Locations'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'PO#': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'RO#': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Returns',
        lookupColumn: 'Return ID',
        description: 'LOOKUP TO: Return ID ON Returns'
      },
      'Received Against PO Total Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Received Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Receiving Ticket ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Receiving Ticket Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Shipment ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inbound Shipments',
        lookupColumn: 'IS ID',
        description: 'LOOKUP TO: IS ID ON Inbound Shipments'
      },
      'Shipment Ref#': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inbound Shipments',
        lookupColumn: 'Inbound BOL #',
        description: 'LOOKUP TO: Inbound BOL # ON Inbound Shipments'
      },
      'Timestamp': {
        type: 'DATE_TIME',
        required: true,
        description: 'REQUIRED - DATE_TIME'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
      'Vendor ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Location ID',
        description: 'LOOKUP TO: Location ID ON Locations'
      },
      'Vendor Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'WO#': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'WO ID',
        description: 'LOOKUP TO: WO ID ON Work Orders'
      },
    }
  },

  'Return Line Items': {
    columns: {
      'Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Reason for Return': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Return ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Returns',
        lookupColumn: 'Return ID',
        description: 'LOOKUP TO: Return ID ON Returns'
      },
      'Returned Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
    }
  },

  'Returns': {
    columns: {
      'Creation Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Customer': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Customer',
        description: 'LOOKUP TO: Customer ON Sales Orders'
      },
      'Return ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Return Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'SO Customer Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Sales Orders'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
    }
  },

  'Roles': {
    columns: {
      'Department': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Departments',
        lookupColumn: 'Department Name',
        description: 'LOOKUP TO: Department Name ON Departments'
      },
      'Description': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Role ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Role Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'SKU Alias': {
    columns: {
      'Entity': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Organizations'
      },
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Internal SKU': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'REQUIRED - LOOKUP TO: SKU ON SKUs'
      },
      'Name Alias': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'SKU Alias': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Sales Channel': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Channels',
        lookupColumn: 'Channel Name',
        description: 'LOOKUP TO: Channel Name ON Sales Channels'
      },
      'Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKU Alias Types',
        lookupColumn: 'Label',
        description: 'LOOKUP TO: Label ON SKU Alias Types'
      },
      'UOM': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'UoM',
        description: 'LOOKUP TO: UoM ON SKUs'
      },
    }
  },

  'SKU Alias Types': {
    columns: {
      'Label': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'SKU Pack Units': {
    columns: {
      'Pack UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Pack UOM Code': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'UOM Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'SKU Types': {
    columns: {
      'Inventory Tracked?': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Label': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
    }
  },

  'SKUs': {
    columns: {
      'Allocate across Inventory ?': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Base Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Calculated Standard Unit Cost (BOM)': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Description': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Dimensions UoM': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Has BOM?': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Height': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Inventory Tracked': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKU Types',
        lookupColumn: 'Inventory Tracked?',
        description: 'LOOKUP TO: Inventory Tracked? ON SKU Types'
      },
      'Lead Time (Days)': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Length': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Parent Product Code': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Product Catalog',
        lookupColumn: 'Product Code',
        description: 'LOOKUP TO: Product Code ON Product Catalog'
      },
      'Parent Product ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Product Catalog',
        lookupColumn: 'ID',
        description: 'LOOKUP TO: ID ON Product Catalog'
      },
      'Primary Vendor': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Organizations'
      },
      'SKU': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'SKU Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKU Types',
        lookupColumn: 'Label',
        description: 'LOOKUP TO: Label ON SKU Types'
      },
      'Standard Unit Cost': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'TEST - Base Inventory SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory Keeping SKUs',
        lookupColumn: 'Ref SKU',
        description: 'LOOKUP TO: Ref SKU ON Inventory Keeping SKUs'
      },
      'UPC': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'UoM': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'UOM Conversions',
        lookupColumn: 'UOM Code',
        description: 'LOOKUP TO: UOM Code ON UOM Conversions'
      },
      'Version': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Weight': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Weight UoM': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Width': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Sale Price Matrix': {
    columns: {
      'Date Created': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Price': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Price Tier': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sale Price Tiers',
        lookupColumn: 'Price Tier Name',
        description: 'LOOKUP TO: Price Tier Name ON Sale Price Tiers'
      },
      'Product Code': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Parent Product Code',
        description: 'LOOKUP TO: Parent Product Code ON SKUs'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'SKU / Price / Tier': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Status': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'UOM': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'UoM',
        description: 'LOOKUP TO: UoM ON SKUs'
      },
    }
  },

  'Sale Price Tiers': {
    columns: {
      'Price Tier Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Sales Channels': {
    columns: {
      'Amazon Marketplace ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Amazon Seller ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Channel ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Channel Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Channel Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Shopify Store ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'Sales Order Line Items': {
    columns: {
      'Committed Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Cost of Goods Sold (Shipped)': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Cost of Goods Sold / Unit': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Customer': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Customer',
        description: 'LOOKUP TO: Customer ON Sales Orders'
      },
      'Description': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Discount': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Invoiced Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Invoiced Quantity UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Line Number': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Order Date': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Order Date',
        description: 'LOOKUP TO: Order Date ON Sales Orders'
      },
      'Ordered Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Ordered Quantity UOM': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'UoM',
        description: 'LOOKUP TO: UoM ON SKUs'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'SO Customer Order ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO Customer Order ID',
        description: 'LOOKUP TO: SO Customer Order ID ON Sales Orders'
      },
      'SO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO ID',
        description: 'LOOKUP TO: SO ID ON Sales Orders'
      },
      'Sales Channel': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Sales Channel',
        description: 'LOOKUP TO: Sales Channel ON Sales Orders'
      },
      'Sales Channel Description': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Sales Channel SKU': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Shipped Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Shipped Quantity UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping City': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Shipping City',
        description: 'LOOKUP TO: Shipping City ON Sales Orders'
      },
      'Shipping State': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Shipping Province',
        description: 'LOOKUP TO: Shipping Province ON Sales Orders'
      },
      'Shipping ZIP/Postal Code': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'Shipping Postal Code',
        description: 'LOOKUP TO: Shipping Postal Code ON Sales Orders'
      },
      'Subtotal Amount': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Tax': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Total Amount': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Unit Price': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Sales Orders': {
    columns: {
      'Amazon Order Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Billing City': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Country': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Postal Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Province': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Street Address': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing Street Address 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing/Invoice Email': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Billing/Invoice Email CC': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Contact Email': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Contact Phone': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Cost of Goods Sold': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Created At': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Currency': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Currencies',
        lookupColumn: 'Currency Code',
        description: 'LOOKUP TO: Currency Code ON Currencies'
      },
      'Customer': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Customer Discount Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Customer Discount Terms (Days)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Days for Calculation',
        description: 'LOOKUP TO: Days for Calculation ON Payment Terms'
      },
      'Customer Discount Terms (Percent)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Discount Percentage',
        description: 'LOOKUP TO: Discount Percentage ON Payment Terms'
      },
      'Customer Parent Organization': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Organizations'
      },
      'Customer Payment Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Customer Payment Terms (Days)': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Days for Calculation',
        description: 'LOOKUP TO: Days for Calculation ON Payment Terms'
      },
      'D2C Recipient Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'External Order URL': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Fulfill Request in Full': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Generate Customer Invoice': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Generate SO File': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Order Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Order Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Order Subtotal': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Primary Contact': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'SO Customer Order ID': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'SO File': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
      'SO ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Sales Channel': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Channels',
        lookupColumn: 'Channel Name',
        description: 'LOOKUP TO: Channel Name ON Sales Channels'
      },
      'Sales Channel Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Channels',
        lookupColumn: 'Channel Type',
        description: 'LOOKUP TO: Channel Type ON Sales Channels'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Shipping City': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Country': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Postal Code': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Province': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Street Address': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shipping Street Address 2': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shopify Channel': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Shopify Financial Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Shopify Order Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Shopify Storefront': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Tags': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Total Items Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Number of Fulfillments': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Total Number of OUT Shipments': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
    }
  },

  'Shipment Email Recipients': {
    columns: {
      'Email': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Full Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Contacts',
        lookupColumn: 'Full Name',
        description: 'LOOKUP TO: Full Name ON Contacts'
      },
      'Recipient Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'Transfer Line Items': {
    columns: {
      'Committed Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'In Transit Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Name': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Received Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'Scheduled Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Ship From Location',
        description: 'LOOKUP TO: Ship From Location ON Transfers'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Ship To Location',
        description: 'LOOKUP TO: Ship To Location ON Transfers'
      },
      'Shipped Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Transfer ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Transfers',
        lookupColumn: 'Transfer ID',
        description: 'LOOKUP TO: Transfer ID ON Transfers'
      },
      'Transferred Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Unit Cost': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
    }
  },

  'Transfers': {
    columns: {
      'Created At Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Created By': {
        type: 'USER',
        required: false,
        description: 'USER'
      },
      'Fulfill Request in Full': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Ship From Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Ship To Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Transfer ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Transfer Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
    }
  },

  'UOM Conversions': {
    columns: {
      'Base UOM': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Conversion Factor': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Decimal Places': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Is Active': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'UOM Code': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'UOM ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'UOM Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'UOM Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
    }
  },

  'Vendor Bill Helper Table': {
    columns: {
      'Created at': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Invoice': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Vendor Bills',
        lookupColumn: 'Vendor Bill ID',
        description: 'LOOKUP TO: Vendor Bill ID ON Vendor Bills'
      },
      'Invoice Date': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Vendor Bills',
        lookupColumn: 'Invoice Issue Date',
        description: 'LOOKUP TO: Invoice Issue Date ON Vendor Bills'
      },
      'PO': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'Qty': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'SKU': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Vendor Bills',
        lookupColumn: 'Status',
        description: 'LOOKUP TO: Status ON Vendor Bills'
      },
    }
  },

  'Vendor Bill Lines': {
    columns: {
      'Already Invoiced Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Description': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Formula Trigger Column': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Helper Table Ref ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Vendor Bill Helper Table',
        lookupColumn: 'ID',
        description: 'LOOKUP TO: ID ON Vendor Bill Helper Table'
      },
      'Invoice Quantity': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'PO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'Quantity Ordered and Not Invoiced': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Quantity Received and Not Invoiced': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'Three Way Match Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Total Amount': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Unit Price': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Vendor Bill': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Vendor Bills',
        lookupColumn: 'Vendor Bill ID',
        description: 'LOOKUP TO: Vendor Bill ID ON Vendor Bills'
      },
    }
  },

  'Vendor Bills': {
    columns: {
      'Amount Paid': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Approved By': {
        type: 'USER',
        required: false,
        description: 'USER'
      },
      'Approved Date': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Balance Remaining': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Billing Address': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Count of Invoice Lines': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Count of Matched Invoice Lines': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Created at Datetime': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Currency': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Currencies',
        lookupColumn: 'Currency Code',
        description: 'REQUIRED - LOOKUP TO: Currency Code ON Currencies'
      },
      'Date Paid': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Discount Amount': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Discount Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Discount Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Due Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Invoice Issue Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Invoice Number': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Net Balance Due': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'PO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'Payment Terms': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Payment Terms',
        lookupColumn: 'Term',
        description: 'LOOKUP TO: Term ON Payment Terms'
      },
      'Received Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Subtotal': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Tax Amount': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Three Way Match Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Total Amount': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Validate Invoice Match': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Vendor Bill File': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
      'Vendor Bill ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Vendor Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Vendor Org': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Parent Organization Name',
        description: 'LOOKUP TO: Parent Organization Name ON Locations'
      },
      'WO ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Work Orders',
        lookupColumn: 'WO ID',
        description: 'LOOKUP TO: WO ID ON Work Orders'
      },
    }
  },

  'Vendor Payment Applications': {
    columns: {
      'Application Date': {
        type: 'DATE',
        required: true,
        description: 'REQUIRED - DATE (YYYY-MM-DD)'
      },
      'Application Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Applied By': {
        type: 'USER',
        required: false,
        description: 'USER'
      },
      'Doss Bill ID': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Vendor Bills',
        lookupColumn: 'Vendor Bill ID',
        description: 'REQUIRED - LOOKUP TO: Vendor Bill ID ON Vendor Bills'
      },
      'Early Payment Discount': {
        type: 'NUMBER',
        required: false,
        description: 'NUMBER'
      },
      'Net Bill Application': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Paid Amount': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Payment': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Vendor Payments',
        lookupColumn: 'Payment Number',
        description: 'REQUIRED - LOOKUP TO: Payment Number ON Vendor Payments'
      },
      'Payment Currency': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Vendor Payments',
        lookupColumn: 'Currency',
        description: 'LOOKUP TO: Currency ON Vendor Payments'
      },
      'Payment Status': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Vendor Payments',
        lookupColumn: 'Status',
        description: 'LOOKUP TO: Status ON Vendor Payments'
      },
      'VPA ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Vendor Bill': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Vendor Bills',
        lookupColumn: 'Invoice Number',
        description: 'LOOKUP TO: Invoice Number ON Vendor Bills'
      },
    }
  },

  'Vendor Payments': {
    columns: {
      'Application Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Applied Amount (F)': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Approval Required': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Approved By': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Approved Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Bank Account': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Check Number': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Cleared Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Currency': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Currencies',
        lookupColumn: 'Currency Code',
        description: 'REQUIRED - LOOKUP TO: Currency Code ON Currencies'
      },
      'Internal Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Payment Amount': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Payment Batch': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Payment Date': {
        type: 'DATE',
        required: true,
        description: 'REQUIRED - DATE (YYYY-MM-DD)'
      },
      'Payment Memo': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Payment Method': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Payment Number': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Unapplied Amount (F)': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Vendor': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Organizations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Organizations'
      },
    }
  },

  'WMS Info': {
    columns: {
      'Facility ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'Inventory Source of Truth': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Name': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
    }
  },

  'WMS Out. Shipment Discrepancies': {
    columns: {
      'Fulfill Microservice': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Matched FR': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Fulfillment Requests',
        lookupColumn: 'FR ID',
        description: 'LOOKUP TO: FR ID ON Fulfillment Requests'
      },
      'Matched SO': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Sales Orders',
        lookupColumn: 'SO ID',
        description: 'LOOKUP TO: SO ID ON Sales Orders'
      },
      'Matched Shipment': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Outbound Shipments',
        lookupColumn: 'OUT Shipment ID',
        description: 'LOOKUP TO: OUT Shipment ID ON Outbound Shipments'
      },
      'Notification Received Date/Time': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Receiving Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Reported Out. Shipment ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Reported SO ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Sync Date/Time': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Sync Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Validate Data Completeness': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'WMS': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'WMS Reference ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'WMS Receiving Notification Staging Table': {
    columns: {
      'ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Matched PO': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Purchase Orders',
        lookupColumn: 'PO ID',
        description: 'LOOKUP TO: PO ID ON Purchase Orders'
      },
      'Matched Shipment': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inbound Shipments',
        lookupColumn: 'IS ID',
        description: 'LOOKUP TO: IS ID ON Inbound Shipments'
      },
      'Notification Received Date/Time': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Receiving Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Reported ASN ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Reported PO ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Reported Shipment ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Sync Date/Time': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Sync Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Validate Data Completeness': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'WMS': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'WMS Reference ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      '[SYS] Post Receiving Notification': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
    }
  },

  'WMS: Inv. Sync Discrepancies': {
    columns: {
      '3PL Sync Source': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'LOOKUP TO: Name ON Locations'
      },
      'Discrepancy ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'Discrepancy Type': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      'Matched Location': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory',
        lookupColumn: 'Location Name',
        description: 'LOOKUP TO: Location Name ON Inventory'
      },
      'Matched SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Inventory',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON Inventory'
      },
      'Reattempt Inventory Sync': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Resolution Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
      '[EXT] Synced Location Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      '[EXT] Synced SKU Name': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

  'WO Production History': {
    columns: {
      'Description': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'Description',
        description: 'LOOKUP TO: Description ON SKUs'
      },
      'Event Date': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'New Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Parent SKU': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'LOOKUP TO: SKU ON SKUs'
      },
      'Prior Quantity': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'Quantity Change': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'SKU': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU',
        description: 'REQUIRED - LOOKUP TO: SKU ON SKUs'
      },
      'SKU Type': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'SKUs',
        lookupColumn: 'SKU Type',
        description: 'LOOKUP TO: SKU Type ON SKUs'
      },
      'Transaction Value': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Type': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'UOM': {
        type: 'STRING',
        required: true,
        description: 'REQUIRED - TEXT'
      },
      'Unit Cost': {
        type: 'NUMBER',
        required: true,
        description: 'REQUIRED - NUMBER'
      },
      'WO ID': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Work Orders',
        lookupColumn: 'WO ID',
        description: 'REQUIRED - LOOKUP TO: WO ID ON Work Orders'
      },
      'WO Production History ID': {
        type: 'ID',
        required: false,
        description: 'ID'
      },
      'WO Status': {
        type: 'ENUM',
        required: false,
        description: 'ENUM (options to be loaded)'
      },
    }
  },

  'WO Status States': {
    columns: {
      'Current Status': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Error Message': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Initial State': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Permissible Future Status(es)': {
        type: 'ARRAY',
        required: false,
        description: 'ARRAY'
      },
      'Permissible Prior Status(es)': {
        type: 'ARRAY',
        required: false,
        description: 'ARRAY'
      },
      'Terminal State': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
    }
  },

  'Work Orders': {
    columns: {
      'Actual Completion Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Actual Completion Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Actual Start Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Completed At': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'Completed Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Currency': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Currencies',
        lookupColumn: 'Currency Code',
        description: 'REQUIRED - LOOKUP TO: Currency Code ON Currencies'
      },
      'Estimated Total Cost': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'External ID': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Generate WO File': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Internal Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Inventory Check Ready': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Linked RT': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Receiving Tickets',
        lookupColumn: 'Receiving Ticket ID',
        description: 'LOOKUP TO: Receiving Ticket ID ON Receiving Tickets'
      },
      'Manufacturer': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Parent Organization Name',
        description: 'LOOKUP TO: Parent Organization Name ON Locations'
      },
      'Manufacturer Notes': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'Production Location': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'Locations',
        lookupColumn: 'Name',
        description: 'REQUIRED - LOOKUP TO: Name ON Locations'
      },
      'Production Location ID': {
        type: 'LOOKUP',
        required: false,
        lookupTable: 'Locations',
        lookupColumn: 'Location ID',
        description: 'LOOKUP TO: Location ID ON Locations'
      },
      'Reference Files': {
        type: 'ARRAY',
        required: false,
        description: 'ARRAY'
      },
      'Release Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Scheduled Completion Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Scheduled Start Date': {
        type: 'DATE',
        required: false,
        description: 'DATE (YYYY-MM-DD)'
      },
      'Scrapped Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'Send Email': {
        type: 'BOOLEAN',
        required: true,
        description: 'REQUIRED - TRUE/FALSE'
      },
      'Status': {
        type: 'LOOKUP',
        required: true,
        lookupTable: 'WO Status States',
        lookupColumn: 'Current Status',
        description: 'REQUIRED - LOOKUP TO: Current Status ON WO Status States'
      },
      'Sufficient Inventory to Build': {
        type: 'ENUM',
        required: true,
        description: 'REQUIRED - ENUM (options to be loaded)'
      },
      'Target Quantity': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'WO Contact': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
      'WO File': {
        type: 'FILE_URL',
        required: false,
        description: 'FILE_URL'
      },
      'WO File Generated At': {
        type: 'DATE_TIME',
        required: false,
        description: 'DATE_TIME'
      },
      'WO ID': {
        type: 'ID',
        required: true,
        description: 'REQUIRED - ID'
      },
      'WO Inventory Check': {
        type: 'FORMULA',
        required: false,
        description: 'FORMULA'
      },
      'WO Phone': {
        type: 'STRING',
        required: false,
        description: 'TEXT'
      },
    }
  },

};

const DEPENDENCIES = {
  'Additional Contact Info': ['Contacts'],
  'Bill of Materials': ['SKUs'],
  'Consumption Line Items': ['Fulfillment Requests', 'Inventory Lots', 'Locations', 'Manual Adjustments', 'Outbound Shipments', 'SKUs', 'Sales Orders', 'Transfers', 'Work Orders'],
  'Consumption Line Items by Item Group': ['Consumption Line Items', 'Inventory Lots'],
  'Contacts': ['Locations', 'Organizations'],
  'Corporate Address Information': ['Organizations'],
  'Countries': ['Currencies'],
  'Customer Invoice Line Items': ['Customer Invoices', 'Inventory Lots', 'SKUs', 'Sales Orders'],
  'Customer Invoices': ['Currencies', 'Fulfillment Requests', 'Locations', 'Organizations', 'Outbound Shipments', 'Payment Terms', 'Sales Orders'],
  'Customer Payment Allocations': ['Customer Invoices', 'Customer Payments'],
  'Customer Payments': ['Currencies', 'Locations', 'Organizations'],
  'Employee Directory': ['Departments', 'Roles'],
  'FR Line Items': ['Fulfillment Requests', 'Inventory Lots', 'SKUs'],
  'Fulfillment Requests': ['Locations', 'Sales Orders', 'Transfers'],
  'Inbound Shipments': ['Countries', 'Locations', 'Purchase Orders', 'Returns', 'Transfers'],
  'Inbound Shipments: Line Items': ['Inbound Shipments', 'Purchase Orders', 'SKUs', 'Transfers'],
  'Input Line Items': ['Inventory Lots', 'Locations', 'SKUs', 'Work Orders'],
  'Installment Schedule': ['Payment Terms'],
  'Inventory': ['Locations', 'SKUs'],
  'Inventory Keeping SKUs': ['SKUs'],
  'Inventory Ledger': ['Fulfillment Requests', 'Inbound Shipments', 'Inventory', 'Inventory Lots', 'Locations', 'Manual Adjustments', 'Outbound Shipments', 'Purchase Orders', 'Receiving Tickets', 'Returns', 'SKUs', 'Sales Orders', 'Transfers', 'Work Orders'],
  'Inventory Lots': ['Inventory', 'Locations', 'Purchase Orders', 'Receiving Tickets', 'Returns', 'SKUs', 'Transfers', 'Work Orders'],
  'Invoice Email Recipients': ['Contacts', 'Customer Invoices'],
  'Line Items - WMS Receiving Notification Staging Table': ['SKUs', 'WMS Receiving Notification Staging Table'],
  'Locations': ['Contacts', 'Countries', 'Currencies', 'Incoterms', 'Organizations', 'Payment Terms', 'Sale Price Tiers', 'Sales Channels', 'WMS Info'],
  'Manual Adjustments': ['Locations', 'SKUs'],
  'Organization Bank Routing Info': ['Organizations'],
  'Organizations': ['Countries', 'Currencies', 'Incoterms', 'Payment Terms', 'Sale Price Tiers', 'Sales Channels'],
  'Outbound Shipment Line Items': ['Outbound Shipments', 'SKUs'],
  'Outbound Shipments': ['Fulfillment Requests', 'Incoterms', 'Locations', 'Sales Orders', 'Transfers'],
  'Output Line Items': ['Inventory Lots', 'Locations', 'SKUs', 'Work Orders'],
  'PO Email Recipients': ['Contacts', 'Purchase Orders'],
  'PO Line Items': ['Purchase Orders', 'SKUs'],
  'Purchase Orders': ['Countries', 'Incoterms', 'Locations', 'Payment Terms'],
  'Purchasing Matrix': ['SKUs'],
  'Receiving Ticket Line Items': ['Inbound Shipments', 'Inventory Lots', 'Locations', 'Manual Adjustments', 'Purchase Orders', 'Receiving Tickets', 'Returns', 'SKUs', 'Transfers', 'Work Orders'],
  'Receiving Tickets': ['Inbound Shipments', 'Locations', 'Purchase Orders', 'Returns', 'Transfers', 'Work Orders'],
  'Return Line Items': ['Returns', 'SKUs'],
  'Returns': ['Locations', 'Sales Orders'],
  'Roles': ['Departments'],
  'SKU Alias': ['Organizations', 'SKU Alias Types', 'SKUs', 'Sales Channels'],
  'SKUs': ['Inventory Keeping SKUs', 'Organizations', 'Product Catalog', 'SKU Types', 'UOM Conversions'],
  'Sale Price Matrix': ['SKUs', 'Sale Price Tiers'],
  'Sales Order Line Items': ['Locations', 'SKUs', 'Sales Orders'],
  'Sales Orders': ['Currencies', 'Locations', 'Organizations', 'Payment Terms', 'Sales Channels'],
  'Shipment Email Recipients': ['Contacts', 'Outbound Shipments'],
  'Transfer Line Items': ['SKUs', 'Transfers'],
  'Transfers': ['Locations'],
  'Vendor Bill Helper Table': ['Purchase Orders', 'Vendor Bills'],
  'Vendor Bill Lines': ['Purchase Orders', 'SKUs', 'Vendor Bill Helper Table', 'Vendor Bills'],
  'Vendor Bills': ['Currencies', 'Locations', 'Payment Terms', 'Purchase Orders', 'Work Orders'],
  'Vendor Payment Applications': ['Vendor Bills', 'Vendor Payments'],
  'Vendor Payments': ['Currencies', 'Organizations'],
  'WMS Out. Shipment Discrepancies': ['Fulfillment Requests', 'Locations', 'Outbound Shipments', 'Sales Orders'],
  'WMS Receiving Notification Staging Table': ['Inbound Shipments', 'Locations', 'Purchase Orders'],
  'WMS: Inv. Sync Discrepancies': ['Inventory', 'Locations'],
  'WO Production History': ['SKUs', 'Work Orders'],
  'Work Orders': ['Currencies', 'Locations', 'Receiving Tickets', 'WO Status States'],
};

const PARENT_CHILD_RELATIONSHIPS = {
  'Additional Contact Info': 'Contacts',
  'Bill of Materials': 'SKUs',
  'Consumption Line Items by Item Group': 'Consumption Line Items',
  'Customer Invoice Line Items': 'Customer Invoices',
  'FR Line Items': 'Fulfillment Requests',
  'Inbound Shipments: Line Items': 'Inbound Shipments',
  'Input Line Items': 'Work Orders',
  'Installment Schedule': 'Payment Terms',
  'Invoice Email Recipients': 'Customer Invoices',
  'Line Items - WMS Receiving Notification Staging Table': 'WMS Receiving Notification Staging Table',
  'Outbound Shipment Line Items': 'Outbound Shipments',
  'Output Line Items': 'Work Orders',
  'PO Email Recipients': 'Purchase Orders',
  'PO Line Items': 'Purchase Orders',
  'Return Line Items': 'Returns',
  'Sales Order Line Items': 'Sales Orders',
  'Shipment Email Recipients': 'Outbound Shipments',
  'Transfer Line Items': 'Transfers',
  'Vendor Bill Lines': 'Vendor Bills',
};

const METADATA = {
  organizationName: 'Bootloader v1.0.2',
  generatedDate: '2025-10-25 10:39:06',
  tableCount: 78,
  columnCount: 1114,
  version: '1.0.0'
};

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
    generateUploadOrderSheet();
    highlightErrorCells(errors);

    // Show results dialog
    if (errors.length === 0) {
      ui.alert(
        '✅ Validation Passed!',
        'All data is valid. See "Upload Order" tab for upload sequence.',
        ui.ButtonSet.OK
      );
    } else {
      ui.alert(
        `⚠️ Validation Failed`,
        `Found ${errors.length} error(s). See "Validation Errors" tab for details.`,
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

  // Get data (skip row 1=headers, row 2=type hints if present)
  const lastRow = sheet.getLastRow();
  if (lastRow <= 1) {
    // No data rows, not an error
    return errors;
  }

  // Detect if row 2 is type hints
  const startRow = hasTypeHintRow(sheet, headers) ? 3 : 2;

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
 * Check for type hint row in row 2
 */
function hasTypeHintRow(sheet, headers) {
  if (sheet.getLastRow() < 2) {
    return false;
  }

  const row2 = sheet.getRange(2, 1, 1, headers.length).getValues()[0];

  // Check if row 2 contains type hint patterns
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

  for (let value of row2) {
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

    // Detect if row 2 is type hints
    const startRow = hasTypeHintRow(sheet, headers) ? 3 : 2;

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
 * Write errors to Validation Errors sheet
 */
function writeErrorsToSheet(errors) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  let sheet = ss.getSheetByName('Validation Errors');

  if (!sheet) {
    sheet = ss.insertSheet('Validation Errors');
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

  // First, clear all highlighting
  for (const tableName in SCHEMA) {
    const sheet = ss.getSheetByName(tableName);
    if (sheet) {
      const lastRow = sheet.getLastRow();
      const lastCol = sheet.getLastColumn();
      if (lastRow > 0 && lastCol > 0) {
        sheet.getRange(1, 1, lastRow, lastCol).setBackground(null);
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
// CUSTOM MENU
// ============================================================================

/**
 * Create custom menu on open
 */
function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('🔍 DOSS Migration')
    .addItem('Validate All Data', 'validateAllTables')
    .addSeparator()
    .addItem('Clear Error Highlighting', 'clearHighlighting')
    .addItem('Clear Validation Errors', 'clearValidationErrors')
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
    if (sheet) {
      const lastRow = sheet.getLastRow();
      const lastCol = sheet.getLastColumn();
      if (lastRow > 0 && lastCol > 0) {
        sheet.getRange(1, 1, lastRow, lastCol).setBackground(null);
      }
    }
  }

  SpreadsheetApp.getUi().alert('✅ Error highlighting cleared');
}

/**
 * Clear validation errors sheet
 */
function clearValidationErrors() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName('Validation Errors');

  if (sheet) {
    sheet.clear();
  }

  SpreadsheetApp.getUi().alert('✅ Validation errors cleared');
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
✅ Click "Validate All Data" in menu
📊 Review errors in "Validation Errors" tab
📤 Follow "Upload Order" tab for dependencies

For support, contact DOSS team.`;

  ui.alert('DOSS Migration Validator', message, ui.ButtonSet.OK);
}
