"""
DOSS Data API V3 - Working implementation based on actual GUI queries

Query discovered from network traffic:
- Uses paginatedTableRows(input: $input)
- Input structure: {tableId, pagination: {limit, offset}}
- Returns paginated rows with cells containing userVisibleValue and typed data
"""

import sys
import json
import csv
from pathlib import Path
from typing import Dict, Any, Optional, List

# Add parent directory to path to import existing modules
sys.path.append(str(Path(__file__).parent.parent.parent / 'src'))

from config import get_auth_token, API_URL, get_headers
from doss_api import DossAPI


class DossDataAPIV3(DossAPI):
    """Working API client for data operations using paginatedTableRows"""

    def download_table_rows(
        self,
        table_id: str,
        limit: int = 500,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        Download table rows using the paginatedTableRows query.

        Args:
            table_id: The table ID
            limit: Number of rows to fetch (max 500 recommended)
            offset: Starting offset for pagination

        Returns:
            API response with paginated rows
        """
        query = """query getTableRows($input: PaginatedTableRowsInput!) {
  paginatedTableRows(input: $input) {
    offset
    hasNext
    totalCount
    rows {
      id
      order
      cells {
        id
        userVisibleValue
        data
        column {
          id
          order
          type
          indexType
          indexPrefix
          indexSuffix
          innerType
          __typename
        }
        lookupCells {
          id
          userVisibleValue
          __typename
        }
        __typename
      }
      __typename
    }
    __typename
  }
}"""

        variables = {
            "input": {
                "tableId": table_id,
                "pagination": {
                    "limit": limit,
                    "offset": offset
                }
            }
        }

        return self._make_request(
            query=query,
            variables=variables,
            operation_name="getTableRows"
        )

    def download_all_table_rows(
        self,
        table_id: str,
        batch_size: int = 500,
        max_rows: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Download all rows from a table using pagination.

        Args:
            table_id: The table ID
            batch_size: Rows per request (default 500)
            max_rows: Optional maximum number of rows to fetch

        Returns:
            List of all rows
        """
        all_rows = []
        offset = 0
        has_next = True

        print(f"Downloading rows from table {table_id}...")

        while has_next:
            # Respect max_rows limit
            if max_rows and len(all_rows) >= max_rows:
                print(f"Reached max_rows limit of {max_rows}")
                break

            # Adjust batch size if near max_rows
            current_limit = batch_size
            if max_rows:
                remaining = max_rows - len(all_rows)
                current_limit = min(batch_size, remaining)

            result = self.download_table_rows(table_id, limit=current_limit, offset=offset)

            if "errors" in result:
                print(f"Error: {result['errors']}")
                break

            if "data" not in result or "paginatedTableRows" not in result["data"]:
                print(f"Unexpected response structure: {result}")
                break

            paginated_data = result["data"]["paginatedTableRows"]
            rows = paginated_data.get("rows", [])
            total_count = paginated_data.get("totalCount", 0)
            has_next = paginated_data.get("hasNext", False)

            all_rows.extend(rows)
            offset += len(rows)

            print(f"  Downloaded {len(all_rows)}/{total_count} rows...")

            if not rows:
                break

        print(f"✓ Downloaded {len(all_rows)} total rows")
        return all_rows

    def get_column_names_by_order(self, table_id: str) -> List[str]:
        """
        Get column names from table schema, ordered by position.

        Args:
            table_id: The table ID

        Returns:
            List of column names in order
        """
        schema_result = self.fetch_table_schema(table_id)

        if "errors" in schema_result or "error" in schema_result:
            return []

        try:
            table_json = schema_result.get("data", {}).get("downloadTableJson", {})
            columns = table_json.get("columns", [])

            # Extract column names in order
            column_names = [col.get("columnName", f"Column_{i}") for i, col in enumerate(columns)]
            return column_names
        except Exception as e:
            print(f"Warning: Could not extract column names from schema: {e}")
            return []

    def rows_to_csv_data(self, rows: List[Dict[str, Any]], column_names: Optional[List[str]] = None) -> tuple:
        """
        Convert row data to CSV format.

        Args:
            rows: List of row objects from paginatedTableRows
            column_names: Optional list of column names (in order)

        Returns:
            Tuple of (headers, data_rows)
            - headers: List of column names (with "Row ID" as first column)
            - data_rows: List of lists with cell values (with row ID as first value)
        """
        if not rows:
            return ([], [])

        # Extract column information from first row
        first_row = rows[0]
        cells = first_row.get("cells", [])

        # Build header from columns (sorted by order)
        sorted_cells = sorted(cells, key=lambda c: c.get("column", {}).get("order", 999))

        # Start with Row ID column
        headers = ["Row ID"]
        column_indices = {}  # Map column_id to index (offset by 1 for Row ID)

        for idx, cell in enumerate(sorted_cells):
            column = cell.get("column", {})
            column_id = column.get("id")

            # Get column name from list (by position), or use ID as fallback
            if column_names and idx < len(column_names):
                column_name = column_names[idx]
            else:
                column_name = column_id  # Fallback to ID

            headers.append(column_name)
            column_indices[column_id] = idx + 1  # +1 to account for Row ID column

        # Convert rows to data
        data_rows = []
        for row in rows:
            # Start with row ID as first value
            data_row = [row.get("id", "")] + ([""] * len(sorted_cells))

            for cell in row.get("cells", []):
                column_id = cell.get("column", {}).get("id")
                if column_id in column_indices:
                    idx = column_indices[column_id]
                    # Use userVisibleValue for display
                    data_row[idx] = cell.get("userVisibleValue", "")

            data_rows.append(data_row)

        return (headers, data_rows)

    def download_table_as_csv(
        self,
        table_id: str,
        output_file: Optional[str] = None,
        max_rows: Optional[int] = None
    ) -> str:
        """
        Download table data and save as CSV file.

        Args:
            table_id: The table ID
            output_file: Output CSV file path (optional)
            max_rows: Maximum rows to download

        Returns:
            Path to the created CSV file
        """
        # Get column names from schema
        print(f"Fetching schema for table {table_id}...")
        column_names = self.get_column_names_by_order(table_id)
        if column_names:
            print(f"  Found {len(column_names)} column names")

        # Download all rows
        rows = self.download_all_table_rows(table_id, max_rows=max_rows)

        if not rows:
            print("No rows to export")
            return None

        # Convert to CSV format
        headers, data_rows = self.rows_to_csv_data(rows, column_names)

        # Determine output file path
        if not output_file:
            output_file = f"table_{table_id[:8]}_export.csv"

        # Write CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(data_rows)

        print(f"\n✓ Exported {len(data_rows)} rows to {output_file}")
        return output_file
