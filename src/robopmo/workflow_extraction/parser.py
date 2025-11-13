"""Parser for workflow JSON configurations."""

from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger(__name__)


class WorkflowParser:
    """Parses workflow JSON configurations to extract structured information."""

    def __init__(self) -> None:
        self.ref_patterns = {
            "step_input": re.compile(r"\$\$DOSS_ACTIONS_STEP_INPUT\.([^.]+)\.(.+)"),
            "step_output": re.compile(r"\$\$DOSS_ACTIONS_STEP_OUTPUT\.([^.]+)\.(.+)"),
            "trigger": re.compile(r"\$\$DOSS_ACTIONS_STEP_INPUT\.trigger\.([^.]+)\.(.+)"),
            "datastore": re.compile(r"\$\$DOSS_DATASTORE_VARIABLE\.([^.]+)"),
            "table_column": re.compile(r"TableColumn:([^:]+):([^:]+)"),
            "form_field": re.compile(r"FormField:([^:]+):([^:]+)"),
            "action_step": re.compile(r"ActionStep:([^:]+):([^:]+)"),
        }

    # ------------------------------------------------------------------
    # Parsing helpers used across the codebase
    # ------------------------------------------------------------------

    def parse_workflow_json(self, workflow_json: Dict[str, Any]) -> Dict[str, Any]:
        parsed = {
            "id": workflow_json.get("id"),
            "name": workflow_json.get("name"),
            "description": workflow_json.get("description"),
            "triggers": [],
            "steps": [],
            "variables": [],
            "references": {"tables": set(), "fields": set(), "lookups": []},
        }

        for action in workflow_json.get("actions", []):
            action_data = self.parse_action_json(action)
            parsed["triggers"].extend(action_data.get("triggers", []))
            parsed["steps"].extend(action_data.get("steps", []))
            parsed["variables"].extend(action_data.get("variables", []))

            references = action_data.get("references", {})
            parsed["references"]["tables"].update(references.get("tables", set()))
            parsed["references"]["fields"].update(references.get("fields", set()))
            parsed["references"]["lookups"].extend(references.get("lookups", []))

        parsed["references"]["tables"] = list(parsed["references"]["tables"])
        parsed["references"]["fields"] = list(parsed["references"]["fields"])
        return parsed

    def parse_action_json(self, action_json: Dict[str, Any]) -> Dict[str, Any]:
        parsed = {
            "id": action_json.get("id"),
            "name": action_json.get("name"),
            "triggers": [],
            "steps": [],
            "variables": [],
            "references": {"tables": set(), "fields": set(), "lookups": []},
        }

        if "triggers" in action_json:
            parsed["triggers"] = self._parse_triggers(action_json["triggers"])

        for step in action_json.get("steps", []):
            step_data = self._parse_step(step)
            parsed["steps"].append(step_data)
            table = step_data.get("table")
            if table:
                parsed["references"]["tables"].add(table)
            for field in step_data.get("fields", []):
                parsed["references"]["fields"].add(f"{table or 'unknown'}:{field}")

        if "datastoreVariables" in action_json:
            parsed["variables"] = self._parse_datastore_variables(action_json["datastoreVariables"])

        return parsed

    def extract_tables_from_config(self, config: Dict[str, Any]) -> List[str]:
        if not config:
            return []
        tables: Set[str] = set()
        table_id = config.get("tableId") or config.get("table")
        if isinstance(table_id, str):
            tables.add(table_id)
        tables.update(self._extract_table_references(config))
        selections = config.get("selectionsData")
        if isinstance(selections, dict):
            tables.update(self.extract_tables_from_config(selections))
        return list(tables)

    def extract_step_lineage(self, config: Dict[str, Any]) -> Dict[str, Set[str]]:
        lineage: Dict[str, Set[str]] = {"step_ids": set(), "step_slugs": set()}
        if not config:
            return lineage
        config_str = json.dumps(config)
        for match in re.finditer(r"previous-step\.([0-9a-fA-F-]{6,})", config_str):
            lineage["step_ids"].add(match.group(1))
        for match in re.finditer(r"ActionStep:([^:\"]+):([^:\"}]+)", config_str):
            lineage["step_slugs"].add(f"{match.group(1)}:{match.group(2)}")
        return lineage

    def extract_table_from_step(self, config: Dict[str, Any]) -> Optional[str]:
        if "tableId" in config:
            return config["tableId"]
        if "table" in config:
            return config["table"]
        selections = config.get("selectionsData")
        if isinstance(selections, dict):
            if "tableId" in selections:
                return selections["tableId"]
            tables = self._extract_table_references(selections)
            if tables:
                return tables[0]
        for value in config.values():
            if isinstance(value, dict):
                result = self.extract_table_from_step(value)
                if result:
                    return result
        return None

    def extract_fields_from_step(self, config: Dict[str, Any]) -> List[str]:
        fields: Set[str] = set()
        if "fields" in config:
            value = config["fields"]
            if isinstance(value, list):
                fields.update(
                    item.get("id") or item.get("fieldId")
                    for item in value
                    if isinstance(item, dict)
                )
            elif isinstance(value, dict):
                fields.update(value.keys())
        if "selectionsData" in config:
            fields.update(self._extract_field_references(config["selectionsData"]))
        for key, value in config.items():
            if key in {"fields", "selectionsData"}:
                continue
            if isinstance(value, dict):
                fields.update(self.extract_fields_from_step(value))
        return [field for field in fields if field]

    def extract_step_references(self, config: Dict[str, Any]) -> List[str]:
        references: Set[str] = set()
        config_str = json.dumps(config)
        for match in self.ref_patterns["step_input"].finditer(config_str):
            step_id = match.group(1)
            if step_id != "trigger":
                references.add(step_id)
        for match in self.ref_patterns["step_output"].finditer(config_str):
            references.add(match.group(1))
        for match in self.ref_patterns["action_step"].finditer(config_str):
            references.add(match.group(1))
        return list(references)

    # ------------------------------------------------------------------
    # Internal parsing helpers
    # ------------------------------------------------------------------

    def _parse_triggers(self, triggers_data: Any) -> List[Dict[str, Any]]:
        triggers: List[Dict[str, Any]] = []
        if isinstance(triggers_data, list):
            for trigger in triggers_data:
                triggers.append(self._parse_single_trigger(trigger))
        elif isinstance(triggers_data, dict):
            triggers.append(self._parse_single_trigger(triggers_data))
        return triggers

    def _parse_single_trigger(self, trigger_data: Dict[str, Any]) -> Dict[str, Any]:
        parsed = {
            "type": trigger_data.get("type", "UNKNOWN"),
            "id": trigger_data.get("id"),
            "name": trigger_data.get("name"),
            "configuration": {},
        }

        config = trigger_data.get("configuration", {})
        if config:
            table_refs = self._extract_table_references(config)
            if table_refs:
                parsed["table_references"] = table_refs
            field_refs = self._extract_field_references(config)
            if field_refs:
                parsed["field_references"] = field_refs
            parsed["configuration"] = self._simplify_configuration(config)
        return parsed

    def _parse_step(self, step_data: Dict[str, Any]) -> Dict[str, Any]:
        parsed = {
            "id": step_data.get("id"),
            "name": step_data.get("name"),
            "type": step_data.get("type", "UNKNOWN"),
            "order": step_data.get("order", 0),
            "configuration": {},
        }

        config = step_data.get("configuration") or step_data.get("selectionsData") or {}
        table = self.extract_table_from_step(config)
        if table:
            parsed["table"] = table
        fields = self.extract_fields_from_step(config)
        if fields:
            parsed["fields"] = fields
        step_refs = self.extract_step_references(config)
        if step_refs:
            parsed["step_references"] = step_refs
        parsed["configuration"] = self._simplify_configuration(config)
        return parsed

    def _parse_datastore_variables(self, vars_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        variables: List[Dict[str, Any]] = []
        for var in vars_data:
            variables.append(
                {
                    "id": var.get("id"),
                    "name": var.get("name"),
                    "type": var.get("type", "STRING"),
                    "default_value": var.get("defaultValue"),
                    "description": var.get("description"),
                }
            )
        return variables

    def _extract_table_references(self, data: Any) -> List[str]:
        tables: Set[str] = set()
        if isinstance(data, str):
            tables.update(match[0] for match in self.ref_patterns["table_column"].findall(data))
        elif isinstance(data, dict):
            for value in data.values():
                tables.update(self._extract_table_references(value))
        elif isinstance(data, list):
            for item in data:
                tables.update(self._extract_table_references(item))
        return list(tables)

    def _extract_field_references(self, data: Any) -> List[str]:
        fields: Set[str] = set()
        if isinstance(data, str):
            fields.update(match[1] for match in self.ref_patterns["table_column"].findall(data))
            fields.update(match[1] for match in self.ref_patterns["form_field"].findall(data))
        elif isinstance(data, dict):
            for value in data.values():
                fields.update(self._extract_field_references(value))
        elif isinstance(data, list):
            for item in data:
                fields.update(self._extract_field_references(item))
        return list(fields)

    def _simplify_configuration(self, config: Dict[str, Any]) -> Dict[str, Any]:
        simplified: Dict[str, Any] = {}
        for key, value in config.items():
            if isinstance(value, str):
                simplified_value = self._simplify_reference(value)
                if simplified_value != value:
                    simplified[key] = simplified_value
                elif not value.startswith("$$DOSS"):
                    simplified[key] = value
            elif isinstance(value, (int, float, bool)) or value is None:
                simplified[key] = value
            elif isinstance(value, dict):
                nested = self._simplify_configuration(value)
                if nested:
                    simplified[key] = nested
            elif isinstance(value, list) and value:
                simplified_list = []
                for item in value:
                    if isinstance(item, dict):
                        nested_item = self._simplify_configuration(item)
                        if nested_item:
                            simplified_list.append(nested_item)
                    else:
                        simplified_list.append(item)
                if simplified_list:
                    simplified[key] = simplified_list
        return simplified

    def _simplify_reference(self, ref: str) -> str:
        match = self.ref_patterns["step_input"].match(ref)
        if match:
            step = match.group(1)
            path = match.group(2)
            if step == "trigger":
                path = (
                    path.replace("ActionAutoTrigger:", "")
                    .replace("FormPage:", "")
                    .replace("FormCategory:", "")
                    .replace("FormField:", "")
                )
                path = re.sub(r":[^.]+", "", path)
                return f"@trigger.{path}"
            return f"@step.{step}.{path.split('.')[-1]}"

        match = self.ref_patterns["step_output"].match(ref)
        if match:
            step = match.group(1)
            path = match.group(2)
            return f"@step.{step}.{path.split('.')[-1]}"

        match = self.ref_patterns["datastore"].match(ref)
        if match:
            return f"@datastore.{match.group(1)}"

        return ref

__all__ = ['WorkflowParser']
