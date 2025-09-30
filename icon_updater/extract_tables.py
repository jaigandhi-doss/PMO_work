#!/usr/bin/env python3
import json

# Target organization ID
TARGET_ORG_ID = "b70991b4-e31d-4a19-b3bc-f62e58eb3653"

# Read the JSON file
with open('GetIconsForOrganization.json', 'r') as f:
    data = json.load(f)

# Extract table IDs and icon IDs for the target organization
results = []

for icon in data['data']['icons']:
    icon_id = icon['id']
    icon_name = icon['name']

    for table in icon['tables']:
        if table['organization']['id'] == TARGET_ORG_ID:
            results.append({
                'table_id': table['id'],
                'table_name': table['name'],
                'icon_id': icon_id,
                'icon_name': icon_name
            })

# Print results
print(f"Found {len(results)} tables for organization {TARGET_ORG_ID} (Smalls):\n")
for item in results:
    print(f"Table: {item['table_name']}")
    print(f"  Table ID: {item['table_id']}")
    print(f"  Icon ID:  {item['icon_id']}")
    print(f"  Icon:     {item['icon_name']}")
    print()

# Optionally, save to a CSV file
import csv
with open('extracted_tables.csv', 'w', newline='') as csvfile:
    fieldnames = ['table_id', 'table_name', 'icon_id', 'icon_name']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

    writer.writeheader()
    for item in results:
        writer.writerow(item)

print(f"Results saved to extracted_tables.csv")