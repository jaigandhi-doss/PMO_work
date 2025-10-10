#!/usr/bin/env python3
"""Check the downloaded JSON to see if it contains more detailed step info."""

import sys
import os
import json
sys.path.insert(0, 'src')

from doss_workflows import WorkflowAPI, DossAPIConfig, get_auth_token

auth_token = get_auth_token()
config = DossAPIConfig(
    auth_token=auth_token,
    api_url="https://api-admin.doss.com/graphql"
)
api = WorkflowAPI(config)

# Get the "Sales Order: Create New Sales Order" workflow
# First find its ID
org_id = "b70991b4-e31d-4a19-b3bc-f62e58eb3653"

# Get workflows
workflows = api.list_workflows(org_id)
for wf in workflows:
    if "Order Management" in wf.get("name", ""):
        print(f"Found workflow: {wf['name']} (ID: {wf['id']})")

        # Get workflow details
        wf_detail = api.get_workflow_detail(wf['id'])

        # Find the "Create New Sales Order" action
        for action in wf_detail.get("actions", []):
            if "Create New Sales Order" in action.get("name", ""):
                print(f"Found action: {action['name']} (ID: {action['id']})")

                # Download the full action JSON
                action_json = api.download_action_json(action['id'])

                if action_json:
                    print(f"\nFull action JSON has keys: {list(action_json.keys())}")

                    if 'steps' in action_json:
                        print(f"\nNumber of steps: {len(action_json['steps'])}")
                        print("\nStep details from downloadActionJson:")

                        for i, step in enumerate(action_json['steps'][:5], 1):
                            print(f"\nStep {i}: {step.get('name')}")
                            print(f"  Type field: {step.get('type')}")
                            print(f"  Keys in step: {list(step.keys())}")

                            # Check for configuration patterns
                            if 'configuration' in step:
                                config = step['configuration']
                                if isinstance(config, dict):
                                    # Look for telltale signs of step types
                                    if 'selectionsData' in config:
                                        if 'rows' in config['selectionsData']:
                                            print("  -> Likely INSERT_TABLE_ROW (has selectionsData.rows)")
                                    if 'table' in config:
                                        print(f"  -> References table: {config['table']}")
                                    if 'queryData' in config:
                                        print("  -> Likely TABLE_QUERY (has queryData)")
                                    if 'formula' in config:
                                        print("  -> Is FORMULA step")
                                    if 'email' in config or 'emailData' in config:
                                        print("  -> Is SEND_EMAIL step")
                                    if 'condition' in config or 'conditions' in config:
                                        print("  -> Likely BRANCH step")
                                    if 'mapData' in config:
                                        print("  -> Likely MAP step")
                                    if 'deleteData' in config:
                                        print("  -> Likely DELETE_TABLE_ROW")

                                    # Show first few config keys
                                    print(f"  Config keys: {list(config.keys())[:8]}")

                            # Check if there's a stepType or similar field
                            for key in ['stepType', 'step_type', 'actionStepType', '__typename']:
                                if key in step:
                                    print(f"  {key}: {step[key]}")

                break
        break