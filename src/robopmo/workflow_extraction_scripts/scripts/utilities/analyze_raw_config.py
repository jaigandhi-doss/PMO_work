#!/usr/bin/env python3
"""Analyze raw configuration data to understand step types."""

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

# Get an action that we know should have CREATE steps
# Let's get the "Create New Sales Order" action
action_id = "badc0260-25a9-4397-9a16-f987dcaeb85a"

# Try to download the full action JSON
try:
    action_json = api.download_action_json(action_id)

    if action_json and "steps" in action_json:
        print(f"Action: {action_json.get('name', 'Unknown')}")
        print(f"Number of steps: {len(action_json['steps'])}")
        print("\nFirst 3 steps raw data:")

        for i, step in enumerate(action_json['steps'][:3], 1):
            print(f"\nStep {i}:")
            print(f"  Name: {step.get('name')}")
            print(f"  Type (from field): {step.get('type')}")

            # Check if there's configuration that reveals the actual type
            if 'configuration' in step:
                config_str = json.dumps(step['configuration'], indent=2)[:500]
                print(f"  Configuration preview:\n{config_str}")

                # Look for specific patterns
                if 'selectionsData' in step.get('configuration', {}):
                    print("  -> Has selectionsData (likely INSERT/UPDATE)")
                if 'table' in step.get('configuration', {}):
                    print(f"  -> References table: {step['configuration']['table']}")
                if 'formula' in step.get('configuration', {}):
                    print("  -> Has formula configuration")
                if 'query' in step.get('configuration', {}):
                    print("  -> Has query configuration (likely TABLE_QUERY)")

    else:
        print("Could not get action JSON")

except Exception as e:
    print(f"Error: {e}")

# Also check with the detailed API query with configuration
print("\n\n=== Now checking via API with configuration field ===")
query = """
query getActionWithConfig($actionId: ID!) {
    action(actionId: $actionId) {
        id
        name
        steps {
            id
            name
            type
            configuration
        }
    }
}
"""

# Note: configuration field might not be available or might fail
try:
    result = api.execute_query(query, {"actionId": action_id})
    if result and "action" in result:
        action = result["action"]
        print(f"Action: {action.get('name')}")
        for step in action.get("steps", [])[:2]:
            print(f"\nStep: {step['name']}")
            print(f"  Type: {step['type']}")
            if 'configuration' in step:
                print(f"  Has configuration: Yes")
                config = step['configuration']
                if isinstance(config, dict):
                    print(f"  Configuration keys: {list(config.keys())[:5]}")
except Exception as e:
    print(f"Configuration field not accessible: {e}")