"""
CSV Upload functionality for DOSS tables

Uses the uploadTableDataCsv mutation with multipart/form-data
"""

import json
import requests
from pathlib import Path
from typing import Optional, Dict, Any

import sys
sys.path.append(str(Path(__file__).parent.parent.parent / 'src'))

from config import get_auth_token, API_URL


class CSVUploader:
    """Handles CSV file uploads to DOSS tables"""

    def __init__(self, auth_token: Optional[str] = None):
        """
        Initialize uploader with auth token.

        Args:
            auth_token: Optional auth token (will use get_auth_token() if not provided)
        """
        self.auth_token = auth_token or get_auth_token()
        if not self.auth_token:
            raise ValueError("No authentication token available")

    def upload_csv_file(
        self,
        table_id: str,
        csv_file_path: str,
        delimiter: str = ",",
        date_locale: str = "en-US",
        number_locale: str = "en-US"
    ) -> Dict[str, Any]:
        """
        Upload a CSV file to a DOSS table using the uploadTableDataCsv mutation.

        Args:
            table_id: The target table ID
            csv_file_path: Path to the CSV file to upload
            delimiter: CSV delimiter (default: ",")
            date_locale: Date format locale (default: "en-US")
            number_locale: Number format locale (default: "en-US")

        Returns:
            API response dict with upload result

        Raises:
            FileNotFoundError: If CSV file doesn't exist
            requests.RequestException: If API request fails
        """
        # Validate file exists
        csv_path = Path(csv_file_path)
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_file_path}")

        # GraphQL operation
        operation = {
            "operationName": "uploadTableDataCsv",
            "variables": {
                "input": {
                    "tableId": table_id,
                    "file": None,  # Will be replaced by multipart
                    "delimiter": delimiter,
                    "dateLocale": date_locale,
                    "numberLocale": number_locale
                }
            },
            "query": """mutation uploadTableDataCsv($input: UploadTableDataCsvInput!) {
  uploadTableDataCsv(input: $input) {
    id
    __typename
  }
}"""
        }

        # File mapping for GraphQL multipart upload
        # This tells GraphQL that the file at position "1" should be used for variables.input.file
        file_map = {
            "1": ["variables.input.file"]
        }

        # Prepare multipart form data
        files = {
            'operations': (None, json.dumps(operation), 'application/json'),
            'map': (None, json.dumps(file_map), 'application/json'),
            '1': (csv_path.name, open(csv_path, 'rb'), 'text/csv')
        }

        # Headers (no Content-Type - requests will set it with boundary)
        headers = {
            'Authorization': f'Bearer {self.auth_token}',
            'apollo-require-preflight': 'true'
        }

        print(f"Uploading {csv_path.name} to table {table_id}...")

        try:
            response = requests.post(API_URL, files=files, headers=headers)
            response.raise_for_status()
            result = response.json()

            if "errors" in result:
                print(f"❌ Upload failed with errors:")
                for error in result["errors"]:
                    print(f"   - {error.get('message', error)}")
                return result

            print(f"✅ Upload successful!")
            return result

        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            raise
        finally:
            # Close the file
            files['1'][1].close()

    def validate_csv_structure(
        self,
        csv_file_path: str,
        expected_headers: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        Validate CSV file structure before upload.

        Args:
            csv_file_path: Path to CSV file
            expected_headers: Optional list of expected column headers

        Returns:
            Dict with validation results
        """
        import csv

        csv_path = Path(csv_file_path)
        if not csv_path.exists():
            return {
                "valid": False,
                "error": f"File not found: {csv_file_path}"
            }

        try:
            with open(csv_path, 'r', encoding='utf-8-sig') as f:  # utf-8-sig handles BOM
                reader = csv.reader(f)
                headers = next(reader)
                rows = list(reader)

            result = {
                "valid": True,
                "headers": headers,
                "row_count": len(rows),
                "file_size": csv_path.stat().st_size
            }

            # Check expected headers if provided
            if expected_headers:
                if headers != expected_headers:
                    result["valid"] = False
                    result["error"] = "Header mismatch"
                    result["expected"] = expected_headers
                    result["actual"] = headers

            return result

        except Exception as e:
            return {
                "valid": False,
                "error": str(e)
            }
