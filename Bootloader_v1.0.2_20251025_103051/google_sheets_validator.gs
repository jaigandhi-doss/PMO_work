/**
 * DOSS Migration Validator - Google Apps Script
 *
 * Auto-generated validator for: Bootloader v1.0.2
 * Generated on: 2025-10-25 11:23:02
 * Version: 1.0.0
 *
 * This script validates migration data against a hardcoded DOSS schema.
 * No external API calls required - runs entirely in your browser.
 */

// ============================================================================
// SCHEMA DEFINITION (Auto-generated)
// ============================================================================

const SCHEMA = {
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

};

const DEPENDENCIES = {
  'Contacts': ['Locations', 'Organizations'],
  'Countries': ['Currencies'],
  'Inventory': ['Locations', 'SKUs'],
  'Inventory Keeping SKUs': ['SKUs'],
  'Locations': ['Contacts', 'Countries', 'Currencies', 'Incoterms', 'Organizations', 'Payment Terms', 'Sale Price Tiers', 'Sales Channels', 'WMS Info'],
  'Organizations': ['Countries', 'Currencies', 'Incoterms', 'Payment Terms', 'Sale Price Tiers', 'Sales Channels'],
  'Purchase Orders': ['Countries', 'Incoterms', 'Locations', 'Payment Terms'],
  'SKUs': ['Inventory Keeping SKUs', 'Organizations', 'Product Catalog', 'SKU Types', 'UOM Conversions'],
  'Sales Orders': ['Currencies', 'Locations', 'Organizations', 'Payment Terms', 'Sales Channels'],
};

const PARENT_CHILD_RELATIONSHIPS = {
};

const METADATA = {
  organizationName: 'Bootloader v1.0.2',
  generatedDate: '2025-10-25 11:23:02',
  tableCount: 18,
  columnCount: 297,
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
// AUTO-SETUP
// ============================================================================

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
      const columns = Object.keys(tableSchema.columns);

      // Row 1: Headers
      const headers = columns;
      if (headers.length > 0) {
        sheet.getRange(1, 1, 1, headers.length)
          .setValues([headers])
          .setFontWeight('bold')
          .setBackground('#f3f3f3')
          .setHorizontalAlignment('center');
      }

      // Row 2: Type hints
      const typeHints = columns.map(colName => {
        const colSchema = tableSchema.columns[colName];
        return colSchema.description || colSchema.type;
      });

      if (typeHints.length > 0) {
        sheet.getRange(2, 1, 1, typeHints.length)
          .setValues([typeHints])
          .setFontColor('#666666')
          .setFontStyle('italic')
          .setBackground('#f9f9f9')
          .setWrap(true);

        // Protect type hint row (users can still edit, but with warning)
        const protection = sheet.getRange(2, 1, 1, typeHints.length).protect();
        protection.setDescription('Type hint row - for reference only');
        protection.setWarningOnly(true);
      }

      // Row 3: Empty data row (for reference)
      if (headers.length > 0) {
        const emptyRow = new Array(headers.length).fill('');
        sheet.getRange(3, 1, 1, headers.length).setValues([emptyRow]);
      }

      // Auto-resize columns
      for (let i = 1; i <= headers.length; i++) {
        sheet.autoResizeColumn(i);
        // Set max width to 300px
        if (sheet.getColumnWidth(i) > 300) {
          sheet.setColumnWidth(i, 300);
        }
      }

      // Freeze header row
      sheet.setFrozenRows(1);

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
      '1. Enter data in the table tabs (starting in row 3)\n' +
      '2. Click "Validate All Data" when ready',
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
// CUSTOM MENU
// ============================================================================

/**
 * Create custom menu on open
 */
function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('🔍 DOSS Migration')
    .addItem('🔧 Setup Tables', 'setupAllTables')
    .addSeparator()
    .addItem('✅ Validate All Data', 'validateAllTables')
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
✅ Click "Validate All Data" in menu
📊 Review errors in "Validation Issues" tab
📤 Follow "Upload Order" tab for dependencies

For support, contact DOSS team.`;

  ui.alert('DOSS Migration Validator', message, ui.ButtonSet.OK);
}
