#!/usr/bin/env python3
"""Test workspace queries to debug 400 errors"""

import json
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src'))

from config import get_auth_token
from doss_api import DossAPI

def test_queries():
    # Get auth token
    token = get_auth_token()
    if not token:
        print("No auth token found")
        return

    # Initialize API client
    api = DossAPI(auth_token=token)

    org_id = "b70991b4-e31d-4a19-b3bc-f62e58eb3653"  # Bootloader org

    # Test 1: Fetch all workspaces for organization (simple version)
    print("Test 1: Fetching workspaces for organization...")
    query1 = """query getWorkspaces($organizationId: ID) {
  workspaces(organizationId: $organizationId) {
    id
    table {
      id
      name
    }
    views {
      id
      viewableObjectType
      table {
        id
        name
      }
    }
  }
}"""

    try:
        response = api._make_request(
            query=query1,
            variables={"organizationId": org_id},
            operation_name="getWorkspaces"
        )

        if response and 'data' in response and 'workspaces' in response['data']:
            workspaces = response['data']['workspaces']
            print(f"  SUCCESS: Found {len(workspaces)} workspaces")

            # Show first few workspaces
            for ws in workspaces[:3]:
                table = ws.get('table')
                if table:
                    print(f"    Workspace for table: {table.get('name')} ({table.get('id')})")
                    views = ws.get('views', [])
                    for view in views:
                        if view.get('viewableObjectType') == 'TABLE':
                            view_table = view.get('table')
                            if view_table:
                                print(f"      - Has table on view: {view_table.get('name')}")
        else:
            print(f"  FAILED: {response}")
    except Exception as e:
        print(f"  ERROR: {e}")

    print("\n" + "="*60 + "\n")

    # Test 2: Fetch specific workspace with details
    print("Test 2: Fetching specific workspace with children...")
    workspace_id = "62f331ef-ac50-4c87-b215-752055cd7871"  # SKUs workspace from example

    query2 = """query getWorkspace($workspaceId: ID!) {
  workspaceWithChildren(workspaceId: $workspaceId) {
    workspace {
      id
      table {
        id
        name
      }
      views {
        id
        viewableObjectType
        table {
          id
          name
        }
      }
    }
    childWorkspaces {
      id
      table {
        id
        name
      }
      views {
        id
        viewableObjectType
        table {
          id
          name
        }
      }
    }
  }
}"""

    try:
        response = api._make_request(
            query=query2,
            variables={"workspaceId": workspace_id},
            operation_name="getWorkspace"
        )

        if response and 'data' in response and 'workspaceWithChildren' in response['data']:
            data = response['data']['workspaceWithChildren']
            ws = data.get('workspace', {})
            table = ws.get('table')
            if table:
                print(f"  SUCCESS: Workspace for table: {table.get('name')}")
                views = ws.get('views', [])
                for view in views:
                    if view.get('viewableObjectType') == 'TABLE':
                        view_table = view.get('table')
                        if view_table:
                            print(f"    - Has table on view: {view_table.get('name')} ({view_table.get('id')})")

                # Check child workspaces
                children = data.get('childWorkspaces', [])
                if children:
                    print(f"    - Has {len(children)} child workspaces")
        else:
            print(f"  FAILED: {response}")
    except Exception as e:
        print(f"  ERROR: {e}")

if __name__ == "__main__":
    test_queries()