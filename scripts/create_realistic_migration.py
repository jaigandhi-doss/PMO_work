#!/usr/bin/env python3
"""
Creates a realistic migration example using actual tables from the Bootloader data model.
This creates sample CSV files that match real table names from the extracted data.
"""

import os
import csv
from pathlib import Path


def create_realistic_migration(data_model_dir: str):
    """Create realistic migration CSV files based on actual Bootloader tables"""

    data_model_path = Path(data_model_dir)
    migration_dir = data_model_path / "migration"

    # Clean up previous example if it exists
    if migration_dir.exists():
        for file in migration_dir.glob("*.csv"):
            if file.name in ['Contacts.csv', 'Products.csv', 'Orders.csv', 'Order Items.csv']:
                file.unlink()

    # Create migration directory
    migration_dir.mkdir(exist_ok=True)

    print(f"Creating realistic migration data in {migration_dir}")

    # Example 1: Contacts table (often referenced by other tables)
    contacts_data = [
        {'ID': 'CONT001', 'First Name': 'John', 'Last Name': 'Doe', 'Email': 'john.doe@example.com'},
        {'ID': 'CONT002', 'First Name': 'Jane', 'Last Name': 'Smith', 'Email': 'jane.smith@example.com'},
        {'ID': 'CONT003', 'First Name': 'Robert', 'Last Name': 'Wilson', 'Email': 'r.wilson@example.com'},
        {'ID': 'CONT004', 'First Name': 'Mary', 'Last Name': 'Johnson', 'Email': 'mary.j@example.com'},
    ]

    with open(migration_dir / 'Contacts.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'First Name', 'Last Name', 'Email'])
        writer.writeheader()
        writer.writerows(contacts_data)

    # Example 2: Cost Component Types (referenced by Cost Components)
    # Note: Cost Components looks up to the 'Type' field, not 'Type ID'
    cost_types_data = [
        {'Type ID': 'CCT001', 'Type': 'Material Cost', 'Description': 'Raw material costs'},
        {'Type ID': 'CCT002', 'Type': 'Labor Cost', 'Description': 'Direct labor costs'},
        {'Type ID': 'CCT003', 'Type': 'Overhead', 'Description': 'Manufacturing overhead'},
    ]

    with open(migration_dir / 'Cost Component Types.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['Type ID', 'Type', 'Description'])
        writer.writeheader()
        writer.writerows(cost_types_data)

    # Example 3: Cost Components (with lookup to Cost Component Types.Type field)
    cost_components_data = [
        {'ID': 'CC001', 'Name': 'Steel Sheet', 'Type': 'Material Cost', 'Unit Cost': '25.50'},
        {'ID': 'CC002', 'Name': 'Assembly Labor', 'Type': 'Labor Cost', 'Unit Cost': '45.00'},
        {'ID': 'CC003', 'Name': 'Factory Utilities', 'Type': 'Overhead', 'Unit Cost': '12.75'},
        # This will cause validation error - invalid type reference
        {'ID': 'CC004', 'Name': 'Invalid Component', 'Type': 'Invalid Type', 'Unit Cost': '10.00'},
    ]

    with open(migration_dir / 'Cost Components.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'Name', 'Type', 'Unit Cost'])
        writer.writeheader()
        writer.writerows(cost_components_data)

    # Example 4: Customer Invoices (with lookup to Contacts)
    invoices_data = [
        {'ID': 'INV001', 'Invoice Number': 'INV-2024-001', 'Customer': 'CONT001', 'Total': '1500.00', 'Status': 'Paid'},
        {'ID': 'INV002', 'Invoice Number': 'INV-2024-002', 'Customer': 'CONT002', 'Total': '2300.00', 'Status': 'Pending'},
        {'ID': 'INV003', 'Invoice Number': 'INV-2024-003', 'Customer': 'CONT003', 'Total': '875.50', 'Status': 'Pending'},
        # This will cause validation error - non-existent customer
        {'ID': 'INV004', 'Invoice Number': 'INV-2024-004', 'Customer': 'CONT999', 'Total': '500.00', 'Status': 'Draft'},
    ]

    with open(migration_dir / 'Customer Invoices.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'Invoice Number', 'Customer', 'Total', 'Status'])
        writer.writeheader()
        writer.writerows(invoices_data)

    # Example 5: Customer Invoice Line Items (child of Customer Invoices)
    line_items_data = [
        {'ID': 'LI001', 'Invoice': 'INV001', 'Description': 'Product A', 'Quantity': '10', 'Unit Price': '100.00', 'Total': '1000.00'},
        {'ID': 'LI002', 'Invoice': 'INV001', 'Description': 'Service B', 'Quantity': '1', 'Unit Price': '500.00', 'Total': '500.00'},
        {'ID': 'LI003', 'Invoice': 'INV002', 'Description': 'Product C', 'Quantity': '5', 'Unit Price': '460.00', 'Total': '2300.00'},
        # This references a non-existent invoice
        {'ID': 'LI004', 'Invoice': 'INV999', 'Description': 'Invalid Item', 'Quantity': '1', 'Unit Price': '100.00', 'Total': '100.00'},
    ]

    with open(migration_dir / 'Customer Invoice Line Items.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'Invoice', 'Description', 'Quantity', 'Unit Price', 'Total'])
        writer.writeheader()
        writer.writerows(line_items_data)

    # Example 6: Customer Payments (references Customer Invoices)
    payments_data = [
        {'ID': 'PAY001', 'Payment Number': 'PMT-2024-001', 'Invoice': 'INV001', 'Amount': '1500.00', 'Payment Date': '2024-01-15'},
        {'ID': 'PAY002', 'Payment Number': 'PMT-2024-002', 'Invoice': 'INV002', 'Amount': '1000.00', 'Payment Date': '2024-01-20'},
    ]

    with open(migration_dir / 'Customer Payments.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'Payment Number', 'Invoice', 'Amount', 'Payment Date'])
        writer.writeheader()
        writer.writerows(payments_data)

    print("\nRealistic migration files created:")
    print(f"  - Contacts.csv (4 records)")
    print(f"  - Cost Component Types.csv (3 records)")
    print(f"  - Cost Components.csv (4 records, 1 with invalid lookup)")
    print(f"  - Customer Invoices.csv (4 records, 1 with invalid lookup)")
    print(f"  - Customer Invoice Line Items.csv (4 records, 1 with invalid lookup)")
    print(f"  - Customer Payments.csv (2 records)")

    print("\nIntentional errors included for demonstration:")
    print("  - Cost Components: Reference to non-existent type 'Invalid Type'")
    print("  - Customer Invoices: Reference to non-existent contact 'CONT999'")
    print("  - Customer Invoice Line Items: Reference to non-existent invoice 'INV999'")

    print(f"\nTo validate this migration, run:")
    print(f"  python3 scripts/validate_migration.py {data_model_dir}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python3 create_realistic_migration.py <data_model_directory>")
        print("\nExample:")
        print("  python3 create_realistic_migration.py output/Bootloader_Complete_Data_Model_20250925_162013")
        sys.exit(1)

    create_realistic_migration(sys.argv[1])