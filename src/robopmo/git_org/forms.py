"""Form synchronization - downloads v1 and v2 forms from DOSS."""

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

from .index import IndexManager, write_json_file, delete_removed_files, slugify


REQUEST_TIMEOUT = 30
MAX_RETRIES = 3


class FormSync:
    """Synchronizes forms (v1 and v2) to doss/forms/ directory."""

    def __init__(
        self,
        forms_dir: Path,
        api,  # DossAPI - not used directly
        org_id: str,
        concurrency: int = 3,
    ):
        self.forms_dir = forms_dir
        self.org_id = org_id
        self.concurrency = concurrency
        self.auth_token = get_auth_token()
        self.index_manager = IndexManager(forms_dir)

    def sync(self, verbose: bool = False) -> dict[str, Any]:
        """Sync all forms from DOSS.

        Returns:
            Dict with 'synced', 'deleted', and 'errors' counts
        """
        self.forms_dir.mkdir(parents=True, exist_ok=True)

        result = {
            "synced": 0,
            "deleted": 0,
            "errors": [],
        }

        # Fetch form lists
        try:
            org_forms = self._fetch_organization_forms()
        except Exception as e:
            result["errors"].append(f"Failed to fetch forms: {e}")
            return result

        v1_forms = org_forms.get("forms", []) or []
        v2_forms = org_forms.get("formsV2", []) or []

        # Always print form counts for debugging
        print(f"    Found {len(v1_forms)} v1 forms, {len(v2_forms)} v2 forms")

        # Build form metadata list
        form_metas = []
        for form in v1_forms:
            form_metas.append({
                "id": form["id"],
                "name": form.get("name", ""),
                "version": "v1",
            })
        for form in v2_forms:
            form_metas.append({
                "id": form["id"],
                "name": form.get("name", ""),
                "version": "v2",
            })

        # Process forms with concurrency
        index = {}
        current_ids = set()
        errors = []

        with ThreadPoolExecutor(max_workers=self.concurrency) as executor:
            futures = {
                executor.submit(self._process_form, meta, verbose): meta
                for meta in form_metas
            }

            for future in as_completed(futures):
                meta = futures[future]
                try:
                    form_data = future.result()
                    if form_data:
                        current_ids.add(meta["id"])
                        result["synced"] += 1

                        # Build index entry
                        index[meta["id"]] = {
                            "name": meta["name"],
                            "slug": form_data.get("slug", ""),
                            "version": meta["version"],
                        }
                except Exception as e:
                    errors.append(f"Failed form {meta['name']}: {e}")

        result["errors"] = errors

        # Delete files for removed forms
        deleted = delete_removed_files(self.forms_dir, current_ids)
        result["deleted"] = len(deleted)

        # Save index
        self.index_manager.save_index(index)

        # Rebuild browse directory with v1/v2 subdirectories
        self._rebuild_browse_by_version(index)

        return result

    def _rebuild_browse_by_version(self, index: dict[str, Any]) -> None:
        """Rebuild browse directory with v1 and v2 subdirectories."""
        import shutil
        import os

        browse_dir = self.forms_dir / "_browse"
        if browse_dir.exists():
            shutil.rmtree(browse_dir)

        v1_dir = browse_dir / "v1"
        v2_dir = browse_dir / "v2"
        v1_dir.mkdir(parents=True, exist_ok=True)
        v2_dir.mkdir(parents=True, exist_ok=True)

        used_slugs_v1: dict[str, int] = {}
        used_slugs_v2: dict[str, int] = {}

        for form_id, metadata in index.items():
            version = metadata.get("version", "v1")
            form_slug = slugify(metadata.get("name", "unnamed"))

            if version == "v1":
                target_dir = v1_dir
                used_slugs = used_slugs_v1
            else:
                target_dir = v2_dir
                used_slugs = used_slugs_v2

            # Handle duplicates
            if form_slug in used_slugs:
                used_slugs[form_slug] += 1
                form_slug = f"{form_slug}-{used_slugs[form_slug]}"
            else:
                used_slugs[form_slug] = 1

            symlink_path = target_dir / f"{form_slug}.json"
            target_path = os.path.join("..", "..", f"{form_id}.json")

            try:
                os.symlink(target_path, symlink_path)
            except OSError:
                pass

    def _process_form(self, meta: dict, verbose: bool) -> dict | None:
        """Fetch and save a single form."""
        try:
            if meta["version"] == "v1":
                form_data = self._fetch_form_v1(meta["id"])
            else:
                form_data = self._fetch_form_v2(meta["id"])

            if form_data:
                write_json_file(self.forms_dir / f"{meta['id']}.json", form_data)
                if verbose:
                    print(f"    [{meta['version']}] {meta['name']}")
                return form_data
        except Exception as e:
            if verbose:
                print(f"    ERROR: {meta['name']} - {e}")
            raise
        return None

    def _fetch_organization_forms(self) -> dict[str, list]:
        """Fetch form lists from the organization."""
        query = """query GetOrganization($organizationId: ID!) {
            organization(organizationId: $organizationId) {
                forms { id name }
                formsV2 { id name }
            }
        }"""

        response = self._make_request(query, {"organizationId": self.org_id})
        org = response.get("data", {}).get("organization", {})
        return {
            "forms": org.get("forms", []),
            "formsV2": org.get("formsV2", []),
        }

    def _fetch_form_v1(self, form_id: str) -> dict | None:
        """Fetch a v1 form's full details."""
        query = """query GetForm($formId: ID!) {
            form(formId: $formId) {
                id name slug isShareable
                pages {
                    id name slug order
                    categories {
                        id name slug order isArray allowFillAll
                        lookupTable { id name __typename }
                        fields {
                            id name slug type description order
                            defaultValue isEditable isRequired isVisible isArray isFrozen
                            displayImagesInline
                            lookupColumn { id name type table { id name __typename } __typename }
                            lookupFilterExpression { id __typename }
                            fieldOptions
                            __typename
                        }
                        __typename
                    }
                    __typename
                }
                buttons {
                    id name
                    parentWorkspace {
                        id
                        project { id name __typename }
                        table { id name __typename }
                        tableRow { id name table { id name __typename } __typename }
                        document { id name __typename }
                        __typename
                    }
                    __typename
                }
                formFiles {
                    id type
                    nameField { id name __typename }
                    formCategory { id name __typename }
                    __typename
                }
                __typename
            }
        }"""

        response = self._make_request(query, {"formId": form_id})
        return response.get("data", {}).get("form")

    def _fetch_form_v2(self, form_id: str) -> dict | None:
        """Fetch a v2 form's full details."""
        query = """query GetFormV2($formId: ID!) {
            formV2(formId: $formId) {
                id name slug
                blocks {
                    id order type metadata
                    input { id label __typename }
                    inputGroup { id label __typename }
                    parentBlock {
                        id order type metadata
                        input { id label __typename }
                        inputGroup { id label __typename }
                        __typename
                    }
                    childBlocks {
                        id order type metadata
                        input { id label __typename }
                        inputGroup { id label __typename }
                        __typename
                    }
                    __typename
                }
                buttons {
                    id name
                    parentWorkspace {
                        id
                        project { id name __typename }
                        table { id name __typename }
                        tableRow { id name table { id name __typename } __typename }
                        document { id name __typename }
                        __typename
                    }
                    __typename
                }
                __typename
            }
        }"""

        response = self._make_request(query, {"formId": form_id})
        return response.get("data", {}).get("formV2")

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
