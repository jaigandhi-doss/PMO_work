"""Action synchronization - downloads action JSONs from DOSS."""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config import get_auth_token, API_URL

from .index import IndexManager, write_json_file, delete_removed_files


REQUEST_TIMEOUT = 30
MAX_RETRIES = 3


class ActionSync:
    """Synchronizes workflow actions to doss/actions/ directory."""

    def __init__(
        self,
        actions_dir: Path,
        api,  # DossAPI - not used directly, we use urllib for actions
        org_id: str,
        concurrency: int = 3,
    ):
        self.actions_dir = actions_dir
        self.org_id = org_id
        self.concurrency = concurrency
        self.auth_token = get_auth_token()
        self.index_manager = IndexManager(actions_dir)

    def sync(self, verbose: bool = False) -> dict[str, Any]:
        """Sync all actions from DOSS.

        Returns:
            Dict with 'synced', 'deleted', 'broken', and 'errors' counts
        """
        self.actions_dir.mkdir(parents=True, exist_ok=True)

        result = {
            "synced": 0,
            "deleted": 0,
            "broken": 0,
            "errors": [],
        }

        # Fetch workflows to get action list
        try:
            workflows = self._fetch_workflows()
        except Exception as e:
            result["errors"].append(f"Failed to fetch workflows: {e}")
            return result

        # Extract action metadata from workflows
        action_metas = []
        for workflow in workflows:
            for action in workflow.get("actions", []):
                if action.get("type") == "Action":
                    action_metas.append({
                        "id": action["id"],
                        "name": action.get("name", ""),
                        "workflow_id": workflow["id"],
                        "workflow_name": workflow.get("name", ""),
                    })

        if verbose:
            print(f"    Found {len(action_metas)} actions across {len(workflows)} workflows")

        # Process actions with concurrency
        index = {}
        current_ids = set()

        with ThreadPoolExecutor(max_workers=self.concurrency) as executor:
            futures = {
                executor.submit(self._process_action, meta, verbose): meta
                for meta in action_metas
            }

            for future in as_completed(futures):
                meta = futures[future]
                try:
                    action_data, is_broken = future.result()
                    current_ids.add(meta["id"])

                    if is_broken:
                        result["broken"] += 1
                    else:
                        result["synced"] += 1

                    # Build index entry
                    index[meta["id"]] = {
                        "name": meta["name"],
                        "workflow_id": meta["workflow_id"],
                        "workflow_name": meta["workflow_name"],
                        "status": "BROKEN" if is_broken else "OK",
                    }
                except Exception as e:
                    result["errors"].append(f"Failed action {meta['name']}: {e}")

        # Delete files for removed actions
        deleted = delete_removed_files(self.actions_dir, current_ids)
        result["deleted"] = len(deleted)

        # Save index
        self.index_manager.save_index(index)

        # Rebuild browse directory with workflow subdirectories
        self.index_manager.rebuild_browse_dir(
            index,
            name_key="name",
            subdir_key="workflow_name",
        )

        return result

    def _process_action(self, meta: dict, verbose: bool) -> tuple[dict, bool]:
        """Fetch and save a single action.

        Returns:
            Tuple of (action_data, is_broken) where is_broken indicates
            if the action couldn't be fully fetched due to invalid references.
        """
        try:
            action_json = self._fetch_action_json(meta["id"])
            if action_json:
                write_json_file(self.actions_dir / f"{meta['id']}.json", action_json)
                if verbose:
                    print(f"    {meta['name']}")
                return action_json, False
        except Exception as e:
            error_msg = str(e)
            if verbose:
                print(f"    BROKEN: {meta['name']} - {error_msg}")

            # Create a stub file for the broken action
            stub_data = {
                "_status": "BROKEN",
                "_error": error_msg,
                "_fetch_failed": True,
                "id": meta["id"],
                "name": meta["name"],
                "workflow_id": meta["workflow_id"],
                "workflow_name": meta["workflow_name"],
            }
            write_json_file(self.actions_dir / f"{meta['id']}.json", stub_data)
            return stub_data, True

        # Action exists but returned no data
        return {"id": meta["id"], "name": meta["name"], "_status": "EMPTY"}, False

    def _fetch_workflows(self) -> list[dict]:
        """Fetch all workflows from the API."""
        query = """query GetWorkflows($organizationId: ID!) {
            allWorkflowsJson(organizationId: $organizationId)
        }"""

        response = self._make_request(query, {"organizationId": self.org_id})
        return response.get("data", {}).get("allWorkflowsJson", [])

    def _fetch_action_json(self, action_id: str) -> dict | None:
        """Fetch a single action's JSON from the API."""
        query = """query downloadActionJson($actionId: ID!) {
            downloadActionJson(actionId: $actionId)
        }"""

        response = self._make_request(query, {"actionId": action_id})
        action_data = response.get("data", {}).get("downloadActionJson")

        if action_data:
            if isinstance(action_data, str):
                return json.loads(action_data)
            return action_data
        return None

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
