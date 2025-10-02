#!/usr/bin/env python3
"""
Master orchestration script for automated DOSS data upload.

Runs the complete workflow:
1. Prep migration files (organize by child/non-child, add Parent Row ID column)
2. Upload non-child tables (in dependency order)
3. Download parent tables (with DOSS Row IDs)
4. Populate child Parent Row IDs (match to parent rows)
5. Upload child tables (in dependency order)

Usage:
    python3 automated_upload/scripts/master_upload_all.py <extracted_data_model_dir> [options]

Options:
    --auto          Skip confirmation prompts between phases
    --start-at N    Start at phase N (skip earlier phases)
    --dry-run       Show what would be done without uploading

Examples:
    # Interactive mode (confirms before each phase)
    python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304

    # Automatic mode (no confirmations)
    python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304 --auto

    # Resume from Phase 3 (skip prep and first upload)
    python3 automated_upload/scripts/master_upload_all.py Extracted_Orgs/DupeBot_Complete_Data_Model_20251001_151304 --start-at 3
"""

import sys
import os
from pathlib import Path
import subprocess
from datetime import datetime
from typing import List, Tuple, Optional


PHASES = [
    (1, "Prep Migration Files", "prep_migration_for_upload_v2.py"),
    (2, "Upload Non-Child Tables", "upload_non_child_tables.py"),
    (3, "Download Parent Tables", "download_parent_tables.py"),
    (4, "Populate Child Parent IDs", "populate_child_parent_ids.py"),
    (5, "Upload Child Tables", "upload_child_tables.py"),
]


class MasterOrchestrator:
    """Orchestrates the complete upload workflow"""

    def __init__(self, data_model_dir: Path, auto_mode: bool = False, start_at: int = 1, dry_run: bool = False):
        self.data_model_dir = data_model_dir
        self.auto_mode = auto_mode
        self.start_at = start_at
        self.dry_run = dry_run
        self.scripts_dir = Path(__file__).parent
        self.completed_phases = []
        self.failed_phase = None

    def run_script(self, script_name: str, extra_args: List[str] = None) -> Tuple[bool, str]:
        """
        Run a phase script and return success status.

        Args:
            script_name: Name of the script to run
            extra_args: Additional arguments to pass to the script

        Returns:
            Tuple of (success, output)
        """
        script_path = self.scripts_dir / script_name
        cmd = ["python3", str(script_path), str(self.data_model_dir)]

        if extra_args:
            cmd.extend(extra_args)

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout per phase
            )

            output = result.stdout + result.stderr
            success = result.returncode == 0

            return success, output

        except subprocess.TimeoutExpired:
            return False, "Script timed out after 10 minutes"
        except Exception as e:
            return False, f"Error running script: {e}"

    def confirm_phase(self, phase_num: int, phase_name: str, phase_desc: str = "") -> bool:
        """
        Ask user to confirm proceeding with a phase.

        Args:
            phase_num: Phase number
            phase_name: Phase name
            phase_desc: Optional description

        Returns:
            True if user confirms, False otherwise
        """
        if self.auto_mode:
            return True

        print(f"\n{'='*80}")
        print(f"PHASE {phase_num}: {phase_name}")
        print(f"{'='*80}")

        if phase_desc:
            print(phase_desc)

        response = input("\nProceed with this phase? (yes/no): ").strip().lower()
        return response == "yes"

    def run_phase(self, phase_num: int, phase_name: str, script_name: str) -> bool:
        """
        Run a single phase with confirmation and error handling.

        Args:
            phase_num: Phase number
            phase_name: Phase name
            script_name: Script filename to run

        Returns:
            True if successful, False otherwise
        """
        # Skip if starting later
        if phase_num < self.start_at:
            print(f"\nPhase {phase_num} ({phase_name}): SKIPPED (--start-at {self.start_at})")
            return True

        # Confirm
        if not self.confirm_phase(phase_num, phase_name):
            print(f"Phase {phase_num} cancelled by user")
            return False

        # Prepare args
        extra_args = []
        if phase_num in [2, 5] and self.dry_run:  # Upload phases support dry-run
            extra_args.append("--dry-run")

        # Run
        print(f"\nRunning Phase {phase_num}: {phase_name}...")
        print(f"{'='*80}")

        success, output = self.run_script(script_name, extra_args)

        # Show output
        print(output)

        if success:
            self.completed_phases.append(phase_num)
            print(f"\n✅ Phase {phase_num} completed successfully")
        else:
            self.failed_phase = (phase_num, phase_name)
            print(f"\n❌ Phase {phase_num} failed")

        return success

    def run_all(self) -> bool:
        """
        Run all phases in sequence.

        Returns:
            True if all phases completed successfully
        """
        print(f"\n{'='*80}")
        print("AUTOMATED DOSS DATA UPLOAD - MASTER ORCHESTRATION")
        print(f"{'='*80}")
        print(f"Data Model: {self.data_model_dir}")
        print(f"Mode: {'Automatic' if self.auto_mode else 'Interactive'}")
        if self.start_at > 1:
            print(f"Starting at: Phase {self.start_at}")
        if self.dry_run:
            print(f"Dry-run: Enabled (no actual uploads)")
        print(f"{'='*80}\n")

        start_time = datetime.now()

        # Run each phase
        for phase_num, phase_name, script_name in PHASES:
            success = self.run_phase(phase_num, phase_name, script_name)

            if not success:
                break

            # Brief pause between phases
            if not self.auto_mode and phase_num < len(PHASES):
                input("\nPress Enter to continue to next phase...")

        # Generate final summary
        end_time = datetime.now()
        duration = end_time - start_time

        print(f"\n{'='*80}")
        print("FINAL SUMMARY")
        print(f"{'='*80}")
        print(f"Total time: {duration}")
        print(f"Completed phases: {len(self.completed_phases)}/{len(PHASES)}")

        for phase_num, phase_name, _ in PHASES:
            if phase_num < self.start_at:
                print(f"  Phase {phase_num} ({phase_name}): SKIPPED")
            elif phase_num in self.completed_phases:
                print(f"  Phase {phase_num} ({phase_name}): ✅ SUCCESS")
            else:
                print(f"  Phase {phase_num} ({phase_name}): ❌ FAILED or NOT RUN")

        if self.failed_phase:
            phase_num, phase_name = self.failed_phase
            print(f"\n❌ Workflow stopped at Phase {phase_num}: {phase_name}")
            print(f"\nTo resume from this phase, run:")
            print(f"  python3 {Path(__file__).name} {self.data_model_dir} --start-at {phase_num}")
            return False
        else:
            print(f"\n✅ All phases completed successfully!")
            return True


def main():
    # Parse arguments
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    data_model_dir = Path(sys.argv[1])
    auto_mode = "--auto" in sys.argv
    dry_run = "--dry-run" in sys.argv

    # Parse --start-at
    start_at = 1
    for i, arg in enumerate(sys.argv):
        if arg == "--start-at" and i + 1 < len(sys.argv):
            try:
                start_at = int(sys.argv[i + 1])
                if start_at < 1 or start_at > len(PHASES):
                    print(f"Error: --start-at must be between 1 and {len(PHASES)}")
                    sys.exit(1)
            except ValueError:
                print(f"Error: --start-at requires a number")
                sys.exit(1)

    if not data_model_dir.exists():
        print(f"Error: Directory not found: {data_model_dir}")
        sys.exit(1)

    # Run orchestration
    orchestrator = MasterOrchestrator(
        data_model_dir=data_model_dir,
        auto_mode=auto_mode,
        start_at=start_at,
        dry_run=dry_run
    )

    success = orchestrator.run_all()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
