#!/usr/bin/env python3
"""
Script to parse RJSF JSON file and extract table and field information to CSV.
"""

import json
import csv
import sys
from pathlib import Path

def parse_tables_to_csv(json_file_path, output_csv_path):
    """
    Parse the JSON file containing table schemas and extract to CSV.
    
    Args:
        json_file_path (str): Path to the input JSON file
        output_csv_path (str): Path to the output CSV file
    """
    try:
        # Read the JSON file
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract tables from the JSON structure
        tables = data.get('data', {}).get('tables', [])
        
        if not tables:
            print("No tables found in the JSON file.")
            return
        
        # Prepare CSV data
        csv_data = []
        
        for table in tables:
            table_name = table.get('name', 'Unknown Table')
            table_id = table.get('id', 'Unknown Table ID')
            columns = table.get('columns', [])
            
            if not columns:
                # If no columns, still add the table name
                csv_data.append([table_name, table_id, '', ''])
            else:
                # Add each column as a separate row
                for column in columns:
                    column_name = column.get('name', 'Unknown Column')
                    column_id = column.get('id', 'Unknown Column ID')
                    csv_data.append([table_name, table_id, column_name, column_id])
        
        # Write to CSV
        with open(output_csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow(['Table Name', 'Table ID', 'Field Name', 'Field ID'])
            
            # Write data
            writer.writerows(csv_data)
        
        print(f"Successfully parsed {len(tables)} tables and {len(csv_data)} total fields.")
        print(f"Output saved to: {output_csv_path}")
        
        # Print summary
        print("\nTable Summary:")
        for table in tables:
            table_name = table.get('name', 'Unknown Table')
            column_count = len(table.get('columns', []))
            print(f"  - {table_name}: {column_count} fields")
            
    except FileNotFoundError:
        print(f"Error: File '{json_file_path}' not found.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON format - {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

def main():
    """Main function to run the script."""
    # Default file paths
    json_file = "athena_getTables.json"
    output_file = "tables_and_fields.csv"
    
    # Check if custom file paths provided as command line arguments
    if len(sys.argv) > 1:
        json_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    
    # Convert to absolute paths
    json_path = Path(json_file).resolve()
    output_path = Path(output_file).resolve()
    
    print(f"Input JSON file: {json_path}")
    print(f"Output CSV file: {output_path}")
    print("-" * 50)
    
    # Parse and convert
    parse_tables_to_csv(json_path, output_path)

if __name__ == "__main__":
    main()
