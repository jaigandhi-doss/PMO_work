"""
DOSS API interaction module - Centralized GraphQL queries and API calls
"""

import json
import requests
from typing import Dict, Any, Optional, List
from config import get_auth_token, get_app_token, API_URL, get_headers


class DossAPI:
    """Centralized API client for DOSS platform"""

    def __init__(self, auth_token: Optional[str] = None, app_token: Optional[str] = None):
        """
        Initialize API client with optional tokens.

        Args:
            auth_token: Admin API token (for api-admin.doss.com). If not provided, uses get_auth_token()
            app_token: App API token (for api.doss.com). If not provided, uses get_app_token()
        """
        self.auth_token = auth_token or get_auth_token()
        if not self.auth_token:
            raise ValueError("No admin authentication token available")
        self.headers = get_headers(self.auth_token)

        # App token for icon operations
        self.app_token = app_token or get_app_token()
        if self.app_token:
            self.app_headers = get_headers(self.app_token)
        else:
            # Fall back to admin token for backward compatibility
            self.app_headers = self.headers

    def _make_request(self, query: str, variables: Dict[str, Any], operation_name: str) -> Dict[str, Any]:
        """
        Make a GraphQL request to the DOSS API.

        Args:
            query: GraphQL query string
            variables: Query variables
            operation_name: Operation name for the query

        Returns:
            API response as dictionary

        Raises:
            requests.RequestException: If API request fails
        """
        payload = {
            "operationName": operation_name,
            "variables": variables,
            "query": query
        }

        try:
            response = requests.post(API_URL, json=payload, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API request failed: {e}")
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    print(f"Error response: {error_detail}")
                except:
                    print(f"Error response text: {e.response.text}")
            raise

    def fetch_organization_info(self, org_id: str) -> Dict[str, Any]:
        """
        Fetch organization information including name and summary stats.

        Args:
            org_id: The organization ID

        Returns:
            API response with organization data
        """
        query = """query getOrganization($organizationId: ID!) {
  organization(organizationId: $organizationId) {
    id
    name
    slug
    forms {
      id
      name
    }
    formsV2 {
      id
      name
    }
    __typename
  }
}"""

        return self._make_request(
            query=query,
            variables={"organizationId": org_id},
            operation_name="getOrganization"
        )

    def fetch_organization_tables(self, org_id: str, include_description: bool = False) -> Dict[str, Any]:
        """
        Fetch the list of top-level tables for an organization.

        Args:
            org_id: The organization ID
            include_description: Whether to include table descriptions (default: False)

        Returns:
            API response with tables list
        """
        # Build query with optional description field
        description_field = "description" if include_description else ""

        query = f"""query getTables($organizationId: ID!) {{
  tables(organizationId: $organizationId) {{
    id
    name
    slug
    {description_field}
    icon {{
      id
      __typename
    }}
    columns {{
      id
      name
      slug
      __typename
    }}
    __typename
  }}
}}"""

        return self._make_request(
            query=query,
            variables={"organizationId": org_id},
            operation_name="getTables"
        )

    def fetch_table_detail(self, table_id: str) -> Dict[str, Any]:
        """
        Fetch detailed information about a table including child tables.

        Args:
            table_id: The table ID

        Returns:
            API response with table details
        """
        query = """query getTable($tableId: ID!) {
  table(tableId: $tableId) {
    id
    name
    slug
    description
    columns {
      id
      name
      slug
      type
      innerType
      isNullable
      order
      enumOptions
      indexAutogenerate
      lookupColumn {
        id
        name
        slug
        type
        table {
          id
          name
          slug
          __typename
        }
        __typename
      }
      lookupColumnGroup {
        id
        lookupTable {
          id
          name
          slug
          __typename
        }
        columns {
          id
          name
          slug
          __typename
        }
        __typename
      }
      __typename
    }
    childTables {
      id
      name
      slug
      __typename
    }
    parentTable {
      id
      name
      slug
      __typename
    }
    __typename
  }
}"""

        return self._make_request(
            query=query,
            variables={"tableId": table_id},
            operation_name="getTable"
        )

    def fetch_table_schema(self, table_id: str) -> Dict[str, Any]:
        """
        Fetch the full JSON schema for a table using downloadTableJson.

        Args:
            table_id: The table ID

        Returns:
            API response with full table schema
        """
        query = """query downloadTableJson($tableId: ID!) {
  downloadTableJson(tableId: $tableId)
}"""

        result = self._make_request(
            query=query,
            variables={"tableId": table_id},
            operation_name="downloadTableJson"
        )

        # Parse the JSON string from the response
        if result and 'data' in result and 'downloadTableJson' in result['data']:
            try:
                schema_str = result['data']['downloadTableJson']
                result['data']['downloadTableJson'] = json.loads(schema_str) if schema_str else None
            except (json.JSONDecodeError, TypeError):
                pass

        return result

    def fetch_workspaces(self, org_id: str) -> Dict[str, Any]:
        """
        Fetch all workspaces for an organization with view details.

        Args:
            org_id: The organization ID

        Returns:
            API response with workspaces list including views
        """
        query = """query getWorkspaces($organizationId: ID) {
  workspaces(organizationId: $organizationId) {
    id
    name
    table {
      id
      name
      slug
    }
    views {
      id
      viewableObjectType
      table {
        id
        name
        slug
      }
    }
  }
}"""

        return self._make_request(
            query=query,
            variables={"organizationId": org_id},
            operation_name="getWorkspaces"
        )


    def fetch_workspace_detail(self, workspace_id: str) -> Dict[str, Any]:
        """
        Fetch detailed information about a workspace including tables on its views.

        Args:
            workspace_id: The workspace ID

        Returns:
            API response with workspace details and child workspaces
        """
        query = """query getWorkspace($workspaceId: ID!) {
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

        return self._make_request(
            query=query,
            variables={"workspaceId": workspace_id},
            operation_name="getWorkspace"
        )

    def fetch_table_with_workspace(self, table_id: str) -> Dict[str, Any]:
        """
        Fetch table information including workspace associations.

        Args:
            table_id: The table ID

        Returns:
            API response with table and workspace data
        """
        query = """query getTableWithWorkspace($tableId: ID!) {
  table(tableId: $tableId) {
    id
    name
    workspace {
      id
      name
      __typename
    }
    workspaceTables {
      id
      name
      __typename
    }
    __typename
  }
}"""

        return self._make_request(
            query=query,
            variables={"tableId": table_id},
            operation_name="getTableWithWorkspace"
        )

    def fetch_all_icons(self) -> Dict[str, Any]:
        """
        Fetch all icons with associated tables from the public API endpoint.
        Uses app token (DOSS_APP_TOKEN) for api.doss.com.
        """
        query = """query Icons {
  icons {
    id
    name
    tables {
      id
      slug
      name
      organization {
        id
      }
    }
  }
}"""

        payload = {
            "operationName": "Icons",
            "variables": {},
            "query": query,
        }

        response = requests.post("https://api.doss.com/graphql", json=payload, headers=self.app_headers)
        response.raise_for_status()
        return response.json()

    def update_table_icon(self, table_id: str, icon_id: str) -> Dict[str, Any]:
        """
        Update the icon for a table using the front-end GraphQL endpoint.
        Uses app token (DOSS_APP_TOKEN) for api.doss.com.
        """
        mutation = """mutation updateTableIcon($input: UpdateTableInput!) {
  updateTable(input: $input) {
    id
    name
    icon {
      id
    }
  }
}"""

        payload = {
            "operationName": "updateTableIcon",
            "variables": {"input": {"tableId": table_id, "iconId": icon_id}},
            "query": mutation,
        }

        response = requests.post("https://api.doss.com/graphql", json=payload, headers=self.app_headers)
        response.raise_for_status()
        return response.json()