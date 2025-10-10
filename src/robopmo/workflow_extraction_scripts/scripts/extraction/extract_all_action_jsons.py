#!/usr/bin/env python3
"""
Script to extract and download all action JSON files from a DOSS organization.
Following the pattern that worked well for table extraction.
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
import time

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from doss_workflows import WorkflowAPI, DossAPIConfig, get_auth_token

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('action_extraction.log')
    ]
)
logger = logging.getLogger(__name__)


class ActionJSONExtractor:
    """Extracts all action JSON files from a DOSS organization."""

    def __init__(self, api: WorkflowAPI, output_dir: str = "./action_jsons"):
        self.api = api
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        self.stats = {
            "workflows_processed": 0,
            "actions_found": 0,
            "actions_downloaded": 0,
            "steps_analyzed": 0,
            "triggers_found": {
                "auto": 0,
                "manual": 0,
                "frequency": 0,
                "api": 0
            },
            "errors": []
        }

    def download_action_json(self, action_id: str) -> Optional[Dict[str, Any]]:
        """Download complete JSON for an action."""
        query = """
        query downloadActionJson($actionId: ID!) {
          downloadActionJson(actionId: $actionId)
        }
        """

        try:
            result = self.api.execute_query(query, {"actionId": action_id})
            if result and "downloadActionJson" in result:
                json_data = result["downloadActionJson"]
                # Check if it's already a dict or needs parsing
                if isinstance(json_data, str):
                    return json.loads(json_data) if json_data else None
                elif isinstance(json_data, dict):
                    return json_data
                else:
                    logger.warning(f"Unexpected data type for action {action_id}: {type(json_data)}")
                    return None
        except Exception as e:
            logger.error(f"Failed to download action JSON for {action_id}: {e}")
            self.stats["errors"].append(f"Action {action_id}: {str(e)}")
            return None

    def get_enhanced_action_detail(self, action_id: str) -> Optional[Dict[str, Any]]:
        """Get enhanced action details including all triggers and step details."""
        query = """
        query getActionDetail($actionId: ID!) {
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
                slug
                order
                actionSteps {
                  id
                  name
                  slug
                  order
                  type
                  status
                  selectionsData
                }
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
            return result.get("action")
        except Exception as e:
            logger.error(f"Failed to get enhanced action detail for {action_id}: {e}")
            return None

    def process_action(self, action_summary: Dict[str, Any], workflow_name: str) -> Dict[str, Any]:
        """Process a single action and download its JSON."""
        action_id = action_summary["id"]
        action_name = action_summary.get("name", "Unknown")

        logger.info(f"Processing action: {action_name} ({action_id})")

        # Download the complete JSON
        action_json = self.download_action_json(action_id)

        if action_json:
            # Save the raw JSON
            filename = f"{action_id}.json"
            filepath = self.output_dir / filename
            with open(filepath, "w") as f:
                json.dump(action_json, f, indent=2)

            self.stats["actions_downloaded"] += 1
            logger.info(f"  Saved: {filename}")

            # Analyze the action structure
            analysis = self.analyze_action_json(action_json)

            return {
                "id": action_id,
                "name": action_name,
                "workflow": workflow_name,
                "filename": filename,
                "analysis": analysis
            }
        else:
            # Try enhanced detail query as fallback
            enhanced_detail = self.get_enhanced_action_detail(action_id)
            if enhanced_detail:
                filename = f"{action_id}_detail.json"
                filepath = self.output_dir / filename
                with open(filepath, "w") as f:
                    json.dump(enhanced_detail, f, indent=2)

                logger.info(f"  Saved enhanced detail: {filename}")
                analysis = self.analyze_action_detail(enhanced_detail)

                return {
                    "id": action_id,
                    "name": action_name,
                    "workflow": workflow_name,
                    "filename": filename,
                    "analysis": analysis,
                    "type": "enhanced_detail"
                }

        return {
            "id": action_id,
            "name": action_name,
            "workflow": workflow_name,
            "error": "Failed to download"
        }

    def analyze_action_json(self, action_json: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze an action JSON to extract key information."""
        analysis = {
            "triggers": {
                "auto": None,
                "manual": [],
                "frequency": [],
                "api": None
            },
            "steps": {
                "count": 0,
                "types": {},
                "with_branches": 0,
                "with_integrations": 0
            },
            "variables": [],
            "references": {
                "tables": set(),
                "forms": set()
            }
        }

        # Analyze triggers
        if action_json.get("autoTrigger"):
            trigger = action_json["autoTrigger"]
            analysis["triggers"]["auto"] = {
                "type": trigger.get("type"),
                "metadata": trigger.get("triggerMetadata", {})
            }
            self.stats["triggers_found"]["auto"] += 1

        if action_json.get("manualTriggers"):
            analysis["triggers"]["manual"] = len(action_json["manualTriggers"])
            self.stats["triggers_found"]["manual"] += len(action_json["manualTriggers"])

        if action_json.get("frequencyTriggers"):
            analysis["triggers"]["frequency"] = len(action_json["frequencyTriggers"])
            self.stats["triggers_found"]["frequency"] += len(action_json["frequencyTriggers"])

        if action_json.get("apiTrigger"):
            analysis["triggers"]["api"] = True
            self.stats["triggers_found"]["api"] += 1

        # Analyze steps
        steps = action_json.get("steps", [])
        analysis["steps"]["count"] = len(steps)
        self.stats["steps_analyzed"] += len(steps)

        for step in steps:
            step_type = step.get("type", "UNKNOWN")
            analysis["steps"]["types"][step_type] = analysis["steps"]["types"].get(step_type, 0) + 1

            # Check for branches (nested step groups)
            if step_type == "BRANCH" or step.get("actionStepGroup"):
                analysis["steps"]["with_branches"] += 1

            # Check for integrations
            if step.get("integration"):
                analysis["steps"]["with_integrations"] += 1

            # Extract table references
            self.extract_references_from_step(step, analysis["references"])

        # Analyze variables
        if action_json.get("datastoreVariables"):
            analysis["variables"] = [
                {
                    "name": var.get("name"),
                    "type": var.get("type"),
                    "description": var.get("description")
                }
                for var in action_json["datastoreVariables"]
            ]

        # Convert sets to lists for JSON serialization
        analysis["references"]["tables"] = list(analysis["references"]["tables"])
        analysis["references"]["forms"] = list(analysis["references"]["forms"])

        return analysis

    def analyze_action_detail(self, action_detail: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze enhanced action detail structure."""
        return self.analyze_action_json(action_detail)

    def extract_references_from_step(self, step: Dict[str, Any], references: Dict[str, set]):
        """Extract table and form references from a step."""
        selections = step.get("selectionsData", {})
        slugified = step.get("slugifiedSelectionsData", {})

        # Look for table references
        if selections.get("tableId"):
            references["tables"].add(selections["tableId"])
        if slugified.get("tableId"):
            if slugified["tableId"].startswith("Table:"):
                references["tables"].add(slugified["tableId"])

        # Look for form references in trigger metadata
        if step.get("type") == "FORM_SUBMIT":
            form_id = selections.get("formId")
            if form_id:
                references["forms"].add(form_id)

        # Recursively check nested structures
        if isinstance(selections, dict):
            self.extract_references_recursive(selections, references)

    def extract_references_recursive(self, obj: Any, references: Dict[str, set], depth: int = 0):
        """Recursively extract references from nested structures."""
        if depth > 10:  # Prevent infinite recursion
            return

        if isinstance(obj, dict):
            for key, value in obj.items():
                if key in ["tableId", "TableId"] and value:
                    references["tables"].add(str(value))
                elif key in ["formId", "FormId"] and value:
                    references["forms"].add(str(value))
                else:
                    self.extract_references_recursive(value, references, depth + 1)
        elif isinstance(obj, list):
            for item in obj:
                self.extract_references_recursive(item, references, depth + 1)

    def extract_all_actions(self, org_id: str):
        """Extract all actions from an organization."""
        logger.info(f"Starting extraction for organization: {org_id}")

        # Get all workflows
        workflows = self.api.list_workflows(org_id)
        logger.info(f"Found {len(workflows)} workflows")

        all_actions = []

        # Process each workflow
        with ThreadPoolExecutor(max_workers=5) as executor:
            for workflow in workflows:
                self.stats["workflows_processed"] += 1
                workflow_name = workflow.get("name", "Unknown")

                logger.info(f"Processing workflow: {workflow_name}")

                # Get workflow details with actions
                workflow_detail = self.api.get_workflow_detail(workflow["id"])

                if workflow_detail:
                    actions = workflow_detail.get("actions", [])
                    self.stats["actions_found"] += len(actions)

                    # Process actions in parallel
                    futures = []
                    for action in actions:
                        future = executor.submit(self.process_action, action, workflow_name)
                        futures.append(future)

                    # Collect results
                    for future in as_completed(futures):
                        try:
                            result = future.result()
                            all_actions.append(result)
                        except Exception as e:
                            logger.error(f"Error processing action: {e}")

        return all_actions

    def generate_report(self, actions: List[Dict[str, Any]], org_id: str):
        """Generate a comprehensive report of the extraction."""
        report = []
        report.append("# Action Extraction Report\n\n")
        report.append(f"Organization: {org_id}\n")
        report.append(f"Extraction Date: {datetime.now().isoformat()}\n\n")

        report.append("## Summary Statistics\n\n")
        report.append(f"- Workflows Processed: {self.stats['workflows_processed']}\n")
        report.append(f"- Actions Found: {self.stats['actions_found']}\n")
        report.append(f"- Actions Downloaded: {self.stats['actions_downloaded']}\n")
        report.append(f"- Steps Analyzed: {self.stats['steps_analyzed']}\n\n")

        report.append("## Trigger Statistics\n\n")
        for trigger_type, count in self.stats["triggers_found"].items():
            report.append(f"- {trigger_type.title()}: {count}\n")
        report.append("\n")

        # Step type distribution
        step_types = {}
        for action in actions:
            if "analysis" in action and "steps" in action["analysis"]:
                for step_type, count in action["analysis"]["steps"]["types"].items():
                    step_types[step_type] = step_types.get(step_type, 0) + count

        report.append("## Step Type Distribution\n\n")
        for step_type, count in sorted(step_types.items(), key=lambda x: x[1], reverse=True):
            report.append(f"- {step_type}: {count}\n")
        report.append("\n")

        # Actions with complex features
        report.append("## Complex Actions\n\n")
        complex_actions = [
            a for a in actions
            if "analysis" in a and a["analysis"]["steps"].get("with_branches", 0) > 0
        ]
        report.append(f"Actions with branches: {len(complex_actions)}\n\n")

        # List actions with errors
        if self.stats["errors"]:
            report.append("## Errors\n\n")
            for error in self.stats["errors"]:
                report.append(f"- {error}\n")
            report.append("\n")

        # Save report
        report_path = self.output_dir / "extraction_report.md"
        with open(report_path, "w") as f:
            f.write("".join(report))

        # Save action index
        index_path = self.output_dir / "action_index.json"
        with open(index_path, "w") as f:
            json.dump(actions, f, indent=2)

        logger.info(f"Report saved to: {report_path}")
        logger.info(f"Action index saved to: {index_path}")

        return "".join(report)


def main():
    """Main extraction function."""
    # Get auth token from environment or config files
    try:
        auth_token = get_auth_token()
    except ValueError as e:
        logger.error(f"Failed to get auth token: {e}")
        logger.error("Set DOSS_AUTH_TOKEN environment variable or create DOSS_AUTH_TOKEN.txt or .env file")
        return

    # Get organization ID from command line or use default
    org_id = sys.argv[1] if len(sys.argv) > 1 else "b70991b4-e31d-4a19-b3bc-f62e58eb3653"

    # Create output directory with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = f"./action_jsons_{timestamp}"

    # Create API client
    config = DossAPIConfig(
        auth_token=auth_token,
        api_url="https://api-admin.doss.com/graphql",
        organization_id=org_id
    )
    api = WorkflowAPI(config)

    # Create extractor
    extractor = ActionJSONExtractor(api, output_dir)

    # Extract all actions
    actions = extractor.extract_all_actions(org_id)

    # Generate report
    report = extractor.generate_report(actions, org_id)

    print("\n" + "="*50)
    print(report)
    print("="*50)
    print(f"\nExtraction complete! Files saved to: {output_dir}")


if __name__ == "__main__":
    main()