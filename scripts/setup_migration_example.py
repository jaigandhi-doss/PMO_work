#!/usr/bin/env python3
"""
Sets up an example migration scenario for demonstrating the validation script.
This creates sample CSV files in a migration directory to test the validator.
"""

import os
import csv
from pathlib import Path


def create_migration_example(data_model_dir: str):
    """Create example migration CSV files for testing"""

    data_model_path = Path(data_model_dir)
    migration_dir = data_model_path / "migration"

    # Create migration directory
    migration_dir.mkdir(exist_ok=True)

    print(f"Creating example migration data in {migration_dir}")

    # Example 1: Contacts table (referenced by other tables)
    contacts_data = [
        {'ID': 'CONT001', 'Name': 'John Doe', 'Email': 'john@example.com', 'Status': 'Active'},
        {'ID': 'CONT002', 'Name': 'Jane Smith', 'Email': 'jane@example.com', 'Status': 'Active'},
        {'ID': 'CONT003', 'Name': 'Bob Wilson', 'Email': 'bob@example.com', 'Status': 'Inactive'},
    ]

    with open(migration_dir / 'Contacts.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'Name', 'Email', 'Status'])
        writer.writeheader()
        writer.writerows(contacts_data)

    # Example 2: Products table
    products_data = [
        {'ID': 'PROD001', 'Name': 'Widget A', 'SKU': 'WGT-A-001', 'Category': 'Hardware'},
        {'ID': 'PROD002', 'Name': 'Widget B', 'SKU': 'WGT-B-001', 'Category': 'Software'},
        {'ID': 'PROD003', 'Name': 'Widget C', 'SKU': 'WGT-C-001', 'Category': 'Hardware'},
    ]

    with open(migration_dir / 'Products.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'Name', 'SKU', 'Category'])
        writer.writeheader()
        writer.writerows(products_data)

    # Example 3: Orders table with lookup to Contacts
    orders_data = [
        {'ID': 'ORD001', 'Order Number': 'PO-2024-001', 'Customer': 'CONT001', 'Status': 'Shipped'},
        {'ID': 'ORD002', 'Order Number': 'PO-2024-002', 'Customer': 'CONT002', 'Status': 'Pending'},
        {'ID': 'ORD003', 'Order Number': 'PO-2024-003', 'Customer': 'CONT003', 'Status': 'Pending'},
        # This next one will cause a validation error (invalid customer reference)
        {'ID': 'ORD004', 'Order Number': 'PO-2024-004', 'Customer': 'CONT999', 'Status': 'Pending'},
    ]

    with open(migration_dir / 'Orders.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'Order Number', 'Customer', 'Status'])
        writer.writeheader()
        writer.writerows(orders_data)

    # Example 4: Order Items table (child of Orders) with lookup to Products
    order_items_data = [
        {'ID': 'ITEM001', 'Order': 'ORD001', 'Product': 'PROD001', 'Quantity': '10'},
        {'ID': 'ITEM002', 'Order': 'ORD001', 'Product': 'PROD002', 'Quantity': '5'},
        {'ID': 'ITEM003', 'Order': 'ORD002', 'Product': 'PROD003', 'Quantity': '2'},
        # This will cause validation error (invalid product reference)
        {'ID': 'ITEM004', 'Order': 'ORD003', 'Product': 'PROD999', 'Quantity': '1'},
    ]

    with open(migration_dir / 'Order Items.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['ID', 'Order', 'Product', 'Quantity'])
        writer.writeheader()
        writer.writerows(order_items_data)

    print("\nExample migration files created:")
    print(f"  - {migration_dir}/Contacts.csv (3 records)")
    print(f"  - {migration_dir}/Products.csv (3 records)")
    print(f"  - {migration_dir}/Orders.csv (4 records, 1 with invalid lookup)")
    print(f"  - {migration_dir}/Order Items.csv (4 records, 1 with invalid lookup)")

    print("\nNote: The example includes intentional errors to demonstrate validation:")
    print("  - Orders.csv has a reference to non-existent contact 'CONT999'")
    print("  - Order Items.csv has a reference to non-existent product 'PROD999'")

    print(f"\nTo validate this migration, run:")
    print(f"  python3 scripts/validate_migration.py {data_model_dir}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        print("Usage: python3 setup_migration_example.py <data_model_directory>")
        print("\nExample:")
        print("  python3 setup_migration_example.py output/Bootloader_Complete_Data_Model_20250925_162013")
        sys.exit(1)

    create_migration_example(sys.argv[1])