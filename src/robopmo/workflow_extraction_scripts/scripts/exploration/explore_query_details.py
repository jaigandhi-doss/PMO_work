#!/usr/bin/env python3
"""Explore TABLE_QUERY steps to understand filtering criteria."""

import sys
import json
sys.path.insert(0, 'src')

from doss_workflows import WorkflowAPI, DossAPIConfig, get_auth_token

auth_token = get_auth_token()
config = DossAPIConfig(
    auth_token=auth_token,
    api_url="https://api-admin.doss.com/graphql"
)
api = WorkflowAPI(config)

# Get a specific TABLE_QUERY step
step_id = "76ac81d5-f96f-4cf5-a79a-8206874e17f0"  # From the sample response

query = """
query getActionStepDetails($actionStepId: ID!) {
    actionStep(actionStepId: $actionStepId) {
        id
        name
        type
        selectionsData
        slugifiedSelectionsData
    }
}
"""

result = api.execute_query(query, {"actionStepId": step_id})
step = result.get("actionStep", {})

if step:
    print(f"Step: {step['name']}")
    print(f"Type: {step['type']}")
    print("\n=== selectionsData ===")
    selections = step.get('selectionsData', {})
    print(json.dumps(selections, indent=2))

    # Analyze the query configuration
    if selections:
        print("\n=== Query Analysis ===")
        print(f"Table ID: {selections.get('tableId')}")
        print(f"Max Rows: {selections.get('maxRows')}")
        print(f"Boolean Operator: {selections.get('filterBooleanOperator')}")

        if 'rowIds' in selections:
            print(f"Row IDs specified: {len(selections['rowIds'])} rows")

        if 'filters' in selections:
            print(f"\nFilters:")
            for f in selections.get('filters', []):
                print(f"  - Column: {f.get('columnId')}")
                print(f"    Operator: {f.get('operator')}")
                print(f"    Value: {f.get('value')}")

        if 'orderBy' in selections:
            print(f"\nOrder By:")
            for ob in selections.get('orderBy', []):
                print(f"  - Column: {ob.get('columnId')}")
                print(f"    Direction: {ob.get('direction')}")

# Now check trigger configurations
print("\n\n=== CHECKING TRIGGER CONFIGURATIONS ===")

# Get an action with auto trigger
action_id = "e30f3dd3-dd6d-4274-b0c8-2bc529c7bedd"  # PROCURE 1.1 Create Purchase Order

query = """
query getActionWithTriggers($actionId: ID!) {
    action(actionId: $actionId) {
        id
        name
        autoTrigger {
            id
            type
            status
            triggerMetadata
            filterExpression
        }
        manualTriggers {
            id
            name
            buttons {
                id
                name
            }
        }
        frequencyTriggers {
            id
            repeatNumber
            repeatUnit
            daysOfWeek
            startAt
        }
    }
}
"""

result = api.execute_query(query, {"actionId": action_id})
action = result.get("action", {})

if action:
    print(f"\nAction: {action['name']}")

    if action.get('autoTrigger'):
        print("\n=== Auto Trigger ===")
        trigger = action['autoTrigger']
        print(f"ID: {trigger.get('id')}")
        print(f"Type: {trigger.get('type')}")
        print(f"Status: {trigger.get('status')}")
        if trigger.get('triggerMetadata'):
            print(f"Metadata: {json.dumps(trigger['triggerMetadata'], indent=2)}")
        if trigger.get('filterExpression'):
            print(f"Filter: {json.dumps(trigger['filterExpression'], indent=2)}")

    if action.get('manualTriggers'):
        print("\n=== Manual Triggers ===")
        for trigger in action['manualTriggers']:
            print(f"- {trigger.get('name')} (ID: {trigger.get('id')})")
            if trigger.get('buttons'):
                for btn in trigger['buttons']:
                    print(f"  Button: {btn.get('name')}")

    if action.get('frequencyTriggers'):
        print("\n=== Frequency Triggers ===")
        for trigger in action['frequencyTriggers']:
            print(f"- Every {trigger.get('repeatNumber')} {trigger.get('repeatUnit')}")
            if trigger.get('daysOfWeek'):
                print(f"  Days: {trigger['daysOfWeek']}")
            if trigger.get('startAt'):
                print(f"  Start: {trigger['startAt']}")