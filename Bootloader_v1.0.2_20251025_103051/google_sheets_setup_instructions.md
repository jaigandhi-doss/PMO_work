# Google Sheets Validator - Setup Instructions

**Generated for**: Bootloader v1.0.2
**Generated on**: 2025-10-25 12:25:59
**Tables**: 78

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

Create a new sheet (tab) for each of these 78 tables:

1. **Additional Contact Info** (child of Contacts) - 2 columns
2. **Bill of Materials** (child of SKUs) - 10 columns
3. **COGS Systems** - 1 columns
4. **Consumption Line Items** - 26 columns
5. **Consumption Line Items by Item Group** (child of Consumption Line Items) - 15 columns
6. **Contacts** - 13 columns
7. **Corporate Address Information** - 11 columns
8. **Countries** - 17 columns
9. **Currencies** - 6 columns
10. **Customer Invoice Line Items** (child of Customer Invoices) - 13 columns
11. **Customer Invoices** - 35 columns
12. **Customer Payment Allocations** - 12 columns
13. **Customer Payments** - 16 columns
14. **Departments** - 4 columns
15. **DossARP Bulk Automations** - 8 columns
16. **Email Outbox** - 16 columns
17. **Email Send From Settings** - 9 columns
18. **Employee Directory** - 17 columns
19. **FR Line Items** (child of Fulfillment Requests) - 18 columns
20. **Fiscal Calendar** - 7 columns
21. **Fulfillment Requests** - 17 columns
22. **Inbound Shipments** - 36 columns
23. **Inbound Shipments: Line Items** (child of Inbound Shipments) - 19 columns
24. **Incoterms** - 5 columns
25. **Input Line Items** (child of Work Orders) - 32 columns
26. **Installment Schedule** (child of Payment Terms) - 4 columns
27. **Inventory** - 27 columns
28. **Inventory Keeping SKUs** - 2 columns
29. **Inventory Ledger** - 23 columns
30. **Inventory Lots** - 23 columns
31. **Invoice Email Recipients** (child of Customer Invoices) - 3 columns
32. **Line Items - WMS Receiving Notification Staging Table** (child of WMS Receiving Notification Staging Table) - 7 columns
33. **Locations** - 47 columns
34. **Manual Adjustments** - 9 columns
35. **Org Assets** - 3 columns
36. **Organization Bank Routing Info** - 7 columns
37. **Organization Types** - 1 columns
38. **Organizations** - 31 columns
39. **Outbound Shipment Line Items** (child of Outbound Shipments) - 18 columns
40. **Outbound Shipments** - 31 columns
41. **Output Line Items** (child of Work Orders) - 29 columns
42. **PO Email Recipients** (child of Purchase Orders) - 3 columns
43. **PO Line Items** (child of Purchase Orders) - 18 columns
44. **Payment Terms** - 7 columns
45. **Product Catalog** - 3 columns
46. **Purchase Orders** - 43 columns
47. **Purchasing Matrix** - 10 columns
48. **Receiving Ticket Line Items** - 28 columns
49. **Receiving Tickets** - 16 columns
50. **Return Line Items** (child of Returns) - 5 columns
51. **Returns** - 6 columns
52. **Roles** - 4 columns
53. **SKU Alias** - 8 columns
54. **SKU Alias Types** - 1 columns
55. **SKU Pack Units** - 3 columns
56. **SKU Types** - 2 columns
57. **SKUs** - 25 columns
58. **Sale Price Matrix** - 10 columns
59. **Sale Price Tiers** - 1 columns
60. **Sales Channels** - 6 columns
61. **Sales Order Line Items** (child of Sales Orders) - 28 columns
62. **Sales Orders** - 50 columns
63. **Shipment Email Recipients** (child of Outbound Shipments) - 3 columns
64. **Transfer Line Items** (child of Transfers) - 12 columns
65. **Transfers** - 7 columns
66. **UOM Conversions** - 8 columns
67. **Vendor Bill Helper Table** - 8 columns
68. **Vendor Bill Lines** (child of Vendor Bills) - 13 columns
69. **Vendor Bills** - 31 columns
70. **Vendor Payment Applications** - 12 columns
71. **Vendor Payments** - 19 columns
72. **WMS Info** - 4 columns
73. **WMS Out. Shipment Discrepancies** - 14 columns
74. **WMS Receiving Notification Staging Table** - 14 columns
75. **WMS: Inv. Sync Discrepancies** - 9 columns
76. **WO Production History** - 16 columns
77. **WO Status States** - 6 columns
78. **Work Orders** - 31 columns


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


### Additional Contact Info

```
Contact	Type
```

### Bill of Materials

```
Line Total - Standard	Name	Parent SKU	Quantity	SKU	Standard Cost	Stock Keeping Unit Qty	Stock Units / Component	Type	UOM
```

### COGS Systems

```
Systems
```

### Consumption Line Items

```
Adjustment ID	Consumed Quantity	Consumption ID	Consumption Unit Cost	Date	Description	Fulfillment Request ID	Is Scrap	Lot(s) Consumed	Notes	OUT Shipment ID	OUT Shipment Status	Parent SKU	Primary Reference ID	Prior Consumed Quantity (WO)	Quantity UoM	Reference Transaction	Remaining Quantity to Consume	RowID	SKU	Sales Order - Customer Order ID	Sales Order ID	Ship From Location	To Consume Quantity	Transfer ID	Work Order ID
```

### Consumption Line Items by Item Group

```
Consumed Quantity by Lot	Consumption Line Item ID	Description	FO	LOT	Location	Lot Unit Cost	OUT	Quantity UoM	SKU	Sales Order - Customer Order ID	Sales Order ID	TO	Total Consumed Cost	WO
```

### Contacts

```
Contact ID	Email	First Name	Full Name	Last Name	Location(s)	Middle Name	Notes	Organization	Phone	Role	Status	Title
```

### Corporate Address Information

```
Billing Address 1	Billing Address 2	Billing Attention	Billing City	Billing Country	Billing State	Billing ZIP	Company Legal Name	Company Short Name	ID	Organization
```

### Countries

```
Address Format	Business Hours	Country	Country Calling Code	Currency Code	Currency Symbol	Date Format	Default for Organization	ISO 3 Code	ISO Code	Language	Phone Number Format	Postal Code Format	Status	Tax ID Format	Time Zone	Week Start Day
```

### Currencies

```
Currency Code	Currency ID	Currency Name	Default for Org	Status	Symbol
```

### Customer Invoice Line Items

```
Description	Discount Percent	Invoice ID	Invoiced Quantity	Invoiced Quantity UOM	Line Amount Total	Line Number	Lot Number	Order ID	QBO Description	QBO SKU	SKU	Unit Price
```

### Customer Invoices

```
Additional Discount	Aging Category	Amount Paid	Balance Outstanding	Currency	Customer	Days Overdue	Discount Terms	Discount Terms (Days)	Discount Terms (Percent)	Early Payment Discount	FR ID	Generate Invoice File	Invoice Amount	Invoice Date	Invoice Discount Due Date	Invoice Due Date	Invoice Email Sent	Invoice File	Invoice ID	Invoice Status	Invoice Type	Net Invoice Due	Notes	OUT Shipment ID	Paid Date	Parent Organization	Payment Terms	Payment Terms (Days)	SO Customer Order ID	SO Status	Send Customer Invoice Email	Successful Import to QBO	Today (Date)	Write Invoice to QBO
```

### Customer Payment Allocations

```
Actual Invoice Application	Application Date	Application Type	Applied By	Currency	Early Payment Discount Taken	Invoice ID	Net Remittance Applied	Payment ID	Payment Status	Remittance Amount	Write Off Amount
```

### Customer Payments

```
Applied Amount	Auto Apply	Bank Deposit	Cleared Date	Currency	Customer	Customer Memo	Internal Notes	Organization	Payment Amount	Payment Date	Payment ID	Payment Method	Reference Number	Status	Unapplied Amount
```

### Departments

```
Department Description	Department ID	Department Name	Status
```

### DossARP Bulk Automations

```
Automation ID	Description	Last Ran	Migration Automation	Notes	Outcomes	Prerequisites	Run Automation?
```

### Email Outbox

```
Delivered Date	Email ID	Email Type	Error Message	External Email ID	Max Retries	Opened Date	Priority	Recipient Email	Recipient Name	Retry Count	Sent Date	Source Transaction ID	Source Transaction Type	Status	Subject
```

### Email Send From Settings

```
ID	Reply to Email	Send From Email Name	Signature: Company	Signature: Email	Signature: Name	Signature: Phone	Signature: Title	Type
```

### Employee Directory

```
Date Joined	Date of Birth	Department	Doss User Account	Email	Employee ID	First Name	Full Name	Initials	Last Name	Location	Middle Initial	Notes	Preferred Name	Role	Status	Type
```

### FR Line Items

```
Description	FR ID	Item Group	Line Item Subtotal	Line Number	Ordered Quantity	Pending Quantity	Requested Quantity	Requested Quantity UOM	SKU	SO Customer Order ID	SO ID	Ship From Location	Ship To Location	Shipped Quantity	Shipped Quantity UOM	Transfer ID	Unit Price
```

### Fiscal Calendar

```
End Date	Month	Next Period Number	Period Name	Period Number	Start Date	Year
```

### Fulfillment Requests

```
Created At Date	FR File	FR ID	Fulfillment Status	Generate Pick Ticket File	SO Channel	SO Channel Type	SO Customer Order ID	SO ID	SO Status	Ship From Location	Ship To Location	Short Fulfill Flag	Total Remaining Items to Fulfill	Transfer ID	Transfer Status	Type
```

### Inbound Shipments

```
Customs Cost	Est. Arrival Date	Freight Cost	IS ID	Inbound BOL #	Inbound Shipment Status	Outstanding Line Items to Receive	Outstanding Quantity	Primary Reference ID	Purchase Order #	Receive in Full	Received Quantity	Return Order #	Send ASN to WMS	Ship Date	Ship From - Parent Organization	Ship From Full Address	Ship From Location	Ship From Location ID	Ship To Address 1	Ship To Address 2	Ship To City	Ship To Country (ISO 2)	Ship To Country (Name)	Ship To Full Address	Ship To Location	Ship To Location ID	Ship To Postal Code	Ship To State	Shipment File	Shipment Total Inventory Value	Shipment Type	Shipping Total Cost	Tax Cost	Total Shipped Quantity	Transfer Order #
```

### Inbound Shipments: Line Items

```
Inbound Shipment ID	Inventory Value / Unit	Name	Outstanding Quantity	PO Original Order Qty	PO Total SKU Cost	PO Unit Cost	Purchase Order	Received Quantity	SKU	SKU ID	Ship To Location	Shipment Status	Shipped Quantity	TO Unit Cost	Total Inventory Value	Transfer Order	Weighted Shipment Distribution Cost	Weighted Shipment Distribution Cost / Unit
```

### Incoterms

```
Description	Incoterm	Shipment Modes	Status	Transfer of Risk
```

### Input Line Items

```
Actual Line Cost - Delta	Actual Line Cost - Total	Actual Unit Cost	Buildable Inventory	Consumed Lots	Consumed Quantity	Consumed Quantity Delta	Cost Delta	Currency	Demanded Quantity Outstanding	Disposition Method	Excess Quantity to Disposition	Fulfillment Completion Check	Inventory Is Tracked	Item	Line Number	Line Production Notes	Lot Selection Method	Parent SKU	Production Location	Quantity Available at Production Location	Quantity to Complete Outstanding	Quantity to Produce	SKU	Shipset Quantity	Standard Line Cost - Total	Standard Unit Cost	Total Quantity Demanded	Type	UOM	WO ID	WO Status
```

### Installment Schedule

```
Date Type	Installment Name	Installment Number	Payment Percentage
```

### Inventory

```
Average Unit Cost at Location	Committed	In Transit	Inventory ID	Inventory SOT	Last Adjusted	Last Updated	Location ID	Location Name	Name	On Hand - Formula	On Hand Flag	SKU	Scheduled	Total Inventory Value	True Available	True On Hand	Type	UOM	UPC	WIP	WMS	WMS Facility ID	[C] Available	[C] On Hand	[R] Available	[R] On Hand
```

### Inventory Keeping SKUs

```
ID	Ref SKU
```

### Inventory Ledger

```
Adjustment ID	Date	Datetime	FR ID	IN Shipment ID	Inventory ID	Location	Log ID	Lot	Name	Notes	OUT Shipment ID	On Hand +/-	PO ID	Primary Reference ID	RT ID	Reference Transaction	Return ID	SKU	SO ID	Transfer ID	Type	WO ID
```

### Inventory Lots

```
Created At	Current Lot Total Value	Expiration Date	Initial Lot Total Value	Inventory ID	Landed Unit Cost	Location ID	Location Name	Lot ID	Name	PO ID	Primary Reference ID	Quantity Available	Quantity Consumed	Quantity Received	RT ID	Reference Transaction	Return ID	SKU	System Landed Unit Cost	Transfer ID	WO ID	[OVERRIDE] Landed Unit Cost
```

### Invoice Email Recipients

```
Email	Full Name	Recipient Type
```

### Line Items - WMS Receiving Notification Staging Table

```
Matched SKU	Meta Data Field 1	Meta Data Field 2	Reported Physical Lot ID	Reported Received Qty	Reported SKU	SKU Match found?
```

### Locations

```
Billing Address (Full)	Billing Address 1	Billing Address 2	Billing Attention	Billing City	Billing Country	Billing Country (ISO)	Billing Postal Code	Billing State/Province	Channel Name	Channel Type	Default Billing Contact(s)	Default Currency	Default Discount Terms	Default Freight Terms	Default Logistic(s) Contacts	Default Payment Method	Default Payment Terms	Default Procurement Contact(s)	Default Sales Contact(s)	Default Shipping/Handling Instructions	Discount Terms (Days)	Discount Terms (Percent)	Inventory Source of Truth	Is Inventory Location	Location ID	Name	Notes	Parent Organization ID	Parent Organization Name	Parent Organization Type	Payment Terms (Days)	Price Tier	Procurement Email(s)	Shipping Address (Full)	Shipping Address 1	Shipping Address 2	Shipping Attention	Shipping City	Shipping Country	Shipping Country (ISO)	Shipping Postal Code	Shipping State/Province	Status	WMS Facility ID	WMS ID	WMS Name
```

### Manual Adjustments

```
Adjustment ID	Date and Time	Location	Logged By	Name of Adjuster	Notes	On Hand +/-	Reason	SKU
```

### Org Assets

```
Asset	Description	Preview
```

### Organization Bank Routing Info

```
Account Number	Bank Address	Bank Name	Beneficiary Address	Beneficiary Name	Organization	Routing Number
```

### Organization Types

```
Organization Type
```

### Organizations

```
Billing Address 1	Billing Address 2	Billing City	Billing Country	Billing Country (ISO Code)	Billing Post Code	Billing State/Province	Billing: ATTN	Channel Name	Channel Type	Created At	Created By	Currency	Default Freight/Incoterms	Default Payment Method	Discount Terms	Discount Terms (Days)	Discount Terms (Percent)	Legal Name	Name	Notes	Org Code	Organization ID	Payment Terms	Payment Terms (Days)	Price Tier	Status	Tax ID	Taxable	Type	Website
```

### Outbound Shipment Line Items

```
Description	FR ID	Line Item Subtotal	Line Item Tax	Line Item Total	Line Number	Ordered Quantity	Ordered Quantity UOM	Outbound Shipment ID	SKU	SO Customer Order ID	SO ID	Ship From Location	Ship To Location	Shipped Quantity	Shipped Quantity UOM	Transfer ID	Unit Price
```

### Outbound Shipments

```
BOL File	Created At Date	Delivery Date	FR ID	Freight Terms	OUT Shipment ID	OUT Shipment Status	OUT Shipment Type	Outbound BOL#	Primary Reference ID	Remaining Items to Ship	SO Customer Order ID	SO ID	SO Status	Send Delivered Email	Send Shipped Email	Ship Date	Ship From Location	Ship To Location	Shipment Weight	Shipment Weight UOM	Shipping Broker	Shipping Carrier	Shipping Cost	Shipping Option	Shipping Size	Total Shipping Item Quantity	Tracking Link	Tracking PRO#	Transfer ID	Transfer Status
```

### Output Line Items

```
Actual Line Total	Actual Unit Cost	Actual Unit Cost - Delta	Actual Unit Cost 2	Buildable Inventory	Completed Quantity	Completed Quantity Delta	Cost Delta	Currency	Enough to Produce	Input Fulfillment Check	Inventory Is Tracked	Item	Last Event Date	Line Notes	Line Number	Line Type	Lot Expiry Date	Output Lot ID	Production Location	Production SKU	Quantity Outstanding	Scrapped Quantity	Standard Line Total	Standard Unit Cost	Target Quantity	UOM	WO ID	WO Status
```

### PO Email Recipients

```
Email	Full Name	Recepient Type
```

### PO Line Items

```
Allocate across Inventory	Description	In Transit Quantity	Inventory Is Tracked	Invoiced Quantity	Notes	Ordered Quantity	Parent PO	Quantity Ordered and Not Invoiced	Quantity Received and Not Invoiced	Received Quantity	Remaining Quantity to Receive	SKU	SKU Type	Scheduled Quantity	Total Est. Cost	UOM	Unit Cost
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

### Purchasing Matrix

```
Cost	Date Created	Description	Expiration Date	ID	Is Active?	MOQ	SKU	SKU / Cost / Vendor / MOQ	Vendor
```

### Receiving Ticket Line Items

```
Adjustment ID	Adjustment Unit Cost	Allocated Shipment Cost	Date	Expiration Date	IN Shipment ID	Lot	PO Received Cost	PO Unit Cost	Primary Reference ID	Purchase Order ID	RT Line Items ID	Received Quantity	Receiving Ticket ID	Receiving Ticket Status	Reference Transaction	Return ID	SKU	Ship To Location	Shipment Unit Cost	Total Manufactured Cost	Total Unit Cost	Transfer ID	WO Output Unit Cost [Deprecated]	WO Percentage Completed [Deprecated]	WO Quantity [Deprecated]	WO Unit Cost	Work Order ID
```

### Receiving Tickets

```
Location	Location ID	Notes	PO#	RO#	Received Against PO Total Cost	Received Quantity	Receiving Ticket ID	Receiving Ticket Status	Shipment ID	Shipment Ref#	Timestamp	Transfer ID	Vendor ID	Vendor Name	WO#
```

### Return Line Items

```
Name	Reason for Return	Return ID	Returned Quantity	SKU
```

### Returns

```
Creation Date	Customer	Return ID	Return Status	SO Customer Order ID	Ship To Location
```

### Roles

```
Department	Description	Role ID	Role Name
```

### SKU Alias

```
Entity	ID	Internal SKU	Name Alias	SKU Alias	Sales Channel	Type	UOM
```

### SKU Alias Types

```
Label
```

### SKU Pack Units

```
Pack UOM	Pack UOM Code	UOM Type
```

### SKU Types

```
Inventory Tracked?	Label
```

### SKUs

```
Allocate across Inventory ?	Base Quantity	Calculated Standard Unit Cost (BOM)	Description	Dimensions UoM	Has BOM?	Height	ID	Inventory Tracked	Lead Time (Days)	Length	Parent Product Code	Parent Product ID	Primary Vendor	SKU	SKU Type	Standard Unit Cost	Status	TEST - Base Inventory SKU	UPC	UoM	Version	Weight	Weight UoM	Width
```

### Sale Price Matrix

```
Date Created	ID	Name	Price	Price Tier	Product Code	SKU	SKU / Price / Tier	Status	UOM
```

### Sale Price Tiers

```
Price Tier Name
```

### Sales Channels

```
Amazon Marketplace ID	Amazon Seller ID	Channel ID	Channel Name	Channel Type	Shopify Store ID
```

### Sales Order Line Items

```
Committed Quantity	Cost of Goods Sold (Shipped)	Cost of Goods Sold / Unit	Customer	Description	Discount	Invoiced Quantity	Invoiced Quantity UOM	Line Number	Order Date	Ordered Quantity	Ordered Quantity UOM	SKU	SO Customer Order ID	SO ID	Sales Channel	Sales Channel Description	Sales Channel SKU	Ship From Location	Shipped Quantity	Shipped Quantity UOM	Shipping City	Shipping State	Shipping ZIP/Postal Code	Subtotal Amount	Tax	Total Amount	Unit Price
```

### Sales Orders

```
Amazon Order Status	Billing City	Billing Country	Billing Postal Code	Billing Province	Billing Street Address	Billing Street Address 2	Billing/Invoice Email	Billing/Invoice Email CC	Contact Email	Contact Phone	Cost of Goods Sold	Created At	Currency	Customer	Customer Discount Terms	Customer Discount Terms (Days)	Customer Discount Terms (Percent)	Customer Parent Organization	Customer Payment Terms	Customer Payment Terms (Days)	D2C Recipient Name	External Order URL	Fulfill Request in Full	Generate Customer Invoice	Generate SO File	Order Date	Order Status	Order Subtotal	Primary Contact	SO Customer Order ID	SO File	SO ID	Sales Channel	Sales Channel Type	Ship From Location	Shipping City	Shipping Country	Shipping Postal Code	Shipping Province	Shipping Street Address	Shipping Street Address 2	Shopify Channel	Shopify Financial Status	Shopify Order Status	Shopify Storefront	Tags	Total Items Quantity	Total Number of Fulfillments	Total Number of OUT Shipments
```

### Shipment Email Recipients

```
Email	Full Name	Recipient Type
```

### Transfer Line Items

```
Committed Quantity	In Transit Quantity	Name	Received Quantity	SKU	Scheduled Quantity	Ship From Location	Ship To Location	Shipped Quantity	Transfer ID	Transferred Quantity	Unit Cost
```

### Transfers

```
Created At Date	Created By	Fulfill Request in Full	Ship From Location	Ship To Location	Transfer ID	Transfer Status
```

### UOM Conversions

```
Base UOM	Conversion Factor	Decimal Places	Is Active	UOM Code	UOM ID	UOM Name	UOM Type
```

### Vendor Bill Helper Table

```
Created at	ID	Invoice	Invoice Date	PO	Qty	SKU	Status
```

### Vendor Bill Lines

```
Already Invoiced Quantity	Description	Formula Trigger Column	Helper Table Ref ID	Invoice Quantity	PO ID	Quantity Ordered and Not Invoiced	Quantity Received and Not Invoiced	SKU	Three Way Match Status	Total Amount	Unit Price	Vendor Bill
```

### Vendor Bills

```
Amount Paid	Approved By	Approved Date	Balance Remaining	Billing Address	Count of Invoice Lines	Count of Matched Invoice Lines	Created at Datetime	Currency	Date Paid	Discount Amount	Discount Date	Discount Terms	Due Date	Invoice Issue Date	Invoice Number	Net Balance Due	PO ID	Payment Terms	Received Date	Status	Subtotal	Tax Amount	Three Way Match Status	Total Amount	Validate Invoice Match	Vendor Bill File	Vendor Bill ID	Vendor Location	Vendor Org	WO ID
```

### Vendor Payment Applications

```
Application Date	Application Type	Applied By	Doss Bill ID	Early Payment Discount	Net Bill Application	Paid Amount	Payment	Payment Currency	Payment Status	VPA ID	Vendor Bill
```

### Vendor Payments

```
Application Status	Applied Amount (F)	Approval Required	Approved By	Approved Date	Bank Account	Check Number	Cleared Date	Currency	Internal Notes	Payment Amount	Payment Batch	Payment Date	Payment Memo	Payment Method	Payment Number	Status	Unapplied Amount (F)	Vendor
```

### WMS Info

```
Facility ID	ID	Inventory Source of Truth	Name
```

### WMS Out. Shipment Discrepancies

```
Fulfill Microservice	ID	Matched FR	Matched SO	Matched Shipment	Notification Received Date/Time	Receiving Location	Reported Out. Shipment ID	Reported SO ID	Sync Date/Time	Sync Status	Validate Data Completeness	WMS	WMS Reference ID
```

### WMS Receiving Notification Staging Table

```
ID	Matched PO	Matched Shipment	Notification Received Date/Time	Receiving Location	Reported ASN ID	Reported PO ID	Reported Shipment ID	Sync Date/Time	Sync Status	Validate Data Completeness	WMS	WMS Reference ID	[SYS] Post Receiving Notification
```

### WMS: Inv. Sync Discrepancies

```
3PL Sync Source	Discrepancy ID	Discrepancy Type	Matched Location	Matched SKU	Reattempt Inventory Sync	Resolution Status	[EXT] Synced Location Name	[EXT] Synced SKU Name
```

### WO Production History

```
Description	Event Date	New Quantity	Notes	Parent SKU	Prior Quantity	Quantity Change	SKU	SKU Type	Transaction Value	Type	UOM	Unit Cost	WO ID	WO Production History ID	WO Status
```

### WO Status States

```
Current Status	Error Message	Initial State	Permissible Future Status(es)	Permissible Prior Status(es)	Terminal State
```

### Work Orders

```
Actual Completion Cost	Actual Completion Date	Actual Start Date	Completed At	Completed Quantity	Currency	Estimated Total Cost	External ID	Generate WO File	Internal Notes	Inventory Check Ready	Linked RT	Manufacturer	Manufacturer Notes	Production Location	Production Location ID	Reference Files	Release Date	Scheduled Completion Date	Scheduled Start Date	Scrapped Quantity	Send Email	Status	Sufficient Inventory to Build	Target Quantity	WO Contact	WO File	WO File Generated At	WO ID	WO Inventory Check	WO Phone
```


## Upload Order

When validation passes, upload tables in this order:

1. **COGS Systems**
2. **Currencies**
3. **Countries** (depends on: Currencies)
4. **Departments**
5. **DossARP Bulk Automations**
6. **Email Outbox**
7. **Email Send From Settings**
8. **Fiscal Calendar**
9. **Incoterms**
10. **Org Assets**
11. **Organization Types**
12. **Payment Terms**
13. **Installment Schedule** (depends on: Payment Terms)
14. **Product Catalog**
15. **Roles** (depends on: Departments)
16. **Employee Directory** (depends on: Departments, Roles)
17. **SKU Alias Types**
18. **SKU Pack Units**
19. **SKU Types**
20. **Sale Price Tiers**
21. **Sales Channels**
22. **Organizations** (depends on: Countries, Currencies, Incoterms, Payment Terms, Sale Price Tiers, Sales Channels)
23. **Corporate Address Information** (depends on: Organizations)
24. **Organization Bank Routing Info** (depends on: Organizations)
25. **UOM Conversions**
26. **Vendor Payments** (depends on: Currencies, Organizations)
27. **WMS Info**
28. **WO Status States**
29. **Additional Contact Info** (depends on: Contacts)
30. **Bill of Materials** (depends on: SKUs)
31. **Consumption Line Items** (depends on: Fulfillment Requests, Inventory Lots, Locations, Manual Adjustments, Outbound Shipments, SKUs, Sales Orders, Transfers, Work Orders)
32. **Consumption Line Items by Item Group** (depends on: Consumption Line Items, Inventory Lots)
33. **Contacts** (depends on: Locations, Organizations)
34. **Customer Invoice Line Items** (depends on: Customer Invoices, Inventory Lots, SKUs, Sales Orders)
35. **Customer Invoices** (depends on: Currencies, Fulfillment Requests, Locations, Organizations, Outbound Shipments, Payment Terms, Sales Orders)
36. **Customer Payment Allocations** (depends on: Customer Invoices, Customer Payments)
37. **Customer Payments** (depends on: Currencies, Locations, Organizations)
38. **FR Line Items** (depends on: Fulfillment Requests, Inventory Lots, SKUs)
39. **Fulfillment Requests** (depends on: Locations, Sales Orders, Transfers)
40. **Inbound Shipments** (depends on: Countries, Locations, Purchase Orders, Returns, Transfers)
41. **Inbound Shipments: Line Items** (depends on: Inbound Shipments, Purchase Orders, SKUs, Transfers)
42. **Input Line Items** (depends on: Inventory Lots, Locations, SKUs, Work Orders)
43. **Inventory** (depends on: Locations, SKUs)
44. **Inventory Keeping SKUs** (depends on: SKUs)
45. **Inventory Ledger** (depends on: Fulfillment Requests, Inbound Shipments, Inventory, Inventory Lots, Locations, Manual Adjustments, Outbound Shipments, Purchase Orders, Receiving Tickets, Returns, SKUs, Sales Orders, Transfers, Work Orders)
46. **Inventory Lots** (depends on: Inventory, Locations, Purchase Orders, Receiving Tickets, Returns, SKUs, Transfers, Work Orders)
47. **Invoice Email Recipients** (depends on: Contacts, Customer Invoices)
48. **Line Items - WMS Receiving Notification Staging Table** (depends on: SKUs, WMS Receiving Notification Staging Table)
49. **Locations** (depends on: Contacts, Countries, Currencies, Incoterms, Organizations, Payment Terms, Sale Price Tiers, Sales Channels, WMS Info)
50. **Manual Adjustments** (depends on: Locations, SKUs)
51. **Outbound Shipment Line Items** (depends on: Outbound Shipments, SKUs)
52. **Outbound Shipments** (depends on: Fulfillment Requests, Incoterms, Locations, Sales Orders, Transfers)
53. **Output Line Items** (depends on: Inventory Lots, Locations, SKUs, Work Orders)
54. **PO Email Recipients** (depends on: Contacts, Purchase Orders)
55. **PO Line Items** (depends on: Purchase Orders, SKUs)
56. **Purchase Orders** (depends on: Countries, Incoterms, Locations, Payment Terms)
57. **Purchasing Matrix** (depends on: SKUs)
58. **Receiving Ticket Line Items** (depends on: Inbound Shipments, Inventory Lots, Locations, Manual Adjustments, Purchase Orders, Receiving Tickets, Returns, SKUs, Transfers, Work Orders)
59. **Receiving Tickets** (depends on: Inbound Shipments, Locations, Purchase Orders, Returns, Transfers, Work Orders)
60. **Return Line Items** (depends on: Returns, SKUs)
61. **Returns** (depends on: Locations, Sales Orders)
62. **SKU Alias** (depends on: Organizations, SKU Alias Types, SKUs, Sales Channels)
63. **SKUs** (depends on: Inventory Keeping SKUs, Organizations, Product Catalog, SKU Types, UOM Conversions)
64. **Sale Price Matrix** (depends on: SKUs, Sale Price Tiers)
65. **Sales Order Line Items** (depends on: Locations, SKUs, Sales Orders)
66. **Sales Orders** (depends on: Currencies, Locations, Organizations, Payment Terms, Sales Channels)
67. **Shipment Email Recipients** (depends on: Contacts, Outbound Shipments)
68. **Transfer Line Items** (depends on: SKUs, Transfers)
69. **Transfers** (depends on: Locations)
70. **Vendor Bill Helper Table** (depends on: Purchase Orders, Vendor Bills)
71. **Vendor Bill Lines** (depends on: Purchase Orders, SKUs, Vendor Bill Helper Table, Vendor Bills)
72. **Vendor Bills** (depends on: Currencies, Locations, Payment Terms, Purchase Orders, Work Orders)
73. **Vendor Payment Applications** (depends on: Vendor Bills, Vendor Payments)
74. **WMS Out. Shipment Discrepancies** (depends on: Fulfillment Requests, Locations, Outbound Shipments, Sales Orders)
75. **WMS Receiving Notification Staging Table** (depends on: Inbound Shipments, Locations, Purchase Orders)
76. **WMS: Inv. Sync Discrepancies** (depends on: Inventory, Locations)
77. **WO Production History** (depends on: SKUs, Work Orders)
78. **Work Orders** (depends on: Currencies, Locations, Receiving Tickets, WO Status States)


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
