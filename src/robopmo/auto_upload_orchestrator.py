"""
Auto-upload orchestrator for complete migration workflow.

This module orchestrates the full auto-upload process:
1. Copy original files to output directory
2. Validate migration data
3. Prep files (remove type hints, organize by child/non-child)
4. Upload non-child tables with dependency resolution
5. Download parent tables with Row IDs
6. Populate child Parent Row IDs using match columns
7. Upload child tables
8. Generate comprehensive summary report
"""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Set

from data_model import DataModel


@dataclass
class PhaseResult:
    """Result of a single phase in the workflow"""
    phase_number: int
    phase_name: str
    success: bool
    message: str
    duration_seconds: float = 0.0
    details: Dict = field(default_factory=dict)


@dataclass
class UploadReport:
    """Complete report for an auto-upload session"""
    session_id: str
    org_directory: Path
    migration_directory: Path
    output_directory: Path
    start_time: datetime
    end_time: Optional[datetime] = None
    phase_results: List[PhaseResult] = field(default_factory=list)
    validation_errors: List[str] = field(default_factory=list)
    uploaded_tables: List[str] = field(default_factory=list)
    failed_tables: List[str] = field(default_factory=list)
    skipped_tables: List[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        """Overall success if all phases succeeded"""
        return all(phase.success for phase in self.phase_results)

    @property
    def duration_seconds(self) -> float:
        if self.end_time is None:
            return 0.0
        return (self.end_time - self.start_time).total_seconds()

    def save(self, output_path: Path):
        """Save report to text file"""
        lines = [
            "=" * 80,
            f"AUTO-UPLOAD SUMMARY REPORT",
            "=" * 80,
            f"Session ID: {self.session_id}",
            f"Start Time: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"End Time: {self.end_time.strftime('%Y-%m-%d %H:%M:%S') if self.end_time else 'N/A'}",
            f"Duration: {self.duration_seconds:.1f} seconds",
            f"",
            f"Directories:",
            f"  Organization: {self.org_directory}",
            f"  Migration: {self.migration_directory}",
            f"  Output: {self.output_directory}",
            f"",
            "=" * 80,
            "PHASE RESULTS",
            "=" * 80,
        ]

        for phase in self.phase_results:
            status = "✓" if phase.success else "✗"
            lines.append(f"{status} Phase {phase.phase_number}: {phase.phase_name}")
            lines.append(f"  Duration: {phase.duration_seconds:.1f}s")
            lines.append(f"  Status: {phase.message}")
            if phase.details:
                for key, value in phase.details.items():
                    lines.append(f"  {key}: {value}")
            lines.append("")

        lines.extend([
            "=" * 80,
            "UPLOAD RESULTS",
            "=" * 80,
            f"Successfully Uploaded: {len(self.uploaded_tables)} tables",
        ])

        for table in self.uploaded_tables:
            lines.append(f"  ✓ {table}")

        if self.failed_tables:
            lines.append(f"\nFailed Uploads: {len(self.failed_tables)} tables")
            for table in self.failed_tables:
                lines.append(f"  ✗ {table}")

        if self.skipped_tables:
            lines.append(f"\nSkipped: {len(self.skipped_tables)} tables")
            for table in self.skipped_tables:
                lines.append(f"  - {table}")

        if self.validation_errors:
            lines.extend([
                "",
                "=" * 80,
                "VALIDATION ERRORS",
                "=" * 80,
            ])
            for error in self.validation_errors[:20]:  # Limit to first 20
                lines.append(f"  • {error}")
            if len(self.validation_errors) > 20:
                lines.append(f"  ... and {len(self.validation_errors) - 20} more")

        lines.extend([
            "",
            "=" * 80,
            f"OVERALL STATUS: {'SUCCESS' if self.success else 'FAILED'}",
            "=" * 80,
        ])

        output_path.write_text("\n".join(lines), encoding="utf-8")


class AutoUploadOrchestrator:
    """Orchestrates the complete auto-upload workflow"""

    def __init__(
        self,
        migration_dir: Path,
        org_dir: Path,
        output_dir: Path,
        target_org_id: Optional[str] = None,
    ):
        """
        Initialize orchestrator.

        Args:
            migration_dir: Path to migration subdirectory containing CSVs
            org_dir: Path to organization root directory (inferred or provided)
            output_dir: Path to output directory (upload_{timestamp})
            target_org_id: Target organization ID (if uploading to different org)
        """
        self.migration_dir = migration_dir.resolve()
        self.org_dir = org_dir.resolve()
        self.output_dir = output_dir.resolve()
        self.target_org_id = target_org_id

        self.session_id = output_dir.name
        self.report = UploadReport(
            session_id=self.session_id,
            org_directory=self.org_dir,
            migration_directory=self.migration_dir,
            output_directory=self.output_dir,
            start_time=datetime.now(),
        )

        # Create output subdirectories
        self.originals_dir = output_dir / "00_original_files"
        self.validation_dir = output_dir / "01_validation_report"
        self.prepped_dir = output_dir / "02_prepped_files"
        self.upload_reports_dir = output_dir / "03_upload_reports"
        self.downloaded_parents_dir = output_dir / "04_downloaded_parents"
        self.final_children_dir = output_dir / "05_final_child_files"

    def run_full_workflow(self) -> UploadReport:
        """
        Run the complete auto-upload workflow.

        Returns:
            UploadReport with results of all phases
        """
        print(f"\n{'=' * 80}")
        print(f"AUTO-UPLOAD WORKFLOW STARTED")
        print(f"{'=' * 80}")
        print(f"Session ID: {self.session_id}")
        print(f"Migration Directory: {self.migration_dir}")
        print(f"Organization Directory: {self.org_dir}")
        print(f"Output Directory: {self.output_dir}")
        print(f"{'=' * 80}\n")

        try:
            # Phase 0: Copy original files
            self._run_phase(0, "Copy Original Files", self._copy_original_files)

            # Phase 1: Validate migration
            self._run_phase(1, "Validate Migration", self._validate_migration)

            # Phase 2: Prep files for upload
            self._run_phase(2, "Prep Files for Upload", self._prep_files)

            # Phase 3: Upload non-child tables
            self._run_phase(3, "Upload Non-Child Tables", self._upload_non_child_tables)

            # Phase 4: Download parent tables
            self._run_phase(4, "Download Parent Tables", self._download_parent_tables)

            # Phase 5: Populate child Parent Row IDs
            self._run_phase(5, "Populate Child Parent IDs", self._populate_child_ids)

            # Phase 6: Upload child tables
            self._run_phase(6, "Upload Child Tables", self._upload_child_tables)

        except Exception as e:
            print(f"\n❌ Workflow failed with error: {e}")
            self.report.phase_results.append(
                PhaseResult(
                    phase_number=-1,
                    phase_name="Workflow Error",
                    success=False,
                    message=str(e),
                )
            )

        # Finalize report
        self.report.end_time = datetime.now()
        self.report.save(self.output_dir / "UPLOAD_SUMMARY.txt")

        return self.report

    def _run_phase(self, phase_num: int, phase_name: str, phase_func):
        """Run a single phase and track results"""
        print(f"\n{'=' * 80}")
        print(f"PHASE {phase_num}: {phase_name}")
        print(f"{'=' * 80}\n")

        start_time = datetime.now()

        try:
            phase_func()
            duration = (datetime.now() - start_time).total_seconds()

            result = PhaseResult(
                phase_number=phase_num,
                phase_name=phase_name,
                success=True,
                message="Completed successfully",
                duration_seconds=duration,
            )
            self.report.phase_results.append(result)

            print(f"\n✓ Phase {phase_num} completed in {duration:.1f}s\n")

        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()

            result = PhaseResult(
                phase_number=phase_num,
                phase_name=phase_name,
                success=False,
                message=f"Failed: {e}",
                duration_seconds=duration,
            )
            self.report.phase_results.append(result)

            print(f"\n✗ Phase {phase_num} failed after {duration:.1f}s")
            print(f"Error: {e}\n")

            raise

    def _copy_original_files(self):
        """Phase 0: Copy original migration files to output directory"""
        self.originals_dir.mkdir(parents=True, exist_ok=True)

        csv_files = list(self.migration_dir.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(f"No CSV files found in {self.migration_dir}")

        print(f"Copying {len(csv_files)} CSV files from migration directory...")

        for csv_file in csv_files:
            dest = self.originals_dir / csv_file.name
            shutil.copy2(csv_file, dest)
            print(f"  ✓ Copied: {csv_file.name}")

        print(f"\nOriginal files backed up to: {self.originals_dir}")

    def _validate_migration(self):
        """Phase 1: Validate migration data against schema"""
        self.validation_dir.mkdir(parents=True, exist_ok=True)

        print("Running migration validation...")
        print(f"Organization directory: {self.org_dir}")

        # Import validation module
        sys.path.insert(0, str(Path(__file__).parent.parent.parent / "scripts"))
        import validate_migration

        # Run validator
        validator = validate_migration.MigrationValidator(
            str(self.org_dir),
            force_correct=True  # Enable auto-corrections
        )

        success = validator.run()

        # Copy validation outputs to our output directory
        validation_output = self.org_dir / "validation_warnings.csv"
        upload_order_output = self.org_dir / "upload_order_with_instructions.txt"

        if validation_output.exists():
            shutil.copy2(validation_output, self.validation_dir / "validation_warnings.csv")

        if upload_order_output.exists():
            shutil.copy2(upload_order_output, self.validation_dir / "upload_order_with_instructions.txt")

        # Collect validation errors for report
        if validator.validation_errors:
            self.report.validation_errors = [
                f"{err.table_name}:{err.row_number} - {err.message}"
                for err in validator.validation_errors[:50]  # Limit to 50
            ]

        if not success:
            raise RuntimeError("Validation failed with critical errors")

        print(f"✓ Validation completed")
        print(f"  Validation results saved to: {self.validation_dir}")

    def _prep_files(self):
        """Phase 2: Prep files for upload (remove type hints, organize by child/non-child)"""
        self.prepped_dir.mkdir(parents=True, exist_ok=True)

        print("Preparing files for upload...")

        # Use the automated_upload prep script
        scripts_dir = Path(__file__).parent.parent.parent / "automated_upload" / "scripts"
        prep_script = scripts_dir / "prep_migration_for_upload_v2.py"

        if not prep_script.exists():
            raise FileNotFoundError(f"Prep script not found: {prep_script}")

        # Run prep script pointing to org directory
        # It will read from migration/ and create prepped_to_migrate/
        result = subprocess.run(
            ["python3", str(prep_script), str(self.org_dir)],
            capture_output=True,
            text=True,
            timeout=300,
        )

        if result.returncode != 0:
            raise RuntimeError(f"Prep script failed: {result.stderr}")

        print(result.stdout)

        # Copy prepped files to our output directory
        source_prepped = self.org_dir / "prepped_to_migrate"
        if source_prepped.exists():
            shutil.copytree(source_prepped, self.prepped_dir, dirs_exist_ok=True)
            print(f"\n✓ Prepped files copied to: {self.prepped_dir}")
        else:
            raise RuntimeError("Prep script did not create prepped_to_migrate directory")

    def _upload_non_child_tables(self):
        """Phase 3: Upload non-child tables with dependency resolution"""
        self.upload_reports_dir.mkdir(parents=True, exist_ok=True)

        print("Uploading non-child tables...")

        # Use the automated_upload script
        scripts_dir = Path(__file__).parent.parent.parent / "automated_upload" / "scripts"
        upload_script = scripts_dir / "upload_non_child_tables.py"

        if not upload_script.exists():
            raise FileNotFoundError(f"Upload script not found: {upload_script}")

        result = subprocess.run(
            ["python3", str(upload_script), str(self.org_dir)],
            capture_output=True,
            text=True,
            timeout=600,
        )

        print(result.stdout)

        # Copy upload session report
        for report_file in self.org_dir.glob("upload_*_report.json"):
            shutil.copy2(report_file, self.upload_reports_dir / report_file.name)

        # Parse results to update our report
        self._parse_upload_results(result.stdout, is_child_upload=False)

        if result.returncode != 0:
            print(f"⚠ Upload completed with some failures")
        else:
            print(f"✓ Non-child tables uploaded successfully")

    def _download_parent_tables(self):
        """Phase 4: Download parent tables with DOSS Row IDs"""
        self.downloaded_parents_dir.mkdir(parents=True, exist_ok=True)

        print("Downloading parent tables with Row IDs...")

        scripts_dir = Path(__file__).parent.parent.parent / "automated_upload" / "scripts"
        download_script = scripts_dir / "download_parent_tables.py"

        if not download_script.exists():
            raise FileNotFoundError(f"Download script not found: {download_script}")

        result = subprocess.run(
            ["python3", str(download_script), str(self.org_dir)],
            capture_output=True,
            text=True,
            timeout=600,
        )

        if result.returncode != 0:
            raise RuntimeError(f"Download script failed: {result.stderr}")

        print(result.stdout)

        # Copy downloaded files to our output directory
        source_downloaded = self.org_dir / "downloaded_parents"
        if source_downloaded.exists():
            shutil.copytree(source_downloaded, self.downloaded_parents_dir, dirs_exist_ok=True)
            print(f"\n✓ Parent tables downloaded to: {self.downloaded_parents_dir}")

    def _populate_child_ids(self):
        """Phase 5: Populate child table Parent Row IDs"""
        self.final_children_dir.mkdir(parents=True, exist_ok=True)

        print("Populating child table Parent Row IDs...")

        scripts_dir = Path(__file__).parent.parent.parent / "automated_upload" / "scripts"
        populate_script = scripts_dir / "populate_child_parent_ids.py"

        if not populate_script.exists():
            raise FileNotFoundError(f"Populate script not found: {populate_script}")

        result = subprocess.run(
            ["python3", str(populate_script), str(self.org_dir)],
            capture_output=True,
            text=True,
            timeout=300,
        )

        if result.returncode != 0:
            print(f"⚠ Population script completed with warnings")
            print(result.stderr)

        print(result.stdout)

        # Copy population report
        for report_file in self.org_dir.glob("parent_id_population_report_*.csv"):
            shutil.copy2(report_file, self.final_children_dir / report_file.name)

    def _upload_child_tables(self):
        """Phase 6: Upload child tables"""
        print("Uploading child tables...")

        scripts_dir = Path(__file__).parent.parent.parent / "automated_upload" / "scripts"
        upload_script = scripts_dir / "upload_child_tables.py"

        if not upload_script.exists():
            raise FileNotFoundError(f"Child upload script not found: {upload_script}")

        result = subprocess.run(
            ["python3", str(upload_script), str(self.org_dir)],
            capture_output=True,
            text=True,
            timeout=600,
        )

        print(result.stdout)

        # Copy upload reports
        for report_file in self.org_dir.glob("upload_*_child_*_report.json"):
            shutil.copy2(report_file, self.upload_reports_dir / report_file.name)

        # Parse results
        self._parse_upload_results(result.stdout, is_child_upload=True)

        if result.returncode != 0:
            print(f"⚠ Child table upload completed with some failures")
        else:
            print(f"✓ Child tables uploaded successfully")

    def _parse_upload_results(self, output: str, is_child_upload: bool = False):
        """Parse upload script output to extract success/failure information"""
        # Look for patterns like "✓ TableName" and "✗ TableName"
        for line in output.split("\n"):
            if line.strip().startswith("✓"):
                table_name = line.split("✓", 1)[1].strip().split(":")[0].strip()
                if table_name and table_name not in self.report.uploaded_tables:
                    self.report.uploaded_tables.append(table_name)
            elif line.strip().startswith("✗"):
                table_name = line.split("✗", 1)[1].strip().split(":")[0].strip()
                if table_name and table_name not in self.report.failed_tables:
                    self.report.failed_tables.append(table_name)
