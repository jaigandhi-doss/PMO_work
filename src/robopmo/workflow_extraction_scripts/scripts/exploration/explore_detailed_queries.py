#!/usr/bin/env python3
"""
Comprehensive exploration of DOS GraphQL API to get more detailed information
about action steps and triggers.
"""

import sys
import json
import pprint
sys.path.insert(0, 'src')

from doss_workflows import WorkflowAPI, DossAPIConfig, get_auth_token

def explore_action_step_details(api, step_id, step_name=None):
    """Explore various queries for a specific action step."""
    print(f"\n{'='*80}")
    print(f"EXPLORING STEP: {step_name or step_id}")
    print('='*80)

    # Query 1: Basic step information with more fields
    query1 = """
    query getActionStepFull($actionStepId: ID!) {
        actionStep(actionStepId: $actionStepId) {
            id
            name
            type
            order
            selectionsData
            slugifiedSelectionsData
            rawConfiguration
            configuration
            configurationJson
            actionStepGroup {
                id
                name
                description
            }
            action {
                id
                name
            }
            validationMessages {
                id
                message
                type
            }
            inputs {
                id
                name
                type
            }
            outputs {
                id
                name
                type
            }
        }
    }
    """

    try:
        result = api.execute_query(query1, {"actionStepId": step_id})
        step = result.get("actionStep", {})

        if step:
            print(f"\nStep Name: {step.get('name')}")
            print(f"Type: {step.get('type')}")
            print(f"Order: {step.get('order')}")

            if step.get('actionStepGroup'):
                print(f"Group: {step['actionStepGroup'].get('name')}")

            # Check each configuration field
            if step.get('selectionsData'):
                print("\n--- selectionsData ---")
                print(json.dumps(step['selectionsData'], indent=2))

            if step.get('slugifiedSelectionsData'):
                print("\n--- slugifiedSelectionsData ---")
                print(json.dumps(step['slugifiedSelectionsData'], indent=2))

            if step.get('rawConfiguration'):
                print("\n--- rawConfiguration ---")
                print(json.dumps(step['rawConfiguration'], indent=2))

            if step.get('configuration'):
                print("\n--- configuration ---")
                print(json.dumps(step['configuration'], indent=2))

            if step.get('configurationJson'):
                print("\n--- configurationJson ---")
                print(json.dumps(step['configurationJson'], indent=2))

            if step.get('inputs'):
                print("\n--- inputs ---")
                for inp in step['inputs']:
                    print(f"  - {inp.get('name')} ({inp.get('type')})")

            if step.get('outputs'):
                print("\n--- outputs ---")
                for out in step['outputs']:
                    print(f"  - {out.get('name')} ({out.get('type')})")

    except Exception as e:
        print(f"Error with query1: {e}")

    # Query 2: Try to get step schema
    query2 = """
    query getActionStepSchema($actionStepId: ID!) {
        actionStepSchema(actionStepId: $actionStepId) {
            schema
            uiSchema
        }
    }
    """

    try:
        result = api.execute_query(query2, {"actionStepId": step_id})
        schema = result.get("actionStepSchema", {})
        if schema:
            print("\n--- Step Schema ---")
            if schema.get('schema'):
                print("Schema:", json.dumps(schema['schema'], indent=2))
            if schema.get('uiSchema'):
                print("UI Schema:", json.dumps(schema['uiSchema'], indent=2))
    except Exception as e:
        print(f"Note: actionStepSchema query not available: {e}")

    # Query 3: Try downloadActionStepJson
    query3 = """
    query downloadActionStepJson($actionStepId: ID!) {
        downloadActionStepJson(actionStepId: $actionStepId)
    }
    """

    try:
        result = api.execute_query(query3, {"actionStepId": step_id})
        json_data = result.get("downloadActionStepJson")
        if json_data:
            print("\n--- downloadActionStepJson ---")
            if isinstance(json_data, str):
                json_data = json.loads(json_data)
            print(json.dumps(json_data, indent=2))
    except Exception as e:
        print(f"Note: downloadActionStepJson query not available: {e}")


def explore_trigger_details(api, action_id, action_name=None):
    """Explore trigger configurations for an action."""
    print(f"\n{'='*80}")
    print(f"EXPLORING TRIGGERS FOR ACTION: {action_name or action_id}")
    print('='*80)

    # Comprehensive trigger query
    query = """
    query getActionTriggers($actionId: ID!) {
        action(actionId: $actionId) {
            id
            name

            autoTrigger {
                id
                type
                status
                triggerMetadata
                filterExpression
                configuration
                tableId
                columnId
                triggerCondition
                triggerValue
            }

            manualTriggers {
                id
                name
                description
                tableId
                configuration
                buttons {
                    id
                    name
                    tableId
                    workspaceId
                    position
                    color
                }
            }

            apiTrigger {
                id
                apiKey
                endpoint
                method
                headers
                configuration
            }

            frequencyTriggers {
                id
                repeatNumber
                repeatUnit
                daysOfWeek
                startAt
                endAt
                timezone
                configuration
                isActive
            }
        }
    }
    """

    try:
        result = api.execute_query(query, {"actionId": action_id})
        action = result.get("action", {})

        if action:
            print(f"\nAction: {action['name']}")

            # Auto Trigger
            if action.get('autoTrigger'):
                print("\n--- Auto Trigger ---")
                trigger = action['autoTrigger']
                for key, value in trigger.items():
                    if value is not None:
                        print(f"  {key}: {json.dumps(value, indent=4) if isinstance(value, (dict, list)) else value}")

            # Manual Triggers
            if action.get('manualTriggers'):
                print("\n--- Manual Triggers ---")
                for trigger in action['manualTriggers']:
                    print(f"\n  Trigger: {trigger.get('name')}")
                    for key, value in trigger.items():
                        if value is not None and key != 'name':
                            print(f"    {key}: {json.dumps(value, indent=6) if isinstance(value, (dict, list)) else value}")

            # API Trigger
            if action.get('apiTrigger'):
                print("\n--- API Trigger ---")
                trigger = action['apiTrigger']
                for key, value in trigger.items():
                    if value is not None:
                        print(f"  {key}: {json.dumps(value, indent=4) if isinstance(value, (dict, list)) else value}")

            # Frequency Triggers
            if action.get('frequencyTriggers'):
                print("\n--- Frequency Triggers ---")
                for trigger in action['frequencyTriggers']:
                    print(f"\n  Schedule: Every {trigger.get('repeatNumber')} {trigger.get('repeatUnit')}")
                    for key, value in trigger.items():
                        if value is not None and key not in ['repeatNumber', 'repeatUnit']:
                            print(f"    {key}: {json.dumps(value, indent=6) if isinstance(value, (dict, list)) else value}")

    except Exception as e:
        print(f"Error with trigger query: {e}")

    # Try to get trigger schemas
    print("\n--- Exploring Trigger Schemas ---")

    # Auto trigger schema
    try:
        schema_result = api.get_auto_trigger_options(action_id)
        if schema_result and schema_result.get('schema'):
            print("\nAuto Trigger Options Schema:")
            print(json.dumps(schema_result['schema'], indent=2))
    except Exception as e:
        print(f"Note: Could not get auto trigger schema: {e}")


def explore_table_query_step(api, step_id):
    """Specifically explore TABLE_QUERY step configurations."""
    print(f"\n{'='*80}")
    print(f"DEEP DIVE: TABLE_QUERY STEP {step_id}")
    print('='*80)

    # Query with all possible configuration fields
    query = """
    query getTableQueryStep($actionStepId: ID!) {
        actionStep(actionStepId: $actionStepId) {
            id
            name
            type

            # Various configuration fields to try
            selectionsData
            slugifiedSelectionsData
            configuration
            configurationJson
            rawConfiguration

            # Table query specific fields (hypothetical)
            tableQueryConfiguration {
                tableId
                tableName
                filters {
                    columnId
                    columnName
                    operator
                    value
                    type
                }
                orderBy {
                    columnId
                    columnName
                    direction
                }
                limit
                offset
                includeColumns {
                    id
                    name
                }
                excludeColumns {
                    id
                    name
                }
                joinTables {
                    tableId
                    tableName
                    joinType
                    joinCondition
                }
            }

            # Check if there's table reference
            table {
                id
                name
            }

            # Check for filter configurations
            filterConfiguration
            queryConfiguration

            # Any metadata
            metadata
        }
    }
    """

    try:
        result = api.execute_query(query, {"actionStepId": step_id})
        step = result.get("actionStep", {})

        if step:
            print(f"Step: {step.get('name')}")
            print(f"Type: {step.get('type')}")

            # Print all non-null fields
            for key, value in step.items():
                if value is not None and key not in ['id', 'name', 'type']:
                    print(f"\n{key}:")
                    if isinstance(value, (dict, list)):
                        print(json.dumps(value, indent=2))
                    else:
                        print(f"  {value}")

    except Exception as e:
        print(f"Error: {e}")
        # If the query fails, try a simpler version
        print("\nTrying simpler query...")
        explore_action_step_details(api, step_id, "TABLE_QUERY Step")


def main():
    # Initialize API
    auth_token = get_auth_token()
    config = DossAPIConfig(
        auth_token=auth_token,
        api_url="https://api-admin.doss.com/graphql"
    )
    api = WorkflowAPI(config)

    print("="*80)
    print("DOS GRAPHQL API DEEP EXPLORATION")
    print("="*80)

    # Test different step types
    test_steps = [
        # TABLE_QUERY steps
        ("76ac81d5-f96f-4cf5-a79a-8206874e17f0", "Query Requisition Items (TABLE_QUERY)"),
        ("d1e973e3-9bb9-4419-82a9-c9bb079c2cdd", "Query Purchase Order By ID (TABLE_QUERY)"),

        # Other step types for comparison
        ("2ac3fb85-0f1f-4494-aec1-d5f01e086f5f", "Initialize Vendor Variables (INIT)"),
        ("d6fa4aa4-3c93-45e0-8b31-90e88c65b51f", "Create Purchase Order (TABLE_INSERT)"),
    ]

    for step_id, step_name in test_steps:
        explore_action_step_details(api, step_id, step_name)

        # For TABLE_QUERY steps, do extra exploration
        if "TABLE_QUERY" in step_name:
            explore_table_query_step(api, step_id)

    # Test trigger configurations for different actions
    test_actions = [
        ("e30f3dd3-dd6d-4274-b0c8-2bc529c7bedd", "PROCURE 1.1 Create Purchase Order"),
        ("3bb1033e-d0de-443b-b7ba-bb06f4a79aa8", "PROCURE 1.2 Get Quote"),
    ]

    for action_id, action_name in test_actions:
        explore_trigger_details(api, action_id, action_name)

    # Try to discover available query types through introspection
    print(f"\n{'='*80}")
    print("INTROSPECTION - Discovering Available Queries")
    print('='*80)

    introspection_query = """
    query IntrospectionQuery {
        __schema {
            queryType {
                fields {
                    name
                    description
                    args {
                        name
                        type {
                            name
                            kind
                        }
                    }
                }
            }
        }
    }
    """

    try:
        result = api.execute_query(introspection_query)
        if result and '__schema' in result:
            fields = result['__schema']['queryType']['fields']

            # Filter for relevant queries
            relevant_keywords = ['action', 'trigger', 'step', 'workflow', 'table', 'query', 'filter', 'config']
            relevant_fields = [
                f for f in fields
                if any(keyword in f['name'].lower() for keyword in relevant_keywords)
            ]

            print("\nRelevant GraphQL Queries Available:")
            for field in relevant_fields:
                args_str = ", ".join([f"{arg['name']}: {arg['type'].get('name', '?')}" for arg in field.get('args', [])])
                print(f"  - {field['name']}({args_str})")
                if field.get('description'):
                    print(f"    Description: {field['description']}")

    except Exception as e:
        print(f"Could not perform introspection: {e}")


if __name__ == "__main__":
    main()