"""
Upload orchestration with retry logic and error handling for DOSS CSV uploads.
"""

import time
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'src'))

from table_data_upload import CSVUploader


@dataclass
class UploadResult:
    """Result of a table upload attempt"""
    table_name: str
    table_id: str
    file_path: str
    success: bool
    attempts: int
    error_message: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class UploadSession:
    """Tracks an upload session across multiple tables"""
    session_id: str
    start_time: str
    results: List[UploadResult] = field(default_factory=list)
    failed_tables: List[str] = field(default_factory=list)
    successful_tables: List[str] = field(default_factory=list)

    def add_result(self, result: UploadResult):
        """Add an upload result to the session"""
        self.results.append(result)
        if result.success:
            self.successful_tables.append(result.table_name)
        else:
            self.failed_tables.append(result.table_name)

    @property
    def total_uploads(self) -> int:
        return len(self.results)

    @property
    def success_count(self) -> int:
        return len(self.successful_tables)

    @property
    def failure_count(self) -> int:
        return len(self.failed_tables)


class UploadOrchestrator:
    """Orchestrates table uploads with retry logic and progress tracking"""

    def __init__(
        self,
        auth_token: Optional[str] = None,
        max_retries: int = 3,
        retry_delay_base: float = 1.0
    ):
        """
        Initialize orchestrator.

        Args:
            auth_token: DOSS auth token (uses env if not provided)
            max_retries: Maximum number of retry attempts per table
            retry_delay_base: Base delay in seconds (doubles with each retry)
        """
        self.uploader = CSVUploader(auth_token)
        self.max_retries = max_retries
        self.retry_delay_base = retry_delay_base
        self.current_session: Optional[UploadSession] = None

    def start_session(self, session_id: Optional[str] = None) -> UploadSession:
        """Start a new upload session"""
        if session_id is None:
            session_id = f"upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        self.current_session = UploadSession(
            session_id=session_id,
            start_time=datetime.now().isoformat()
        )
        return self.current_session

    def upload_table_with_retry(
        self,
        table_name: str,
        table_id: str,
        csv_file_path: Path,
        verbose: bool = True
    ) -> UploadResult:
        """
        Upload a single table with automatic retry logic.

        Args:
            table_name: Name of the table
            table_id: DOSS table ID
            csv_file_path: Path to CSV file
            verbose: Whether to print progress messages

        Returns:
            UploadResult with success status and details
        """
        if verbose:
            print(f"\n{'='*80}")
            print(f"Uploading: {table_name}")
            print(f"File: {csv_file_path.name}")
            print(f"Table ID: {table_id}")
            print(f"{'='*80}")

        last_error = None

        for attempt in range(1, self.max_retries + 1):
            try:
                if attempt > 1:
                    delay = self.retry_delay_base * (2 ** (attempt - 2))
                    if verbose:
                        print(f"\nRetry attempt {attempt}/{self.max_retries} after {delay}s delay...")
                    time.sleep(delay)

                if verbose and attempt == 1:
                    print(f"Attempt {attempt}/{self.max_retries}...")

                # Validate file before upload
                validation = self.uploader.validate_csv_structure(str(csv_file_path))
                if not validation['valid']:
                    error_msg = f"Validation failed: {validation.get('error', 'Unknown error')}"
                    if verbose:
                        print(f"❌ {error_msg}")
                    return UploadResult(
                        table_name=table_name,
                        table_id=table_id,
                        file_path=str(csv_file_path),
                        success=False,
                        attempts=attempt,
                        error_message=error_msg
                    )

                if verbose:
                    print(f"File validated: {validation['row_count']} rows, {validation['file_size']} bytes")

                # Perform upload
                result = self.uploader.upload_csv_file(
                    table_id=table_id,
                    csv_file_path=str(csv_file_path)
                )

                # Check for GraphQL errors
                if "errors" in result:
                    error_msg = "; ".join(e.get('message', str(e)) for e in result['errors'])
                    last_error = error_msg
                    if verbose:
                        print(f"❌ Upload failed: {error_msg}")
                    continue

                # Success!
                if verbose:
                    print(f"✅ Upload successful!")

                return UploadResult(
                    table_name=table_name,
                    table_id=table_id,
                    file_path=str(csv_file_path),
                    success=True,
                    attempts=attempt
                )

            except Exception as e:
                last_error = str(e)
                if verbose:
                    print(f"❌ Error on attempt {attempt}: {e}")

                if attempt == self.max_retries:
                    # Final attempt failed
                    break

        # All attempts failed
        error_message = last_error or "Unknown error"
        if verbose:
            print(f"❌ All {self.max_retries} attempts failed")

        return UploadResult(
            table_name=table_name,
            table_id=table_id,
            file_path=str(csv_file_path),
            success=False,
            attempts=self.max_retries,
            error_message=error_message
        )

    def upload_tables(
        self,
        table_specs: List[Tuple[str, str, Path]],
        verbose: bool = True
    ) -> UploadSession:
        """
        Upload multiple tables in sequence.

        Args:
            table_specs: List of (table_name, table_id, csv_path) tuples
            verbose: Whether to print progress

        Returns:
            UploadSession with results
        """
        if self.current_session is None:
            self.start_session()

        total = len(table_specs)

        if verbose:
            print(f"\n{'='*80}")
            print(f"UPLOAD SESSION: {self.current_session.session_id}")
            print(f"Tables to upload: {total}")
            print(f"{'='*80}\n")

        for idx, (table_name, table_id, csv_path) in enumerate(table_specs, 1):
            if verbose:
                print(f"\n[{idx}/{total}] {table_name}")

            result = self.upload_table_with_retry(
                table_name=table_name,
                table_id=table_id,
                csv_file_path=csv_path,
                verbose=verbose
            )

            self.current_session.add_result(result)

        return self.current_session

    def save_session_report(
        self,
        output_dir: Path,
        session: Optional[UploadSession] = None
    ) -> Path:
        """
        Save upload session report to JSON file.

        Args:
            output_dir: Directory to save report
            session: Session to save (uses current if None)

        Returns:
            Path to saved report file
        """
        if session is None:
            session = self.current_session

        if session is None:
            raise ValueError("No session to save")

        output_dir.mkdir(parents=True, exist_ok=True)
        report_path = output_dir / f"{session.session_id}_report.json"

        report_data = {
            "session_id": session.session_id,
            "start_time": session.start_time,
            "end_time": datetime.now().isoformat(),
            "total_uploads": session.total_uploads,
            "successful": session.success_count,
            "failed": session.failure_count,
            "results": [
                {
                    "table_name": r.table_name,
                    "table_id": r.table_id,
                    "file_path": r.file_path,
                    "success": r.success,
                    "attempts": r.attempts,
                    "error_message": r.error_message,
                    "timestamp": r.timestamp
                }
                for r in session.results
            ]
        }

        with open(report_path, 'w') as f:
            json.dump(report_data, f, indent=2)

        return report_path

    def print_session_summary(self, session: Optional[UploadSession] = None):
        """Print a summary of the upload session"""
        if session is None:
            session = self.current_session

        if session is None:
            print("No session data available")
            return

        print(f"\n{'='*80}")
        print(f"UPLOAD SESSION SUMMARY: {session.session_id}")
        print(f"{'='*80}")
        print(f"Total uploads: {session.total_uploads}")
        print(f"Successful: {session.success_count} ✅")
        print(f"Failed: {session.failure_count} ❌")

        if session.successful_tables:
            print(f"\n✅ Successful uploads ({session.success_count}):")
            for table_name in session.successful_tables:
                print(f"  - {table_name}")

        if session.failed_tables:
            print(f"\n❌ Failed uploads ({session.failure_count}):")
            for result in session.results:
                if not result.success:
                    print(f"  - {result.table_name}")
                    print(f"    Error: {result.error_message}")
                    print(f"    Attempts: {result.attempts}")

        print(f"{'='*80}\n")
