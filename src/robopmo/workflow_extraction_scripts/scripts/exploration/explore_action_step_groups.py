#!/usr/bin/env python3
"""
Script to explore and extract action step groups (nested actions within branches/maps).
"""

import os
import sys
import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from doss_workflows import WorkflowAPI, DossAPIConfig, get_auth_token

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('action_step_groups.log')
    ]
)
logger = logging.getLogger(__name__)


class ActionStepGroupExplorer:
    """Explorer for action step groups and nested structures."""

    def __init__(self, api: WorkflowAPI):
        self.api = api
        self.stats = {
            "branch_steps_found": 0,
            "map_steps_found": 0,
            "action_step_groups_found": 0,
            "nested_steps_found": 0,
            "total_branches_analyzed": 0
        }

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
            return result.get("actionStepGroups", [])
        except Exception as e:
            logger.error(f"Failed to get action step groups for {action_step_id}: {e}")
            return []

    def get_action_with_nested_groups(self, action_id: str) -> Dict[str, Any]:
        """Get complete action details including nested action step groups."""
        # First get the action details
        query = """
        query getActionWithGroups($actionId: ID!) {
          action(actionId: $actionId) {
            id
            name
            slug
            steps {
              id
              name
              type
              order
              selectionsData
              slugifiedSelectionsData
              actionStepGroup {
                id
                name
                slug
                order
                actionSteps {
                  id
                  name
                  type
                  order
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

            # For each BRANCH or MAP step, get the action step groups
            for step in action.get("steps", []):
                if step["type"] in ["BRANCH", "MAP"]:
                    self.stats["total_branches_analyzed"] += 1

                    # Get the action step groups for this branch/map
                    groups = self.get_action_step_groups(step["id"])
                    step["actionStepGroups"] = groups

                    # Count statistics
                    if step["type"] == "BRANCH":
                        self.stats["branch_steps_found"] += 1
                    else:
                        self.stats["map_steps_found"] += 1

                    self.stats["action_step_groups_found"] += len(groups)
                    for group in groups:
                        self.stats["nested_steps_found"] += len(group.get("actionSteps", []))

            return action
        except Exception as e:
            logger.error(f"Failed to get action with groups for {action_id}: {e}")
            return {}

    def analyze_branch_structure(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a branch step structure to understand how groups are referenced."""
        analysis = {
            "step_id": step.get("id"),
            "step_name": step.get("name"),
            "step_type": step.get("type"),
            "branch_conditions": [],
            "action_step_group_ids": []
        }

        selections = step.get("selectionsData", {})
        if selections.get("type") == "BRANCH":
            branches = selections.get("branches", [])
            for branch in branches:
                group_id = branch.get("actionStepGroupId")
                if group_id:
                    analysis["action_step_group_ids"].append(group_id)
                    analysis["branch_conditions"].append({
                        "order": branch.get("order"),
                        "expression": branch.get("expression"),
                        "group_id": group_id
                    })

        return analysis

    def explore_organization(self, org_id: str, sample_size: int = 5) -> Dict[str, Any]:
        """Explore action step groups in an organization."""
        logger.info(f"Exploring organization {org_id} for action step groups")

        # Get workflows
        workflows = self.api.list_workflows(org_id)
        logger.info(f"Found {len(workflows)} workflows")

        all_actions_with_groups = []
        branch_analyses = []

        # Sample workflows
        for workflow in workflows[:sample_size]:
            logger.info(f"Processing workflow: {workflow['name']}")

            # Get workflow details
            workflow_detail = self.api.get_workflow_detail(workflow["id"])
            if not workflow_detail:
                continue

            actions = workflow_detail.get("actions", [])

            # Process each action
            for action in actions:
                logger.info(f"  Processing action: {action['name']}")

                # Get action with nested groups
                action_with_groups = self.get_action_with_nested_groups(action["id"])

                if action_with_groups:
                    # Check if action has branches/maps
                    has_branches = any(
                        s["type"] in ["BRANCH", "MAP"]
                        for s in action_with_groups.get("steps", [])
                    )

                    if has_branches:
                        all_actions_with_groups.append(action_with_groups)

                        # Analyze branch structures
                        for step in action_with_groups.get("steps", []):
                            if step["type"] in ["BRANCH", "MAP"]:
                                analysis = self.analyze_branch_structure(step)
                                branch_analyses.append(analysis)

                                # Log the groups found
                                if "actionStepGroups" in step:
                                    for group in step["actionStepGroups"]:
                                        logger.info(f"    Found group: {group['name']} with {len(group.get('actionSteps', []))} steps")

        return {
            "actions_with_groups": all_actions_with_groups,
            "branch_analyses": branch_analyses,
            "statistics": self.stats
        }

    def test_specific_branch_step(self, step_id: str):
        """Test fetching action step groups for a specific branch step."""
        logger.info(f"Testing specific branch step: {step_id}")

        groups = self.get_action_step_groups(step_id)

        if groups:
            logger.info(f"Found {len(groups)} action step groups:")
            for group in groups:
                logger.info(f"  Group: {group['name']} (ID: {group['id']})")
                logger.info(f"    Order: {group['order']}")
                logger.info(f"    Steps: {len(group.get('actionSteps', []))}")

                for step in group.get("actionSteps", []):
                    logger.info(f"      - {step['name']} ({step['type']})")
        else:
            logger.info("No action step groups found for this step")

        return groups

    def save_exploration_results(self, results: Dict[str, Any], org_id: str):
        """Save exploration results to files."""
        output_dir = Path("action_step_groups_exploration")
        output_dir.mkdir(exist_ok=True)

        # Save full results
        with open(output_dir / f"{org_id}_action_groups.json", "w") as f:
            json.dump(results["actions_with_groups"], f, indent=2)

        # Save branch analyses
        with open(output_dir / f"{org_id}_branch_analyses.json", "w") as f:
            json.dump(results["branch_analyses"], f, indent=2)

        # Create report
        report = self.create_report(results)
        with open(output_dir / f"{org_id}_groups_report.md", "w") as f:
            f.write(report)

        logger.info(f"Results saved to {output_dir}")

    def create_report(self, results: Dict[str, Any]) -> str:
        """Create a markdown report of findings."""
        report = []
        report.append("# Action Step Groups Exploration Report\n\n")

        # Statistics
        report.append("## Statistics\n\n")
        stats = results["statistics"]
        report.append(f"- Branch steps found: {stats['branch_steps_found']}\n")
        report.append(f"- Map steps found: {stats['map_steps_found']}\n")
        report.append(f"- Action step groups found: {stats['action_step_groups_found']}\n")
        report.append(f"- Nested steps found: {stats['nested_steps_found']}\n")
        report.append(f"- Total branches analyzed: {stats['total_branches_analyzed']}\n\n")

        # Actions with groups
        report.append("## Actions with Nested Groups\n\n")
        for action in results["actions_with_groups"]:
            report.append(f"### {action['name']}\n")
            report.append(f"- ID: {action['id']}\n")

            for step in action.get("steps", []):
                if step["type"] in ["BRANCH", "MAP"] and "actionStepGroups" in step:
                    report.append(f"\n#### {step['name']} ({step['type']})\n")

                    for group in step["actionStepGroups"]:
                        report.append(f"- **{group['name']}** (Order: {group['order']})\n")
                        for nested_step in group.get("actionSteps", []):
                            report.append(f"  - {nested_step['name']} ({nested_step['type']})\n")

        # Branch structure analysis
        report.append("\n## Branch Structure Analysis\n\n")
        for analysis in results["branch_analyses"]:
            report.append(f"### {analysis['step_name']}\n")
            report.append(f"- Type: {analysis['step_type']}\n")
            report.append(f"- Group IDs: {', '.join(analysis['action_step_group_ids'])}\n")

            if analysis["branch_conditions"]:
                report.append("- Conditions:\n")
                for condition in analysis["branch_conditions"]:
                    report.append(f"  - Order {condition['order']}: {condition['expression']}\n")
            report.append("\n")

        return "".join(report)


def main():
    """Main exploration function."""
    # Get auth token
    auth_token = get_auth_token()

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
    explorer = ActionStepGroupExplorer(api)

    # Test specific branch step if provided
    if len(sys.argv) > 2:
        step_id = sys.argv[2]
        groups = explorer.test_specific_branch_step(step_id)
        print(json.dumps(groups, indent=2))
        return

    # Explore the organization
    results = explorer.explore_organization(org_id, sample_size=3)

    # Save results
    explorer.save_exploration_results(results, org_id)

    # Print summary
    print("\nExploration Summary:")
    print("=" * 50)
    for key, value in results["statistics"].items():
        print(f"{key}: {value}")
    print("=" * 50)

    logger.info("Exploration complete!")


if __name__ == "__main__":
    main()