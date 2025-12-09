"""Workflow metadata synchronization."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config import get_auth_token, API_URL

from .index import IndexManager, write_json_file, delete_removed_files


REQUEST_TIMEOUT = 30
MAX_RETRIES = 3


class WorkflowSync:
    """Synchronizes workflow metadata to doss/workflows/ directory.

    Note: This syncs workflow structure/metadata, not the full action JSONs.
    Action details are synced separately by ActionSync.
    """

    def __init__(self, workflows_dir: Path, api, org_id: str):
        self.workflows_dir = workflows_dir
        self.org_id = org_id
        self.auth_token = get_auth_token()
        self.index_manager = IndexManager(workflows_dir)

    def sync(self, verbose: bool = False) -> dict[str, Any]:
        """Sync all workflow metadata from DOSS.

        Returns:
            Dict with 'synced', 'deleted', and 'errors' counts
        """
        self.workflows_dir.mkdir(parents=True, exist_ok=True)

        result = {
            "synced": 0,
            "deleted": 0,
            "errors": [],
        }

        # Fetch all workflows
        try:
            workflows = self._fetch_workflows()
        except Exception as e:
            result["errors"].append(f"Failed to fetch workflows: {e}")
            return result

        # Always print workflow count for debugging
        print(f"    Found {len(workflows)} workflows")

        # Build index and write files
        index = {}
        current_ids = set()

        for workflow in workflows:
            workflow_id = workflow.get("id")
            if not workflow_id:
                continue

            current_ids.add(workflow_id)

            # Write workflow metadata
            try:
                write_json_file(self.workflows_dir / f"{workflow_id}.json", workflow)
                result["synced"] += 1

                if verbose:
                    print(f"    {workflow.get('name', workflow_id)}")
            except Exception as e:
                result["errors"].append(f"Failed to write workflow {workflow_id}: {e}")
                continue

            # Build index entry
            actions = workflow.get("actions", [])
            action_count = sum(1 for a in actions if a.get("type") == "Action")

            index[workflow_id] = {
                "name": workflow.get("name", ""),
                "slug": workflow.get("slug", ""),
                "action_count": action_count,
            }

        # Delete files for removed workflows
        deleted = delete_removed_files(self.workflows_dir, current_ids)
        result["deleted"] = len(deleted)

        # Save index
        self.index_manager.save_index(index)

        # Rebuild browse directory
        self.index_manager.rebuild_browse_dir(index, name_key="name")

        return result

    def _fetch_workflows(self) -> list[dict]:
        """Fetch all workflows from the API."""
        query = """query GetWorkflows($organizationId: ID!) {
            allWorkflowsJson(organizationId: $organizationId)
        }"""

        response = self._make_request(query, {"organizationId": self.org_id})
        return response.get("data", {}).get("allWorkflowsJson", [])

    def _make_request(self, query: str, variables: dict) -> dict:
        """Make a GraphQL request with retry logic."""
        request_body = json.dumps({
            "query": query,
            "variables": variables,
        }).encode("utf-8")

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                request = Request(
                    API_URL,
                    data=request_body,
                    headers={
                        "Authorization": f"Bearer {self.auth_token}",
                        "Content-Type": "application/json",
                        "X-Organization-ID": self.org_id,
                    },
                    method="POST",
                )

                with urlopen(request, timeout=REQUEST_TIMEOUT) as response:
                    data = json.loads(response.read().decode("utf-8"))
                    if "errors" in data:
                        raise Exception(f"GraphQL errors: {data['errors']}")
                    return data

            except (HTTPError, URLError) as e:
                if attempt < MAX_RETRIES:
                    time.sleep(2 ** attempt)
                else:
                    raise
            except Exception as e:
                if attempt < MAX_RETRIES:
                    time.sleep(2 ** attempt)
                else:
                    raise

        return {}
