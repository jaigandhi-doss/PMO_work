#!/usr/bin/env python3
"""
Enhanced action extraction script that properly handles action step groups.
This extracts complete action details including nested steps within branches and maps.
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

# Add src directory to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(project_root, 'src'))

from doss_workflows import WorkflowAPI, DossAPIConfig, get_auth_token

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('enhanced_action_extraction.log')
    ]
)
logger = logging.getLogger(__name__)


class EnhancedActionExtractor:
    """Extracts complete action details including action step groups."""

    def __init__(self, api: WorkflowAPI, output_dir: str = "./enhanced_action_jsons"):
        self.api = api
        self.base_output_dir = Path(output_dir)
        self.output_dir = self.base_output_dir  # Will be updated with org name
        self.json_dir = None  # Will be set up after getting org name
        self.org_name = None
        self.org_id = None
        self.extraction_timestamp = datetime.now()
        self.stats = {
            "organization_name": "",
            "organization_id": "",
            "extraction_timestamp": "",
            "workflows_processed": 0,
            "actions_found": 0,
            "actions_downloaded": 0,
            "branch_steps": 0,
            "map_steps": 0,
            "action_step_groups": 0,
            "nested_steps": 0,
            "triggers": {
                "auto": 0,
                "manual": 0,
                "frequency": 0,
                "api": 0
            },
            "errors": []
        }

    def setup_output_directories(self, org_name: str, org_id: str):
        """Set up the output directory structure using org name and timestamp."""
        # Clean org name for filesystem
        safe_org_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in org_name)
        safe_org_name = safe_org_name.strip()

        # Create main output directory with org name and timestamp
        timestamp = self.extraction_timestamp.strftime("%Y%m%d_%H%M%S")
        self.output_dir = self.base_output_dir / f"{safe_org_name}_Actions_{timestamp}"
        self.output_dir.mkdir(exist_ok=True, parents=True)

        # Create subdirectory for JSON files
        self.json_dir = self.output_dir / "action_jsons"
        self.json_dir.mkdir(exist_ok=True)

        # Update stats
        self.org_name = org_name
        self.org_id = org_id
        self.stats["organization_name"] = org_name
        self.stats["organization_id"] = org_id
        self.stats["extraction_timestamp"] = self.extraction_timestamp.isoformat()

        logger.info(f"Output directory created: {self.output_dir}")
        logger.info(f"JSON files will be saved in: {self.json_dir}")

    def get_action_step_groups(self, action_step_id: str) -> List[Dict[str, Any]]:
        """Get action step groups for a branch/map step."""
        query = """
        query actionStepGroups($actionStepId: ID!) {
          actionStepGroups(actionStepId: $actionStepId) {
            id
            name
            slug
            order
            validationMessages {
              id
              message
              type
            }
            actionSteps {
              id
              name
              slug
              order
              type
              status
              selectionsData
              slugifiedSelectionsData
              outputSchema
              validationMessages {
                id
                message
                type
              }
              actionStepGroup {
                id
                name
              }
              integration {
                id
                type
                metadata
              }
            }
          }
        }
        """

        try:
            result = self.api.execute_query(query, {"actionStepId": action_step_id})
            groups = result.get("actionStepGroups", [])

            # Process nested steps within groups
            for group in groups:
                nested_steps = group.get("actionSteps", [])

                # Recursively get groups for nested branch/map steps
                for step in nested_steps:
                    if step["type"] in ["BRANCH", "MAP"]:
                        step["actionStepGroups"] = self.get_action_step_groups(step["id"])

            return groups
        except Exception as e:
            logger.error(f"Failed to get action step groups for {action_step_id}: {e}")
            self.stats["errors"].append(f"ActionStepGroups {action_step_id}: {str(e)}")
            return []

    def get_complete_action(self, action_id: str) -> Optional[Dict[str, Any]]:
        """Get complete action details including all nested structures."""
        query = """
        query getCompleteAction($actionId: ID!) {
          action(actionId: $actionId) {
            id
            name
            slug
            description
            status
            order
            alertSlack
            showNotification
            workflow {
              id
              name
              organization {
                id
                name
              }
            }
            autoTrigger {
              id
              type
              status
              triggerMetadata
              filterExpression
              validationMessages {
                id
                message
                type
              }
            }
            manualTriggers {
              id
              name
              buttons {
                id
                name
                parentWorkspace {
                  id
                  table {
                    id
                    name
                  }
                  tableRow {
                    id
                    name
                  }
                }
              }
            }
            apiTrigger {
              id
              requestSchema
            }
            frequencyTriggers {
              id
              repeatNumber
              repeatUnit
              daysOfWeek
              startAt
            }
            steps {
              id
              name
              slug
              order
              type
              status
              selectionsData
              slugifiedSelectionsData
              outputSchema
              validationMessages {
                id
                message
                type
              }
              actionStepGroup {
                id
                name
              }
              integration {
                id
                type
                metadata
              }
            }
            datastoreVariables {
              id
              name
              description
              type
              defaultValue
            }
          }
        }
        """

        try:
            result = self.api.execute_query(query, {"actionId": action_id})
            action = result.get("action")

            if not action:
                return None

            # For each branch/map step, get the action step groups
            for step in action.get("steps", []):
                if step["type"] in ["BRANCH", "MAP"]:
                    step["actionStepGroups"] = self.get_action_step_groups(step["id"])

                    # Update statistics
                    if step["type"] == "BRANCH":
                        self.stats["branch_steps"] += 1
                    else:
                        self.stats["map_steps"] += 1

                    self.stats["action_step_groups"] += len(step.get("actionStepGroups", []))

                    # Count nested steps
                    for group in step.get("actionStepGroups", []):
                        self.stats["nested_steps"] += len(group.get("actionSteps", []))

            # Update trigger statistics
            if action.get("autoTrigger"):
                self.stats["triggers"]["auto"] += 1
            if action.get("manualTriggers"):
                self.stats["triggers"]["manual"] += len(action["manualTriggers"])
            if action.get("frequencyTriggers"):
                self.stats["triggers"]["frequency"] += len(action["frequencyTriggers"])
            if action.get("apiTrigger"):
                self.stats["triggers"]["api"] += 1

            return action

        except Exception as e:
            logger.error(f"Failed to get complete action for {action_id}: {e}")
            self.stats["errors"].append(f"Action {action_id}: {str(e)}")
            return None

    def process_action(self, action_summary: Dict[str, Any], workflow_name: str) -> Dict[str, Any]:
        """Process a single action and extract complete details."""
        action_id = action_summary["id"]
        action_name = action_summary.get("name", "Unknown")

        logger.info(f"Processing action: {action_name} ({action_id})")

        # Get complete action details
        complete_action = self.get_complete_action(action_id)

        if complete_action:
            # Save the complete action JSON in the json subdirectory
            filename = f"{action_id}.json"
            filepath = self.json_dir / filename
            with open(filepath, "w") as f:
                json.dump(complete_action, f, indent=2)

            self.stats["actions_downloaded"] += 1
            logger.info(f"  Saved complete action: {filename}")

            # Analyze the action
            analysis = self.analyze_complete_action(complete_action)

            return {
                "id": action_id,
                "name": action_name,
                "workflow": workflow_name,
                "filename": filename,
                "analysis": analysis
            }

        return {
            "id": action_id,
            "name": action_name,
            "workflow": workflow_name,
            "error": "Failed to extract complete action"
        }

    def analyze_complete_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a complete action structure."""
        analysis = {
            "total_steps": len(action.get("steps", [])),
            "branch_steps": 0,
            "map_steps": 0,
            "action_step_groups": 0,
            "nested_steps": 0,
            "step_types": {},
            "triggers": {
                "auto": action.get("autoTrigger") is not None,
                "manual": len(action.get("manualTriggers", [])),
                "frequency": len(action.get("frequencyTriggers", [])),
                "api": action.get("apiTrigger") is not None
            },
            "has_nested_structures": False,
            "max_nesting_depth": 0
        }

        # Analyze steps
        for step in action.get("steps", []):
            step_type = step.get("type", "UNKNOWN")
            analysis["step_types"][step_type] = analysis["step_types"].get(step_type, 0) + 1

            if step_type == "BRANCH":
                analysis["branch_steps"] += 1
            elif step_type == "MAP":
                analysis["map_steps"] += 1

            # Count action step groups
            if "actionStepGroups" in step:
                analysis["has_nested_structures"] = True
                analysis["action_step_groups"] += len(step["actionStepGroups"])

                for group in step["actionStepGroups"]:
                    analysis["nested_steps"] += len(group.get("actionSteps", []))

                    # Check for deeper nesting
                    analysis["max_nesting_depth"] = max(
                        analysis["max_nesting_depth"],
                        self.calculate_nesting_depth(group, 1)
                    )

        return analysis

    def calculate_nesting_depth(self, group: Dict[str, Any], current_depth: int) -> int:
        """Calculate the maximum nesting depth in an action step group."""
        max_depth = current_depth

        for step in group.get("actionSteps", []):
            if "actionStepGroups" in step:
                for nested_group in step["actionStepGroups"]:
                    depth = self.calculate_nesting_depth(nested_group, current_depth + 1)
                    max_depth = max(max_depth, depth)

        return max_depth

    def extract_all_actions(self, org_id: str):
        """Extract all actions with complete details from an organization."""
        logger.info(f"Starting enhanced extraction for organization: {org_id}")

        # First, get organization details to set up proper output directories
        org_data = self.api.get_organization(org_id)
        if org_data and "organization" in org_data:
            org_name = org_data["organization"].get("name", f"Organization_{org_id}")
        else:
            org_name = f"Organization_{org_id}"

        # Set up output directories with org name
        self.setup_output_directories(org_name, org_id)

        # Get all workflows
        workflows = self.api.list_workflows(org_id)
        logger.info(f"Found {len(workflows)} workflows for organization: {org_name}")

        all_actions = []

        # Process each workflow
        with ThreadPoolExecutor(max_workers=3) as executor:  # Reduced workers to avoid rate limits
            for workflow in workflows:
                self.stats["workflows_processed"] += 1
                workflow_name = workflow.get("name", "Unknown")

                logger.info(f"Processing workflow: {workflow_name}")

                # Get workflow details with actions
                workflow_detail = self.api.get_workflow_detail(workflow["id"])

                if workflow_detail:
                    actions = workflow_detail.get("actions", [])
                    self.stats["actions_found"] += len(actions)

                    # Process actions sequentially to avoid overwhelming the API
                    for action in actions:
                        try:
                            result = self.process_action(action, workflow_name)
                            all_actions.append(result)
                        except Exception as e:
                            logger.error(f"Error processing action {action['id']}: {e}")

        return all_actions

    def generate_enhanced_report(self, actions: List[Dict[str, Any]]):
        """Generate an enhanced report with nested structure details."""
        report = []
        report.append("# Enhanced Action Extraction Report\n\n")
        report.append(f"Organization: {self.org_name} (ID: {self.org_id})\n")
        report.append(f"Extraction Date: {self.extraction_timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n\n")

        report.append("## Summary Statistics\n\n")
        report.append(f"- Workflows Processed: {self.stats['workflows_processed']}\n")
        report.append(f"- Actions Found: {self.stats['actions_found']}\n")
        report.append(f"- Actions Downloaded: {self.stats['actions_downloaded']}\n")
        report.append(f"- Branch Steps: {self.stats['branch_steps']}\n")
        report.append(f"- Map Steps: {self.stats['map_steps']}\n")
        report.append(f"- Action Step Groups: {self.stats['action_step_groups']}\n")
        report.append(f"- Nested Steps: {self.stats['nested_steps']}\n\n")

        report.append("## Trigger Statistics\n\n")
        for trigger_type, count in self.stats["triggers"].items():
            report.append(f"- {trigger_type.title()}: {count}\n")
        report.append("\n")

        # Actions with nested structures
        report.append("## Actions with Nested Structures\n\n")
        nested_actions = [
            a for a in actions
            if "analysis" in a and a["analysis"].get("has_nested_structures")
        ]

        for action in nested_actions:
            analysis = action["analysis"]
            report.append(f"### {action['name']}\n")
            report.append(f"- Workflow: {action['workflow']}\n")
            report.append(f"- Branch Steps: {analysis['branch_steps']}\n")
            report.append(f"- Map Steps: {analysis['map_steps']}\n")
            report.append(f"- Action Step Groups: {analysis['action_step_groups']}\n")
            report.append(f"- Nested Steps: {analysis['nested_steps']}\n")
            report.append(f"- Max Nesting Depth: {analysis['max_nesting_depth']}\n\n")

        # Step type distribution
        step_types = {}
        for action in actions:
            if "analysis" in action:
                for step_type, count in action["analysis"].get("step_types", {}).items():
                    step_types[step_type] = step_types.get(step_type, 0) + count

        report.append("## Step Type Distribution\n\n")
        for step_type, count in sorted(step_types.items(), key=lambda x: x[1], reverse=True):
            report.append(f"- {step_type}: {count}\n")
        report.append("\n")

        # Errors
        if self.stats["errors"]:
            report.append("## Errors\n\n")
            for error in self.stats["errors"][:10]:  # Limit to first 10 errors
                report.append(f"- {error}\n")
            if len(self.stats["errors"]) > 10:
                report.append(f"... and {len(self.stats['errors']) - 10} more errors\n")
            report.append("\n")

        # Save all summary files in the main directory (not in json subdirectory)
        # Save report
        report_path = self.output_dir / "extraction_report.md"
        with open(report_path, "w") as f:
            f.write("".join(report))

        # Save action index
        index_path = self.output_dir / "action_index.json"
        with open(index_path, "w") as f:
            json.dump(actions, f, indent=2)

        # Save statistics
        stats_path = self.output_dir / "extraction_statistics.json"
        with open(stats_path, "w") as f:
            json.dump(self.stats, f, indent=2)

        # Save a summary text file for quick overview
        summary_path = self.output_dir / "summary.txt"
        with open(summary_path, "w") as f:
            f.write(f"Extraction Summary for {self.org_name}\n")
            f.write("=" * 50 + "\n")
            f.write(f"Date: {self.extraction_timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Organization ID: {self.org_id}\n")
            f.write(f"Workflows: {self.stats['workflows_processed']}\n")
            f.write(f"Actions: {self.stats['actions_found']}\n")
            f.write(f"Downloaded: {self.stats['actions_downloaded']}\n")
            f.write(f"Branch Steps: {self.stats['branch_steps']}\n")
            f.write(f"Map Steps: {self.stats['map_steps']}\n")
            f.write(f"Action Step Groups: {self.stats['action_step_groups']}\n")
            f.write(f"Nested Steps: {self.stats['nested_steps']}\n")
            f.write(f"Errors: {len(self.stats['errors'])}\n")

        logger.info(f"Report saved to: {report_path}")
        logger.info(f"Action index saved to: {index_path}")
        logger.info(f"Statistics saved to: {stats_path}")

        return "".join(report)


def main():
    """Main extraction function."""
    # Get auth token
    auth_token = get_auth_token()

    # Get organization ID from command line or use default
    org_id = sys.argv[1] if len(sys.argv) > 1 else "b70991b4-e31d-4a19-b3bc-f62e58eb3653"

    # Create base output directory (extractions folder)
    output_base_dir = "./workflow_extractions"

    # Create API client
    config = DossAPIConfig(
        auth_token=auth_token,
        api_url="https://api-admin.doss.com/graphql",
        organization_id=org_id
    )
    api = WorkflowAPI(config)

    # Create extractor with base directory
    extractor = EnhancedActionExtractor(api, output_base_dir)

    # Extract all actions (this will set up proper directories)
    actions = extractor.extract_all_actions(org_id)

    # Generate report
    report = extractor.generate_enhanced_report(actions)

    print("\n" + "="*60)
    print(report)
    print("="*60)
    print(f"\nEnhanced extraction complete! Files saved to: {extractor.output_dir}")
    print(f"Total actions with nested structures: {extractor.stats['action_step_groups']}")
    print(f"Total nested steps extracted: {extractor.stats['nested_steps']}")


if __name__ == "__main__":
    main()