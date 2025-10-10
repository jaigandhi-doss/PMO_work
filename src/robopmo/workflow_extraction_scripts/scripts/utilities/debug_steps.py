#!/usr/bin/env python3
"""Debug script to check what step data we're getting from the API."""

import sys
import os
sys.path.insert(0, 'src')

from doss_workflows import WorkflowAPI, DossAPIConfig, get_auth_token

# Get one action's details to see the raw response
auth_token = get_auth_token()
config = DossAPIConfig(
    auth_token=auth_token,
    api_url="https://api-admin.doss.com/graphql"
)
api = WorkflowAPI(config)

# Get a specific action that should have CREATE steps
# From the logs, we saw action ID badc0260-25a9-4397-9a16-f987dcaeb85a
action_id = "badc0260-25a9-4397-9a16-f987dcaeb85a"

# Try to get more detailed info about steps
query = """
query getActionDebug($actionId: ID!) {
    action(actionId: $actionId) {
        id
        name
        steps {
            id
            name
            type
            __typename
        }
    }
}
"""

result = api.execute_query(query, {"actionId": action_id})
action = result.get("action", {})

print(f"Action: {action.get('name')}")
print(f"Steps:")
for step in action.get("steps", []):
    print(f"  ID: {step['id']}")
    print(f"  Name: {step['name']}")
    print(f"  Type: {step['type']}")
    print(f"  __typename: {step.get('__typename', 'N/A')}")
    print()

# Now try to introspect the Step type to see what fields are available
introspection_query = """
query IntrospectStep {
    __type(name: "ActionStep") {
        name
        fields {
            name
            type {
                name
                kind
            }
        }
    }
}
"""

print("\n=== ActionStep Type Fields ===")
result = api.execute_query(introspection_query, {})
type_info = result.get("__type", {})
if type_info:
    for field in type_info.get("fields", []):
        print(f"  {field['name']}: {field['type'].get('name', field['type'].get('kind'))}")