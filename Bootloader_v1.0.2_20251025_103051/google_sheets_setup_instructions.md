# Google Sheets Validator - Setup Instructions

**Generated for**: Bootloader v1.0.2
**Generated on**: 2025-10-25 10:54:42
**Tables**: 18

## Quick Start

### 1. Create Google Sheet

1. Go to [sheets.google.com](https://sheets.google.com)
2. Create a new blank spreadsheet
3. Name it: **DOSS Migration - Bootloader v1.0.2**

### 2. Add Apps Script

1. In the sheet, click **Extensions → Apps Script**
2. Delete any existing code in the editor
3. Open `google_sheets_validator.gs` from this directory
4. Copy the **entire** contents
5. Paste into the Apps Script editor
6. Click **Save** (disk icon in toolbar)
7. Close the Apps Script tab

### 3. Create Table Tabs

Create a new sheet (tab) for each of these 18 tables:

1. **Contacts** - 13 columns
2. **Countries** - 17 columns
3. **Currencies** - 6 columns
4. **Incoterms** - 5 columns
5. **Inventory** - 27 columns
6. **Inventory Keeping SKUs** - 2 columns
7. **Locations** - 47 columns
8. **Organizations** - 31 columns
9. **Payment Terms** - 7 columns
10. **Product Catalog** - 3 columns
11. **Purchase Orders** - 43 columns
12. **SKU Types** - 2 columns
13. **SKUs** - 25 columns
14. **Sale Price Tiers** - 1 columns
15. **Sales Channels** - 6 columns
16. **Sales Orders** - 50 columns
17. **UOM Conversions** - 8 columns
18. **WMS Info** - 4 columns


**For each tab:**

1. Right-click tab → **Rename**
2. Enter the exact table name (case-sensitive!)
3. In row 1, add column headers (see Column Headers section below)
4. Optionally, add type hints in row 2 (will be grayed out)
5. Start entering data in row 3

### 4. Create System Tabs

Create two additional tabs for validation output:

- **Validation Errors** - Will be populated by script with error details
- **Upload Order** - Will show dependency-based upload sequence

### 5. Run Validator

1. Refresh the page (Cmd+R / Ctrl+R) or close and reopen
2. You should see a new menu: **🔍 DOSS Migration**
3. Add your migration data to the table tabs
4. Click **🔍 DOSS Migration → Validate All Data**
5. Review errors in the "Validation Errors" tab
6. Fix errors and validate again
7. When validation passes, follow "Upload Order" tab

## Column Headers by Table

Copy these exact column names for each table:


### Contacts

```
Contact ID	Email	First Name	Full Name	Last Name	Location(s)	Middle Name	Notes	Organization	Phone	Role	Status	Title
```

### Countries

```
Address Format	Business Hours	Country	Country Calling Code	Currency Code	Currency Symbol	Date Format	Default for Organization	ISO 3 Code	ISO Code	Language	Phone Number Format	Postal Code Format	Status	Tax ID Format	Time Zone	Week Start Day
```

### Currencies

```
Currency Code	Currency ID	Currency Name	Default for Org	Status	Symbol
```

### Incoterms

```
Description	Incoterm	Shipment Modes	Status	Transfer of Risk
```

### Inventory

```
Average Unit Cost at Location	Committed	In Transit	Inventory ID	Inventory SOT	Last Adjusted	Last Updated	Location ID	Location Name	Name	On Hand - Formula	On Hand Flag	SKU	Scheduled	Total Inventory Value	True Available	True On Hand	Type	UOM	UPC	WIP	WMS	WMS Facility ID	[C] Available	[C] On Hand	[R] Available	[R] On Hand
```

### Inventory Keeping SKUs

```
ID	Ref SKU
```

### Locations

```
Billing Address (Full)	Billing Address 1	Billing Address 2	Billing Attention	Billing City	Billing Country	Billing Country (ISO)	Billing Postal Code	Billing State/Province	Channel Name	Channel Type	Default Billing Contact(s)	Default Currency	Default Discount Terms	Default Freight Terms	Default Logistic(s) Contacts	Default Payment Method	Default Payment Terms	Default Procurement Contact(s)	Default Sales Contact(s)	Default Shipping/Handling Instructions	Discount Terms (Days)	Discount Terms (Percent)	Inventory Source of Truth	Is Inventory Location	Location ID	Name	Notes	Parent Organization ID	Parent Organization Name	Parent Organization Type	Payment Terms (Days)	Price Tier	Procurement Email(s)	Shipping Address (Full)	Shipping Address 1	Shipping Address 2	Shipping Attention	Shipping City	Shipping Country	Shipping Country (ISO)	Shipping Postal Code	Shipping State/Province	Status	WMS Facility ID	WMS ID	WMS Name
```

### Organizations

```
Billing Address 1	Billing Address 2	Billing City	Billing Country	Billing Country (ISO Code)	Billing Post Code	Billing State/Province	Billing: ATTN	Channel Name	Channel Type	Created At	Created By	Currency	Default Freight/Incoterms	Default Payment Method	Discount Terms	Discount Terms (Days)	Discount Terms (Percent)	Legal Name	Name	Notes	Org Code	Organization ID	Payment Terms	Payment Terms (Days)	Price Tier	Status	Tax ID	Taxable	Type	Website
```

### Payment Terms

```
Date Type	Date for Discount Calculation	Days for Calculation	Discount Percentage	Status	Term	Type
```

### Product Catalog

```
ID	Product Code	Product Name
```

### Purchase Orders

```
Created At Date	Email Notification Date	Email PO to Vendor	External ID	Generate PO File	Incoterms	Issue Date	Origin Address	PO Acknowledgement	PO Acknowledgement File	PO File	PO File Instructions	PO ID	PO Status	Payment Terms	Remaining Line Items to Ship	Requested Delivery By	Ship From Address 1	Ship From Address 2	Ship From City	Ship From Country (ISO)	Ship From Country (Name)	Ship From Postal Code	Ship From State	Ship To Address 1	Ship To Address 2	Ship To City	Ship To Country (ISO)	Ship To Country (Name)	Ship To Full Address	Ship To Location	Ship To Location ID	Ship To Postal Code	Ship To State	Total Cost	Total IN Shipments for PO	Total Ordered Quantity	Total Quantity Scheduled to Ship	Total Received Quantity	Total Shipped Quantity	Vendor Location	Vendor Location ID	Vendor Organization
```

### SKU Types

```
Inventory Tracked?	Label
```

### SKUs

```
Allocate across Inventory ?	Base Quantity	Calculated Standard Unit Cost (BOM)	Description	Dimensions UoM	Has BOM?	Height	ID	Inventory Tracked	Lead Time (Days)	Length	Parent Product Code	Parent Product ID	Primary Vendor	SKU	SKU Type	Standard Unit Cost	Status	TEST - Base Inventory SKU	UPC	UoM	Version	Weight	Weight UoM	Width
```

### Sale Price Tiers

```
Price Tier Name
```

### Sales Channels

```
Amazon Marketplace ID	Amazon Seller ID	Channel ID	Channel Name	Channel Type	Shopify Store ID
```

### Sales Orders

```
Amazon Order Status	Billing City	Billing Country	Billing Postal Code	Billing Province	Billing Street Address	Billing Street Address 2	Billing/Invoice Email	Billing/Invoice Email CC	Contact Email	Contact Phone	Cost of Goods Sold	Created At	Currency	Customer	Customer Discount Terms	Customer Discount Terms (Days)	Customer Discount Terms (Percent)	Customer Parent Organization	Customer Payment Terms	Customer Payment Terms (Days)	D2C Recipient Name	External Order URL	Fulfill Request in Full	Generate Customer Invoice	Generate SO File	Order Date	Order Status	Order Subtotal	Primary Contact	SO Customer Order ID	SO File	SO ID	Sales Channel	Sales Channel Type	Ship From Location	Shipping City	Shipping Country	Shipping Postal Code	Shipping Province	Shipping Street Address	Shipping Street Address 2	Shopify Channel	Shopify Financial Status	Shopify Order Status	Shopify Storefront	Tags	Total Items Quantity	Total Number of Fulfillments	Total Number of OUT Shipments
```

### UOM Conversions

```
Base UOM	Conversion Factor	Decimal Places	Is Active	UOM Code	UOM ID	UOM Name	UOM Type
```

### WMS Info

```
Facility ID	ID	Inventory Source of Truth	Name
```


## Upload Order

When validation passes, upload tables in this order:

1. **Currencies**
2. **Countries** (depends on: Currencies)
3. **Incoterms**
4. **Payment Terms**
5. **Product Catalog**
6. **SKU Types**
7. **Sale Price Tiers**
8. **Sales Channels**
9. **Organizations** (depends on: Countries, Currencies, Incoterms, Payment Terms, Sale Price Tiers, Sales Channels)
10. **UOM Conversions**
11. **WMS Info**
12. **Contacts** (depends on: Locations, Organizations)
13. **Inventory** (depends on: Locations, SKUs)
14. **Inventory Keeping SKUs** (depends on: SKUs)
15. **Locations** (depends on: Contacts, Countries, Currencies, Incoterms, Organizations, Payment Terms, Sale Price Tiers, Sales Channels, WMS Info)
16. **Purchase Orders** (depends on: Countries, Incoterms, Locations, Payment Terms)
17. **SKUs** (depends on: Inventory Keeping SKUs, Organizations, Product Catalog, SKU Types, UOM Conversions)
18. **Sales Orders** (depends on: Currencies, Locations, Organizations, Payment Terms, Sales Channels)


## Validation Rules

The validator checks:

- ✅ **Required fields** - Non-empty values in required columns
- ✅ **Enum values** - Values must be in allowed options
- ✅ **Lookup references** - Values must exist in referenced table
- ✅ **Email format** - Valid email address pattern
- ✅ **URL format** - Valid URL with http/https
- ✅ **Number format** - Numeric values only
- ✅ **Schema match** - All required columns present

## Troubleshooting

### Menu doesn't appear

- **Solution 1**: Refresh the page (Cmd+R / Ctrl+R)
- **Solution 2**: Close and reopen the sheet
- **Solution 3**: In Apps Script, click **Run → onOpen**

### "Sheet not found" error

- **Problem**: Tab name doesn't match table name exactly
- **Solution**: Rename tab to match exactly (case-sensitive)
- **Check**: Compare tab name character-by-character with table list above

### Validation takes a long time

- **Cause**: Large dataset (1000+ rows)
- **Solution 1**: Reduce data set size and validate in batches
- **Solution 2**: Validate tables individually (comment out tables in SCHEMA)
- **Note**: Google Apps Script has 6-minute execution timeout

### "Column not found" error

- **Problem**: Column header doesn't match schema
- **Solution**: Copy exact column names from "Column Headers" section above
- **Check**: Look for extra spaces, typos, or wrong capitalization

### Lookup validation fails

- **Problem**: Referenced value doesn't exist in lookup table
- **Solution 1**: Add the missing value to the lookup table first
- **Solution 2**: Check for typos or extra spaces in the value
- **Note**: Lookup validation is case-insensitive

## Tips

- 📋 **Use formulas**: Google Sheets formulas work in data cells
- 🔄 **Version control**: Google Sheets automatically saves version history
- 👥 **Collaboration**: Share the sheet with team members for collaborative editing
- 📥 **Import data**: Use File → Import to load existing CSV files
- 📊 **Filters**: Use Data → Create a filter for easier data management
- 🎨 **Formatting**: Conditional formatting can highlight important rows

## Data Model Source

This validator was generated from:

**Data Model Directory**: `{data_model_dir.name}`

To regenerate with different tables:

```bash
python google_sheets_validator/generate_validator.py \
    {data_model_dir} \
    --tables "Table1" "Table2" "Table3"
```

Or create a file `tables_to_include.txt` with table names (one per line):

```bash
python google_sheets_validator/generate_validator.py \
    {data_model_dir} \
    --tables-file tables_to_include.txt
```

## Support

For questions or issues:

1. Check the troubleshooting section above
2. Review the PROJECT_PLAN.md in the generator directory
3. Contact DOSS team for assistance

---

**Note**: This validator runs entirely in your browser. No data is sent to external servers during validation.
