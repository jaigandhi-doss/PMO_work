#!/usr/bin/env python3
import json
import requests
import sys
import csv
import os
from typing import List, Dict, Any, Optional

# Hardcoded access token - replace with your actual token
HARDCODED_AUTH_TOKEN = "eyJhbGciOiJSUzI1NiIsImtpZCI6ImUzZWU3ZTAyOGUzODg1YTM0NWNlMDcwNTVmODQ2ODYyMjU1YTcwNDYiLCJ0eXAiOiJKV1QifQ.eyJuYW1lIjoiTWF0dGVvIENhcnJhYmJhIiwicGljdHVyZSI6Imh0dHBzOi8vbGgzLmdvb2dsZXVzZXJjb250ZW50LmNvbS9hL0FDZzhvY0lMOHNQWUNORENlQk41LWlndmVDVlJIT0E2eDJXeXpGNFZYQ01jZE1aMHJ2TEJCdz1zOTYtYyIsImlzcyI6Imh0dHBzOi8vc2VjdXJldG9rZW4uZ29vZ2xlLmNvbS9wcm9kdWN0aW9uLTM5NjAxNyIsImF1ZCI6InByb2R1Y3Rpb24tMzk2MDE3IiwiYXV0aF90aW1lIjoxNzU3MzcxNjY5LCJ1c2VyX2lkIjoiNnA5NHJLQ3J4TFRXTEJFYk5VMENUMVZad3g0MyIsInN1YiI6IjZwOTRyS0NyeExUV0xCRWJOVTBDVDFWWnd4NDMiLCJpYXQiOjE3NTc3Mjk0MTUsImV4cCI6MTc1NzczMzAxNSwiZW1haWwiOiJtYXR0ZW9AZG9zcy5jb20iLCJlbWFpbF92ZXJpZmllZCI6dHJ1ZSwiZmlyZWJhc2UiOnsiaWRlbnRpdGllcyI6eyJnb29nbGUuY29tIjpbIjExNzE0NDk1MjEyNDg1ODY4NDgzOSJdLCJlbWFpbCI6WyJtYXR0ZW9AZG9zcy5jb20iXX0sInNpZ25faW5fcHJvdmlkZXIiOiJnb29nbGUuY29tIn19.OW5V1Wjud_pC4RJTz2yUp9FaJOcO1f5UJ8CmC5Tg1gOZzePDZesywRt9SVs2SfQgnhZlgVzseT9nCizlWRbcxJxTYg_N2jfOG3hhYmFVvn_YRB9uddMJ7F45u4naYHHBzndtjQreYg5PzTzsERdIkBMdlWVK1-qu9_6lAmzOvTRD0t5ihHRg-FoLMwWCHMHHAvBEaeHyhZt6m9YUSK7pYGsmuwSmyk531oO5eHRfqILSPRX0VBPdrmWTzatpNDUZdxrCpl3t_G6J0LcpHIlP9LPwdC-rt--Mrl-6ypZJ1sIbCg0ugqBkQ3DO92hUSLAUDKvKGLQ0qG2TuXLzJ3BM8g"

def fetch_table_schema(table_id: str, auth_token: str) -> Dict[str, Any]:
    """Fetch schema for a single table."""
    
    url = "https://api-admin.doss.com/graphql"
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {auth_token}",
        "Accept": "*/*",
        "Origin": "https://admin.doss.com",
        "Referer": "https://admin.doss.com/"
    }
    
    query = """
    query downloadTableJson($tableId: ID!) {
        downloadTableJson(tableId: $tableId)
    }
    """
    
    payload = {
        "operationName": "downloadTableJson",
        "variables": {
            "tableId": table_id
        },
        "query": query.strip()
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching table {table_id}: {e}", file=sys.stderr)
        if hasattr(e.response, 'text'):
            print(f"Response: {e.response.text}", file=sys.stderr)
        return None

def read_table_ids_from_csv(csv_file: str, column_name: Optional[str] = None, column_index: Optional[int] = None) -> List[str]:
    """
    Read table IDs from a CSV file.
    
    Args:
        csv_file: Path to the CSV file
        column_name: Name of the column containing table IDs (if header row exists)
        column_index: Index of the column containing table IDs (0-based, used if no column_name provided)
    
    Returns:
        List of unique table IDs (duplicates removed)
    """
    table_ids = []
    
    try:
        with open(csv_file, 'r', newline='', encoding='utf-8') as f:
            # Try to detect if there's a header
            sample = f.read(1024)
            f.seek(0)
            
            # Detect delimiter
            sniffer = csv.Sniffer()
            delimiter = sniffer.sniff(sample).delimiter
            has_header = sniffer.has_header(sample)
            
            if column_name and has_header:
                # Read with header and use column name
                reader = csv.DictReader(f, delimiter=delimiter)
                
                # Check if column exists
                first_row = next(reader, None)
                if first_row:
                    if column_name not in first_row:
                        available_columns = list(first_row.keys())
                        raise ValueError(f"Column '{column_name}' not found. Available columns: {available_columns}")
                    
                    # Process first row
                    if first_row[column_name].strip():
                        table_ids.append(first_row[column_name].strip())
                    
                    # Process remaining rows
                    for row in reader:
                        if row[column_name].strip():
                            table_ids.append(row[column_name].strip())
            else:
                # Read without header or use column index
                reader = csv.reader(f, delimiter=delimiter)
                
                # Skip header if it exists and we're using column index
                if has_header and column_index is not None:
                    next(reader)
                
                # Use column index (default to 0 if not specified)
                idx = column_index if column_index is not None else 0
                
                for row in reader:
                    if len(row) > idx and row[idx].strip():
                        table_ids.append(row[idx].strip())
                        
    except FileNotFoundError:
        print(f"Error: CSV file '{csv_file}' not found", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading CSV file: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_table_ids = []
    for table_id in table_ids:
        if table_id not in seen:
            seen.add(table_id)
            unique_table_ids.append(table_id)
    
    # Report duplicate information
    if len(table_ids) != len(unique_table_ids):
        duplicates_removed = len(table_ids) - len(unique_table_ids)
        print(f"Removed {duplicates_removed} duplicate table ID(s)", file=sys.stderr)
    
    return unique_table_ids

def fetch_multiple_tables(table_ids: List[str], auth_token: str, output_dir: str = "schemas"):
    """Fetch schemas for multiple tables and save to files."""
    
    os.makedirs(output_dir, exist_ok=True)
    
    success_count = 0
    failed_count = 0
    
    for i, table_id in enumerate(table_ids, 1):
        print(f"[{i}/{len(table_ids)}] Fetching schema for table: {table_id}")
        
        schema = fetch_table_schema(table_id, auth_token)
        
        if schema:
            output_file = os.path.join(output_dir, f"table_{table_id}.json")
            with open(output_file, 'w') as f:
                json.dump(schema, f, indent=2)
            print(f"  ✓ Saved to {output_file}")
            success_count += 1
        else:
            print(f"  ✗ Failed to fetch schema")
            failed_count += 1
    
    print(f"\nSummary: {success_count} successful, {failed_count} failed")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Fetch table schemas from Doss API')
    parser.add_argument('csv_file', help='Path to CSV file containing table IDs')
    parser.add_argument('--column-name', '-c', help='Name of column containing table IDs (if CSV has headers)')
    parser.add_argument('--column-index', '-i', type=int, help='Index of column containing table IDs (0-based)')
    parser.add_argument('--output-dir', '-o', default='schemas', help='Output directory for JSON files (default: schemas)')
    parser.add_argument('--token', '-t', help='Auth token (overrides hardcoded token and DOSS_AUTH_TOKEN env variable)')
    
    args = parser.parse_args()
    
    # Get auth token from hardcoded value, argument, or environment variable (in order of priority)
    auth_token = HARDCODED_AUTH_TOKEN or args.token or os.environ.get('DOSS_AUTH_TOKEN')
    
    if not auth_token or auth_token == "your_auth_token_here":
        print("Error: No valid auth token found. Please:", file=sys.stderr)
        print("  1. Replace 'your_auth_token_here' in the script with your actual token, OR", file=sys.stderr)
        print("  2. Use --token flag, OR", file=sys.stderr)
        print("  3. Set DOSS_AUTH_TOKEN environment variable", file=sys.stderr)
        sys.exit(1)
    
    # Read table IDs from CSV
    print(f"Reading table IDs from {args.csv_file}...")
    table_ids = read_table_ids_from_csv(
        args.csv_file,
        column_name=args.column_name,
        column_index=args.column_index
    )
    
    if not table_ids:
        print("No table IDs found in CSV file", file=sys.stderr)
        sys.exit(1)
    
    print(f"Found {len(table_ids)} unique table IDs (duplicates removed)")
    
    # Fetch all tables
    fetch_multiple_tables(table_ids, auth_token, args.output_dir)

if __name__ == "__main__":
    main()