#!/usr/bin/env python3
"""
Script to explore and extract detailed action step information from DOSS API.
This tests various queries to understand how to get comprehensive step details.
"""

import os
import sys
import json
import requests
from typing import Dict, Any, List, Optional
import logging
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from doss_workflows import WorkflowAPI, DossAPIConfig, get_auth_token

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class ActionStepExplorer:
    """Explorer for detailed action step information."""

    def __init__(self, api: WorkflowAPI):
        self.api = api
        self.session = api.session

    def get_action_step_detail(self, action_step_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information for a single action step."""
        query = """
        query getActionStep($actionStepId: ID!) {
          actionStep(actionStepId: $actionStepId) {
            id
            name
            slug
            order
            type
            selectionsData
            slugifiedSelectionsData
            outputSchema
            status
            inactiveReason
            statusV2
            validationMessages {
              id
              createdAt
              message
              type
            }
            action {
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
                organization {
                  id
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
                      table {
                        id
                        name
                      }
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
              datastoreVariables {
                id
                name
                description
                type
                defaultValue
              }
            }
            actionStepGroup {
              id
              name
              slug
              order
              action {
                id
              }
              parentStep {
                id
                name
                type
              }
            }
            integration {
              id
              type
              metadata
            }
            logo {
              id
              name
              storageUrl
            }
          }
        }
        """

        try:
            result = self.api.execute_query(query, {"actionStepId": action_step_id})
            return result.get("actionStep")
        except Exception as e:
            logger.error(f"Failed to get action step {action_step_id}: {e}")
            return None

    def download_action_step_json(self, action_step_id: str) -> Optional[Dict[str, Any]]:
        """Try to download the complete JSON for an action step (if such query exists)."""
        # First, let's try a downloadActionStepJson query (similar to downloadActionJson)
        query = """
        query downloadActionStepJson($actionStepId: ID!) {
          downloadActionStepJson(actionStepId: $actionStepId)
        }
        """

        try:
            result = self.api.execute_query(query, {"actionStepId": action_step_id})
            if result and "downloadActionStepJson" in result:
                json_str = result["downloadActionStepJson"]
                return json.loads(json_str) if json_str else None
        except Exception as e:
            logger.debug(f"downloadActionStepJson not available or failed: {e}")

        return None

    def get_action_step_groups(self, action_id: str) -> List[Dict[str, Any]]:
        """Get all action step groups for an action."""
        query = """
        query getActionStepGroups($actionId: ID!) {
          action(actionId: $actionId) {
            id
            name
            steps {
              id
              name
              type
              actionStepGroup {
                id
                name
                slug
                order
                parentStep {
                  id
                  name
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
                }
              }
            }
          }
        }
        """

        try:
            result = self.api.execute_query(query, {"actionId": action_id})
            action = result.get("action", {})
            groups = []

            for step in action.get("steps", []):
                if step.get("actionStepGroup"):
                    groups.append(step["actionStepGroup"])

            return groups
        except Exception as e:
            logger.error(f"Failed to get action step groups for {action_id}: {e}")
            return []

    def explore_organization_steps(self, org_id: str, sample_size: int = 5):
        """Explore action steps from an organization."""
        logger.info(f"Exploring organization {org_id}")

        # Get workflows
        workflows = self.api.list_workflows(org_id)
        logger.info(f"Found {len(workflows)} workflows")

        all_steps = []
        step_details = []

        # Sample a few workflows
        for workflow in workflows[:sample_size]:
            logger.info(f"Exploring workflow: {workflow['name']}")

            # Get workflow detail
            workflow_detail = self.api.get_workflow_detail(workflow["id"])

            if workflow_detail and "workflow" in workflow_detail:
                actions = workflow_detail["workflow"].get("actions", [])

                for action in actions[:2]:  # Sample first 2 actions per workflow
                    logger.info(f"  Exploring action: {action['name']}")

                    # Get full action details
                    action_detail = self.api.get_action_detail(action["id"])

                    if action_detail and "action" in action_detail:
                        steps = action_detail["action"].get("steps", [])

                        # Explore triggers
                        auto_trigger = action_detail["action"].get("autoTrigger")
                        if auto_trigger:
                            logger.info(f"    Auto trigger: {auto_trigger.get('type')} - {json.dumps(auto_trigger.get('triggerMetadata', {}), indent=2)[:200]}")

                        manual_triggers = action_detail["action"].get("manualTriggers", [])
                        if manual_triggers:
                            logger.info(f"    Manual triggers: {len(manual_triggers)}")

                        # Explore steps
                        for step in steps[:3]:  # Sample first 3 steps per action
                            all_steps.append(step)

                            # Get detailed step info
                            step_detail = self.get_action_step_detail(step["id"])
                            if step_detail:
                                step_details.append(step_detail)
                                logger.info(f"      Step: {step['name']} (type: {step['type']})")

                                # Log selections data structure
                                if step_detail.get("selectionsData"):
                                    logger.info(f"        SelectionsData keys: {list(step_detail['selectionsData'].keys())}")

                                # Check for action step groups (branches)
                                if step_detail.get("actionStepGroup"):
                                    logger.info(f"        Part of group: {step_detail['actionStepGroup']}")

        return all_steps, step_details

    def save_exploration_results(self, org_id: str, steps: List[Dict], details: List[Dict]):
        """Save exploration results to files."""
        output_dir = Path("action_step_exploration")
        output_dir.mkdir(exist_ok=True)

        # Save step summaries
        with open(output_dir / f"{org_id}_step_summaries.json", "w") as f:
            json.dump(steps, f, indent=2)

        # Save detailed steps
        with open(output_dir / f"{org_id}_step_details.json", "w") as f:
            json.dump(details, f, indent=2)

        # Create analysis report
        report = self.analyze_step_data(steps, details)
        with open(output_dir / f"{org_id}_analysis_report.md", "w") as f:
            f.write(report)

        logger.info(f"Results saved to {output_dir}")

    def analyze_step_data(self, steps: List[Dict], details: List[Dict]) -> str:
        """Analyze the collected step data and create a report."""
        report = []
        report.append("# Action Step Analysis Report\n")
        report.append(f"Analyzed {len(steps)} steps with {len(details)} detailed records\n")

        # Step type distribution
        step_types = {}
        for step in steps:
            step_type = step.get("type", "UNKNOWN")
            step_types[step_type] = step_types.get(step_type, 0) + 1

        report.append("\n## Step Type Distribution\n")
        for step_type, count in sorted(step_types.items(), key=lambda x: x[1], reverse=True):
            report.append(f"- {step_type}: {count}\n")

        # Analyze selections data structure
        report.append("\n## SelectionsData Structure Analysis\n")
        selections_keys = {}
        for detail in details:
            if detail.get("selectionsData"):
                step_type = detail.get("type")
                keys = set(detail["selectionsData"].keys())
                if step_type not in selections_keys:
                    selections_keys[step_type] = set()
                selections_keys[step_type].update(keys)

        for step_type, keys in sorted(selections_keys.items()):
            report.append(f"\n### {step_type}\n")
            report.append(f"Keys: {', '.join(sorted(keys))}\n")

        # Analyze trigger information
        report.append("\n## Trigger Analysis\n")
        trigger_types = set()
        for detail in details:
            if detail.get("action", {}).get("autoTrigger"):
                trigger_type = detail["action"]["autoTrigger"].get("type")
                trigger_types.add(trigger_type)

        report.append(f"Found trigger types: {', '.join(sorted(trigger_types))}\n")

        # Check for nested structures (action step groups/branches)
        report.append("\n## Nested Structures\n")
        nested_count = sum(1 for d in details if d.get("actionStepGroup"))
        report.append(f"Steps that are part of groups/branches: {nested_count}\n")

        return "".join(report)


def main():
    """Main exploration function."""
    # Get auth token from environment or config files
    try:
        auth_token = get_auth_token()
    except ValueError as e:
        logger.error(f"Failed to get auth token: {e}")
        logger.error("Set DOSS_AUTH_TOKEN environment variable or create DOSS_AUTH_TOKEN.txt or .env file")
        return

    # Get organization ID from command line or use default
    org_id = sys.argv[1] if len(sys.argv) > 1 else "b70991b4-e31d-4a19-b3bc-f62e58eb3653"

    # Create API client
    config = DossAPIConfig(
        auth_token=auth_token,
        api_url="https://api-admin.doss.com/graphql",
        organization_id=org_id
    )
    api = WorkflowAPI(config)

    # Create explorer
    explorer = ActionStepExplorer(api)

    # Explore the organization
    steps, details = explorer.explore_organization_steps(org_id, sample_size=3)

    # Save results
    explorer.save_exploration_results(org_id, steps, details)

    logger.info("Exploration complete!")

    # Test specific action step if provided
    if len(sys.argv) > 2:
        step_id = sys.argv[2]
        logger.info(f"\nTesting specific step: {step_id}")
        step_detail = explorer.get_action_step_detail(step_id)
        if step_detail:
            print(json.dumps(step_detail, indent=2))


if __name__ == "__main__":
    main()