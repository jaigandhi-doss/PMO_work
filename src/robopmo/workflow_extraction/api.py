"""GraphQL API client for interacting with the DOSS platform."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

logger = logging.getLogger(__name__)


@dataclass
class DossAPIConfig:
    """Configuration for DOSS API access."""

    auth_token: str
    api_url: str = "https://api-admin.doss.com/graphql"
    organization_id: Optional[str] = None


class WorkflowAPI:
    """Client for interacting with DOSS GraphQL API for workflow extraction."""

    def __init__(self, config: DossAPIConfig):
        self.config = config
        self.headers = {
            "Authorization": f"Bearer {config.auth_token}",
            "Content-Type": "application/json",
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def execute_query(self, query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a GraphQL query and return the response."""

        payload = {"query": query, "variables": variables or {}}
        logger.debug("Executing query with variables: %s", variables)

        try:
            response = self.session.post(self.config.api_url, json=payload)

            if response.status_code != 200:
                logger.error("Response status: %s", response.status_code)
                logger.error("Response body: %s", response.text)

            response.raise_for_status()
            result = response.json()

            if "errors" in result:
                logger.error("GraphQL errors: %s", result["errors"])
                raise RuntimeError(f"GraphQL query failed: {result['errors']}")

            return result.get("data", {})
        except requests.exceptions.RequestException as exc:
            logger.error("API request failed: %s", exc)
            raise

    def get_organization(self, org_id: str) -> Dict[str, Any]:
        query = """
        query getOrganization($organizationId: ID!) {
            organization(organizationId: $organizationId) {
                id
                name
            }
        }
        """
        return self.execute_query(query, {"organizationId": org_id})

    def list_workflows(self, org_id: str) -> List[Dict[str, Any]]:
        query = """
        query getOrganizationWorkflows($organizationId: ID!) {
            organization(organizationId: $organizationId) {
                workflows {
                    id
                    name
                    description
                    status
                    isUserVisible
                }
            }
        }
        """
        result = self.execute_query(query, {"organizationId": org_id})
        if result and result.get("organization"):
            return result["organization"].get("workflows", [])
        return []

    def get_workflow_detail(self, workflow_id: str) -> Dict[str, Any]:
        query = """
        query getWorkflow($workflowId: ID!) {
            workflow(workflowId: $workflowId) {
                id
                name
                description
                status
                isUserVisible
                createdAt
                updatedAt
                actions {
                    id
                    name
                    slug
                    description
                    status
                    order
                    alertSlack
                    showNotification
                    validationMessages {
                        id
                        message
                    }
                }
            }
        }
        """
        result = self.execute_query(query, {"workflowId": workflow_id})
        return result.get("workflow", {})

    def get_action_detail(self, action_id: str) -> Dict[str, Any]:
        query = """
        query getAction($actionId: ID!) {
            action(actionId: $actionId) {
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
                    name
                }
                validationMessages {
                    id
                    message
                }
                steps {
                    id
                    name
                    type
                    order
                    selectionsData
                    actionStepGroup {
                        id
                        name
                    }
                }
                manualTriggers {
                    id
                    name
                }
                apiTrigger {
                    id
                }
                autoTrigger {
                    id
                }
                frequencyTriggers {
                    id
                }
                datastoreVariables {
                    id
                    name
                    type
                    defaultValue
                }
            }
        }
        """
        result = self.execute_query(query, {"actionId": action_id})
        return result.get("action", {})

    def get_action_step_options(self, action_id: str) -> Dict[str, Any]:
        query = """
        query getActionStepOptions($actionId: ID!) {
            actionStepOptionsTree(actionId: $actionId) {
                schema
            }
        }
        """
        result = self.execute_query(query, {"actionId": action_id})
        return result.get("actionStepOptionsTree", {})

    def get_action_step_creator_schema(self, action_id: str, step_type: str) -> Dict[str, Any]:
        query = """
        query getActionStepCreatorSchema($actionId: ID!, $stepType: String!) {
            actionStepCreatorSchema(actionId: $actionId, stepType: $stepType) {
                schema
                uiSchema
            }
        }
        """
        result = self.execute_query(query, {"actionId": action_id, "stepType": step_type})
        return result.get("actionStepCreatorSchema", {})

    def get_auto_trigger_options(self, action_id: str) -> Dict[str, Any]:
        query = """
        query getAutoTriggerOptions($actionId: ID!) {
            autoTriggerOptionsTree(actionId: $actionId) {
                schema
            }
        }
        """
        result = self.execute_query(query, {"actionId": action_id})
        return result.get("autoTriggerOptionsTree", {})

    def get_auto_trigger_creator_schema(self, action_id: str, trigger_type: str) -> Dict[str, Any]:
        query = """
        query getAutoTriggerCreatorSchema($actionId: ID!, $triggerType: String!) {
            autoTriggerCreatorSchema(actionId: $actionId, triggerType: $triggerType) {
                schema
                uiSchema
            }
        }
        """
        result = self.execute_query(
            query,
            {"actionId": action_id, "triggerType": trigger_type},
        )
        return result.get("autoTriggerCreatorSchema", {})

    def download_workflow_json(self, workflow_id: str) -> Dict[str, Any]:
        query = """
        query downloadWorkflowJson($workflowId: ID!) {
            downloadWorkflowJson(workflowId: $workflowId)
        }
        """
        result = self.execute_query(query, {"workflowId": workflow_id})
        json_data = result.get("downloadWorkflowJson", {})
        if isinstance(json_data, str):
            return json.loads(json_data) if json_data else {}
        return json_data if json_data else {}

    def download_action_json(self, action_id: str) -> Dict[str, Any]:
        query = """
        query downloadActionJson($actionId: ID!) {
            downloadActionJson(actionId: $actionId)
        }
        """
        result = self.execute_query(query, {"actionId": action_id})
        json_data = result.get("downloadActionJson", {})
        if isinstance(json_data, str):
            return json.loads(json_data) if json_data else {}
        if isinstance(json_data, dict):
            return json_data
        logger.warning("Unexpected data type for action %s: %s", action_id, type(json_data))
        return {}

    def get_action_step_groups(self, action_step_id: str) -> List[Dict[str, Any]]:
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
              validationMessages {
                id
                message
                type
              }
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
            result = self.execute_query(query, {"actionStepId": action_step_id})
            return result.get("actionStepGroups", [])
        except Exception as exc:  # pylint: disable=broad-except
            logger.error("Failed to get action step groups for %s: %s", action_step_id, exc)
            return []


def _candidate_paths() -> List[Path]:
    root = Path(__file__).resolve().parent.parent
    return [
        Path(os.environ.get("DOSS_AUTH_TOKEN_FILE", "")),
        Path(os.environ.get("DOSS_AUTH_TOKEN_PATH", "")),
        root / "DOSS_AUTH_TOKEN.txt",
        root / ".env",
        root / "config.json",
    ]


def get_auth_token() -> str:
    """Get authentication token from environment or config file."""

    token = os.environ.get("DOSS_AUTH_TOKEN")
    if token:
        return token

    for path in _candidate_paths():
        if not path:
            continue
        if path.suffix == ".txt" and path.exists():
            return path.read_text(encoding="utf-8").strip()
        if path.name == ".env" and path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.startswith("DOSS_AUTH_TOKEN="):
                    return line.split("=", 1)[1].strip()
        if path.name == "config.json" and path.exists():
            config = json.loads(path.read_text(encoding="utf-8"))
            if "auth_token" in config:
                return config["auth_token"]

    raise ValueError(
        "No authentication token found. Set DOSS_AUTH_TOKEN or provide DOSS_AUTH_TOKEN.txt/.env/config.json",
    )


def create_api_client(org_id: Optional[str] = None, api_url: Optional[str] = None) -> WorkflowAPI:
    """Create a configured API client."""

    auth_token = get_auth_token()
    config = DossAPIConfig(
        auth_token=auth_token,
        organization_id=org_id,
        api_url=api_url or "https://api-admin.doss.com/graphql",
    )
    return WorkflowAPI(config)

__all__ = ['DossAPIConfig', 'WorkflowAPI', 'get_auth_token', 'create_api_client']
