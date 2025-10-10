#!/usr/bin/env python3
"""
Diagnostic script to identify actions without triggers.
"""

import os
import sys
import json
from pathlib import Path
import glob

# Add src directory to path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(project_root, 'src'))

from doss_workflows import WorkflowAPI, DossAPIConfig, get_auth_token

def analyze_triggers(org_id):
    """Analyze trigger distribution across actions."""

    # Initialize API
    auth_token = get_auth_token()
    if not auth_token:
        print("ERROR: No authentication token found")
        return

    config = DossAPIConfig(auth_token=auth_token)
    api = WorkflowAPI(config)

    # Get organization info
    org = api.get_organization(org_id)
    if not org:
        print(f"ERROR: Organization not found: {org_id}")
        return

    org_name = org.get("name", "Unknown")
    print(f"\nAnalyzing triggers for: {org_name} (ID: {org_id})")
    print("=" * 60)

    # Get workflows
    workflows = api.list_workflows(org_id)
    if not workflows:
        print("No workflows found")
        return

    print(f"Found {len(workflows)} workflows")

    total_actions = 0
    actions_with_no_triggers = []
    trigger_counts = {
        "auto": 0,
        "manual": 0,
        "frequency": 0,
        "api": 0
    }

    # Process each workflow
    for workflow in workflows:
        workflow_id = workflow["id"]
        workflow_name = workflow.get("name", "Unknown")

        # Get full workflow with actions
        full_workflow = api.get_workflow_detail(workflow_id)
        if not full_workflow:
            continue

        actions = full_workflow.get("actions", [])

        for action_summary in actions:
            total_actions += 1
            action_id = action_summary["id"]
            action_name = action_summary.get("name", "Unknown")

            # Get complete action details
            query = """
            query GetAction($actionId: ID!) {
              action(actionId: $actionId) {
                id
                name
                autoTrigger {
                  id
                }
                manualTriggers {
                  id
                }
                apiTrigger {
                  id
                }
                frequencyTriggers {
                  id
                }
              }
            }
            """

            result = api.execute_query(query, {"actionId": action_id})
            action = result.get("action")

            if not action:
                continue

            # Count triggers for this action
            has_trigger = False
            action_trigger_count = 0

            if action.get("autoTrigger"):
                trigger_counts["auto"] += 1
                has_trigger = True
                action_trigger_count += 1

            if action.get("manualTriggers"):
                manual_count = len(action["manualTriggers"])
                trigger_counts["manual"] += manual_count
                has_trigger = True
                action_trigger_count += manual_count

            if action.get("frequencyTriggers"):
                freq_count = len(action["frequencyTriggers"])
                trigger_counts["frequency"] += freq_count
                has_trigger = True
                action_trigger_count += freq_count

            if action.get("apiTrigger"):
                trigger_counts["api"] += 1
                has_trigger = True
                action_trigger_count += 1

            if not has_trigger:
                actions_with_no_triggers.append({
                    "id": action_id,
                    "name": action_name,
                    "workflow": workflow_name
                })

            # Check for multiple triggers
            if action_trigger_count > 1:
                print(f"\nAction with {action_trigger_count} triggers: {action_name}")
                if action.get("autoTrigger"):
                    print("  - Auto trigger")
                if action.get("manualTriggers"):
                    print(f"  - {len(action['manualTriggers'])} Manual trigger(s)")
                if action.get("frequencyTriggers"):
                    print(f"  - {len(action['frequencyTriggers'])} Frequency trigger(s)")
                if action.get("apiTrigger"):
                    print("  - API trigger")

    # Print summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Total actions found: {total_actions}")
    print(f"Total trigger instances: {sum(trigger_counts.values())}")
    print(f"Actions without triggers: {len(actions_with_no_triggers)}")

    print("\nTrigger distribution:")
    for trigger_type, count in trigger_counts.items():
        print(f"  - {trigger_type.capitalize()}: {count}")

    if actions_with_no_triggers:
        print(f"\n{len(actions_with_no_triggers)} Actions without triggers:")
        for action in actions_with_no_triggers:
            print(f"  - [{action['workflow']}] {action['name']} (ID: {action['id']})")

    print("\nDISCREPANCY ANALYSIS:")
    print(f"  Actions: {total_actions}")
    print(f"  Total trigger instances: {sum(trigger_counts.values())}")
    print(f"  Difference: {total_actions - sum(trigger_counts.values())}")
    print(f"  Actions without triggers: {len(actions_with_no_triggers)}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python diagnose_triggers.py <organization_id>")
        sys.exit(1)

    org_id = sys.argv[1]
    analyze_triggers(org_id)