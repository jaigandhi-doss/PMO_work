#!/usr/bin/env python3
"""
Post-processing script to consolidate workflow extraction JSONs into master CSVs.

This script processes workflow extraction directories and creates:
1. actions_master.csv - One row per action with basic action information
2. action_steps_master.csv - One row per action step with basic step information
"""

import os
import sys
import json
import csv
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import argparse

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class WorkflowConsolidator:
    """Consolidates multiple workflow extraction directories into master CSVs."""

    def __init__(self, extraction_dirs: List[str], output_dir: str = "."):
        """
        Initialize the consolidator.

        Args:
            extraction_dirs: List of paths to workflow extraction directories
            output_dir: Directory to write output CSVs
        """
        self.extraction_dirs = [Path(d) for d in extraction_dirs]
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)

        self.stats = {
            "directories_processed": 0,
            "actions_processed": 0,
            "steps_processed": 0,
            "errors": []
        }

    def process_all_extractions(self):
        """Process all extraction directories and generate master CSVs."""
        logger.info(f"Processing {len(self.extraction_dirs)} extraction directories")

        all_actions = []
        all_steps = []

        for extraction_dir in self.extraction_dirs:
            if not extraction_dir.exists():
                logger.warning(f"Directory not found: {extraction_dir}")
                self.stats["errors"].append(f"Directory not found: {extraction_dir}")
                continue

            logger.info(f"Processing: {extraction_dir.name}")

            try:
                actions, steps = self._process_extraction_directory(extraction_dir)
                all_actions.extend(actions)
                all_steps.extend(steps)
                self.stats["directories_processed"] += 1
            except Exception as e:
                logger.error(f"Error processing {extraction_dir}: {e}")
                self.stats["errors"].append(f"{extraction_dir.name}: {str(e)}")

        # Generate master CSVs
        logger.info(f"Generating master CSVs with {len(all_actions)} actions and {len(all_steps)} steps")

        actions_csv = self.output_dir / "actions_master.csv"
        steps_csv = self.output_dir / "action_steps_master.csv"

        self._write_actions_csv(all_actions, actions_csv)
        self._write_steps_csv(all_steps, steps_csv)

        # Generate summary
        self._write_summary()

        logger.info(f"Consolidation complete!")
        logger.info(f"Actions CSV: {actions_csv}")
        logger.info(f"Steps CSV: {steps_csv}")

        return actions_csv, steps_csv

    def _process_extraction_directory(self, extraction_dir: Path) -> tuple[List[Dict], List[Dict]]:
        """
        Process a single extraction directory.

        Returns:
            Tuple of (actions_list, steps_list)
        """
        actions = []
        steps = []

        # Look for action_index.json
        action_index_path = extraction_dir / "action_index.json"
        action_jsons_dir = extraction_dir / "action_jsons"

        if not action_index_path.exists():
            logger.warning(f"No action_index.json found in {extraction_dir.name}")
            return actions, steps

        # Load action index
        with open(action_index_path, 'r') as f:
            action_index = json.load(f)

        # Process each action
        for action_summary in action_index:
            action_id = action_summary.get("id")
            action_filename = action_summary.get("filename")

            if not action_filename:
                logger.warning(f"No filename for action {action_id}")
                continue

            # Load full action JSON
            action_json_path = action_jsons_dir / action_filename
            if not action_json_path.exists():
                logger.warning(f"Action JSON not found: {action_json_path}")
                continue

            with open(action_json_path, 'r') as f:
                action_data = json.load(f)

            # Extract action-level data
            action_row = self._extract_action_data(action_data, extraction_dir.name)
            actions.append(action_row)
            self.stats["actions_processed"] += 1

            # Extract step-level data
            action_steps = self._extract_steps_data(action_data, extraction_dir.name)
            steps.extend(action_steps)
            self.stats["steps_processed"] += len(action_steps)

        return actions, steps

    def _extract_action_data(self, action_data: Dict[str, Any], source_extraction: str) -> Dict[str, Any]:
        """Extract action-level information for CSV row."""
        workflow = action_data.get("workflow", {})
        organization = workflow.get("organization", {})

        # Count triggers
        trigger_counts = {
            "auto": 1 if action_data.get("autoTrigger") else 0,
            "manual": len(action_data.get("manualTriggers", [])),
            "frequency": len(action_data.get("frequencyTriggers", [])),
            "api": 1 if action_data.get("apiTrigger") else 0
        }

        # Get primary trigger type
        trigger_type = "none"
        if trigger_counts["auto"]:
            auto_trigger = action_data.get("autoTrigger", {})
            trigger_type = f"auto:{auto_trigger.get('type', 'unknown')}"
        elif trigger_counts["manual"]:
            trigger_type = "manual"
        elif trigger_counts["frequency"]:
            trigger_type = "frequency"
        elif trigger_counts["api"]:
            trigger_type = "api"

        # Get trigger status and validation
        trigger_status = "N/A"
        trigger_validation_errors = 0
        if action_data.get("autoTrigger"):
            trigger_status = action_data["autoTrigger"].get("status", "unknown")
            trigger_validation_errors = len(action_data["autoTrigger"].get("validationMessages", []))

        return {
            "source_extraction": source_extraction,
            "organization_id": organization.get("id", ""),
            "organization_name": organization.get("name", ""),
            "workflow_id": workflow.get("id", ""),
            "workflow_name": workflow.get("name", ""),
            "action_id": action_data.get("id", ""),
            "action_name": action_data.get("name", ""),
            "action_slug": action_data.get("slug", ""),
            "action_description": action_data.get("description", ""),
            "action_status": action_data.get("status", ""),
            "action_order": action_data.get("order", ""),
            "alert_slack": action_data.get("alertSlack", False),
            "show_notification": action_data.get("showNotification", False),
            "trigger_type": trigger_type,
            "trigger_status": trigger_status,
            "trigger_validation_errors": trigger_validation_errors,
            "auto_triggers": trigger_counts["auto"],
            "manual_triggers": trigger_counts["manual"],
            "frequency_triggers": trigger_counts["frequency"],
            "api_triggers": trigger_counts["api"],
            "total_steps": len(action_data.get("steps", [])),
            "datastore_variables": len(action_data.get("datastoreVariables", []))
        }

    def _extract_steps_data(self, action_data: Dict[str, Any], source_extraction: str) -> List[Dict[str, Any]]:
        """Extract step-level information for CSV rows."""
        steps = []
        workflow = action_data.get("workflow", {})
        organization = workflow.get("organization", {})

        for step in action_data.get("steps", []):
            # Extract table references from selectionsData
            selections_data = step.get("selectionsData", {})
            slugified_data = step.get("slugifiedSelectionsData", {})

            table_id = selections_data.get("tableId", "")
            table_slug = slugified_data.get("tableId", "")

            # Get validation messages
            validation_messages = step.get("validationMessages", [])
            validation_errors = sum(1 for msg in validation_messages if msg.get("type") == "ERROR")
            validation_warnings = sum(1 for msg in validation_messages if msg.get("type") == "WARNING")

            # Check if step has nested structures
            has_action_step_group = step.get("actionStepGroup") is not None
            has_integration = step.get("integration") is not None

            integration_type = ""
            if has_integration:
                integration = step.get("integration", {})
                integration_type = integration.get("type", "")

            step_row = {
                "source_extraction": source_extraction,
                "organization_id": organization.get("id", ""),
                "organization_name": organization.get("name", ""),
                "workflow_id": workflow.get("id", ""),
                "workflow_name": workflow.get("name", ""),
                "action_id": action_data.get("id", ""),
                "action_name": action_data.get("name", ""),
                "action_slug": action_data.get("slug", ""),
                "step_id": step.get("id", ""),
                "step_name": step.get("name", ""),
                "step_slug": step.get("slug", ""),
                "step_order": step.get("order", ""),
                "step_type": step.get("type", ""),
                "step_status": step.get("status", ""),
                "table_id": table_id,
                "table_slug": table_slug,
                "has_action_step_group": has_action_step_group,
                "has_integration": has_integration,
                "integration_type": integration_type,
                "validation_errors": validation_errors,
                "validation_warnings": validation_warnings,
                "validation_messages": "; ".join([msg.get("message", "") for msg in validation_messages])
            }

            steps.append(step_row)

        return steps

    def _write_actions_csv(self, actions: List[Dict[str, Any]], output_file: Path):
        """Write actions master CSV."""
        if not actions:
            logger.warning("No actions to write")
            return

        fieldnames = [
            "source_extraction",
            "organization_id",
            "organization_name",
            "workflow_id",
            "workflow_name",
            "action_id",
            "action_name",
            "action_slug",
            "action_description",
            "action_status",
            "action_order",
            "alert_slack",
            "show_notification",
            "trigger_type",
            "trigger_status",
            "trigger_validation_errors",
            "auto_triggers",
            "manual_triggers",
            "frequency_triggers",
            "api_triggers",
            "total_steps",
            "datastore_variables"
        ]

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(actions)

        logger.info(f"Wrote {len(actions)} actions to {output_file}")

    def _write_steps_csv(self, steps: List[Dict[str, Any]], output_file: Path):
        """Write action steps master CSV."""
        if not steps:
            logger.warning("No steps to write")
            return

        fieldnames = [
            "source_extraction",
            "organization_id",
            "organization_name",
            "workflow_id",
            "workflow_name",
            "action_id",
            "action_name",
            "action_slug",
            "step_id",
            "step_name",
            "step_slug",
            "step_order",
            "step_type",
            "step_status",
            "table_id",
            "table_slug",
            "has_action_step_group",
            "has_integration",
            "integration_type",
            "validation_errors",
            "validation_warnings",
            "validation_messages"
        ]

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(steps)

        logger.info(f"Wrote {len(steps)} steps to {output_file}")

    def _write_summary(self):
        """Write a summary of the consolidation."""
        summary_file = self.output_dir / "consolidation_summary.txt"

        lines = []
        lines.append("Workflow Extraction Consolidation Summary")
        lines.append("=" * 60)
        lines.append(f"Timestamp: {datetime.now().isoformat()}")
        lines.append(f"Directories Processed: {self.stats['directories_processed']}")
        lines.append(f"Actions Processed: {self.stats['actions_processed']}")
        lines.append(f"Steps Processed: {self.stats['steps_processed']}")
        lines.append("")

        if self.stats["errors"]:
            lines.append(f"Errors: {len(self.stats['errors'])}")
            for error in self.stats["errors"]:
                lines.append(f"  - {error}")
            lines.append("")

        lines.append("Extraction Directories:")
        for extraction_dir in self.extraction_dirs:
            lines.append(f"  - {extraction_dir.name}")

        with open(summary_file, 'w') as f:
            f.write('\n'.join(lines))

        logger.info(f"Summary written to {summary_file}")


def find_extraction_directories(base_path: str) -> List[str]:
    """
    Find all workflow extraction directories in a base path.

    Looks for directories containing action_index.json files.
    """
    base = Path(base_path)
    if not base.exists():
        logger.error(f"Base path does not exist: {base_path}")
        return []

    extraction_dirs = []

    # If base path itself is an extraction directory
    if (base / "action_index.json").exists():
        extraction_dirs.append(str(base))
        return extraction_dirs

    # Search subdirectories
    for item in base.iterdir():
        if item.is_dir() and (item / "action_index.json").exists():
            extraction_dirs.append(str(item))

    return sorted(extraction_dirs)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Consolidate workflow extraction JSONs into master CSVs"
    )
    parser.add_argument(
        "extraction_path",
        help="Path to extraction directory or parent directory containing multiple extractions"
    )
    parser.add_argument(
        "-o", "--output-dir",
        default="./consolidated_output",
        help="Output directory for master CSVs (default: ./consolidated_output)"
    )
    parser.add_argument(
        "-d", "--dirs",
        nargs="+",
        help="Specific extraction directories to process (overrides auto-discovery)"
    )

    args = parser.parse_args()

    # Find extraction directories
    if args.dirs:
        extraction_dirs = args.dirs
    else:
        extraction_dirs = find_extraction_directories(args.extraction_path)

    if not extraction_dirs:
        logger.error("No extraction directories found")
        logger.error("Make sure directories contain action_index.json files")
        sys.exit(1)

    logger.info(f"Found {len(extraction_dirs)} extraction directories")

    # Create consolidator and process
    consolidator = WorkflowConsolidator(extraction_dirs, args.output_dir)
    consolidator.process_all_extractions()

    # Print summary
    print("\n" + "=" * 60)
    print("Consolidation Summary")
    print("=" * 60)
    print(f"Directories Processed: {consolidator.stats['directories_processed']}")
    print(f"Actions Processed: {consolidator.stats['actions_processed']}")
    print(f"Steps Processed: {consolidator.stats['steps_processed']}")
    if consolidator.stats["errors"]:
        print(f"Errors: {len(consolidator.stats['errors'])}")
    print("=" * 60)


if __name__ == "__main__":
    main()
