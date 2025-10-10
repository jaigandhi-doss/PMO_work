"""Utilities for building table-level dependency graphs from workflow extractions."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set

from .parser import WorkflowParser


READ_STEP_TYPES = {
    "TABLE_QUERY",
    "QUERY",
}

WRITE_STEP_TYPES = {
    "INSERT_TABLE_ROW",
    "CREATE_TABLE_ROW",
    "UPDATE_TABLE_ROW",
    "DELETE_TABLE_ROW",
    "UPDATE_CELL",
}


def _slugify(value: str) -> str:
    return (
        value.replace(" ", "_")
        .replace("/", "_")
        .replace("-", "_")
        .replace("__", "_")
        .lower()
    )


@dataclass
class TableNode:
    key: str
    table_id: Optional[str] = None
    name: Optional[str] = None
    aliases: Set[str] = field(default_factory=set)

    def to_dict(self) -> Dict[str, Any]:
        data = {
            "key": self.key,
            "aliases": sorted(self.aliases),
        }
        if self.table_id:
            data["table_id"] = self.table_id
        if self.name:
            data["name"] = self.name
        return data


@dataclass
class TableEdge:
    edge_id: str
    edge_type: str  # read | write | trigger
    source_tables: List[str]
    target_tables: List[str]
    metadata: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "edge_id": self.edge_id,
            "edge_type": self.edge_type,
            "source_tables": self.source_tables,
            "target_tables": self.target_tables,
            "metadata": self.metadata,
        }


class TableGraphBuilder:
    """Builds table dependency graph artifacts from action extraction outputs."""

    def __init__(self, data_model: Optional[Dict[str, Any]] = None):
        self.parser = WorkflowParser()
        self._nodes: Dict[str, TableNode] = {}
        self._edges: List[TableEdge] = []
        self.table_id_to_name: Dict[str, str] = {}
        self.slug_to_table_id: Dict[str, str] = {}
        self.step_id_to_table: Dict[str, str] = {}
        self.step_slug_to_table: Dict[str, str] = {}
        self.alias_lookup: Dict[str, str] = {}

        if data_model:
            self.ingest_data_model(data_model)

    # ------------------------------------------------------------------
    # Data model handling
    # ------------------------------------------------------------------

    def ingest_data_model(self, data_model: Dict[str, Any]) -> None:
        tables = data_model.get("tables", {})
        for table_id, table_info in tables.items():
            name = table_info.get("name")
            slug = _slugify(name) if name else None
            self.table_id_to_name[table_id] = name or table_id
            if slug:
                self.slug_to_table_id[slug] = table_id

    def load_data_model(self, path: str) -> None:
        with open(path, "r", encoding="utf-8") as handle:
            data_model = json.load(handle)
        self.ingest_data_model(data_model)

    def _reset(self) -> None:
        self._nodes = {}
        self._edges = []
        self.step_id_to_table = {}
        self.step_slug_to_table = {}
        self.alias_lookup = {}

    def _assemble_results(self) -> Dict[str, Any]:
        nodes = [node.to_dict() for node in self._nodes.values()]
        edges = [edge.to_dict() for edge in self._edges]

        summary = {
            "node_count": len(nodes),
            "edge_count": len(edges),
            "read_edges": sum(1 for e in edges if e["edge_type"] == "read"),
            "write_edges": sum(1 for e in edges if e["edge_type"] == "write"),
            "trigger_edges": sum(1 for e in edges if e["edge_type"] == "trigger"),
        }

        return {"nodes": nodes, "edges": edges, "summary": summary}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build_from_extraction_dir(self, extraction_dir: str, action_filter: Optional[Set[str]] = None) -> Dict[str, Any]:
        self._reset()
        extraction_path = Path(extraction_dir)
        index_path = extraction_path / "action_index.json"
        json_dir = extraction_path / "action_jsons"

        if not index_path.exists():
            raise FileNotFoundError(f"Missing action_index.json in {extraction_dir}")
        if not json_dir.exists():
            raise FileNotFoundError(f"Missing action_jsons directory in {extraction_dir}")

        with open(index_path, "r", encoding="utf-8") as handle:
            action_index = json.load(handle)

        for action_entry in action_index:
            action_id = action_entry["id"]
            if action_filter and action_id not in action_filter:
                continue

            action_file = json_dir / action_entry["filename"]
            if not action_file.exists():
                continue

            with open(action_file, "r", encoding="utf-8") as handle:
                action_payload = json.load(handle)

            self._process_action(action_payload)

        return self._assemble_results()

    def build_from_action_payload(self, action_payload: Dict[str, Any]) -> Dict[str, Any]:
        self._reset()
        self._process_action(action_payload)
        return self._assemble_results()

    def build_from_action_file(self, action_path: str) -> Dict[str, Any]:
        with open(action_path, "r", encoding="utf-8") as handle:
            action_payload = json.load(handle)
        return self.build_from_action_payload(action_payload)

    def export_adjacency_rows(self) -> List[Dict[str, Any]]:
        rows: List[Dict[str, Any]] = []
        for edge in self._edges:
            sources = edge.source_tables or [None]
            targets = edge.target_tables or [None]
            for source in sources:
                for target in targets:
                    rows.append(
                        {
                            "edge_id": edge.edge_id,
                            "edge_type": edge.edge_type,
                            "source_table": source,
                            "target_table": target,
                            **edge.metadata,
                        }
                    )
        return rows

    def dependency_pairs(self, include_edge_types: Optional[Set[str]] = None):
        for edge in self._edges:
            if include_edge_types and edge.edge_type not in include_edge_types:
                continue
            sources = edge.source_tables or [None]
            targets = edge.target_tables or [None]
            for source in sources:
                for target in targets:
                    if source and target:
                        yield source, target, edge

    def get_table_label(self, table_ref: str) -> str:
        if table_ref in self.table_id_to_name:
            return self.table_id_to_name[table_ref]
        node = self._nodes.get(table_ref)
        if node and node.name:
            return node.name
        return table_ref

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _process_action(self, action: Dict[str, Any]) -> None:
        action_id = action.get("id")
        action_name = action.get("name")
        action_slug = action.get("slug")
        workflow = action.get("workflow", {})
        workflow_id = workflow.get("id")
        workflow_name = workflow.get("name")
        workflow_slug = _slugify(workflow_name or "") if workflow_name else action_slug or ""

        steps = action.get("steps", [])

        self._traverse_steps(
            steps,
            workflow_slug=workflow_slug,
            action_id=action_id,
            action_name=action_name,
            workflow_id=workflow_id,
            workflow_name=workflow_name,
            action_slug=action_slug,
            parent_path=[],
        )

        self._process_triggers(action, workflow_id, workflow_name, workflow_slug, action_id, action_name)

    def _traverse_steps(
        self,
        steps: Iterable[Dict[str, Any]],
        *,
        workflow_slug: str,
        action_id: Optional[str],
        action_name: Optional[str],
        workflow_id: Optional[str],
        workflow_name: Optional[str],
        action_slug: Optional[str],
        parent_path: List[str],
    ) -> None:
        for step in steps:
            step_id = step.get("id")
            step_name = step.get("name")
            step_type = step.get("type") or "UNKNOWN"
            step_slug = step.get("slug")

            current_path = parent_path + ([step_slug] if step_slug else [])

            selections = step.get("selectionsData", {})
            slugified = step.get("slugifiedSelectionsData") or selections

            raw_table = selections.get("tableId") or selections.get("table")
            slug_table = slugified.get("tableId") if isinstance(slugified, dict) else None
            if not slug_table and isinstance(slugified, dict):
                slug_table = slugified.get("table")

            primary_ref = self._normalize_table_ref(raw_table)
            if (not primary_ref or primary_ref not in self.table_id_to_name) and slug_table:
                slug_ref = self._normalize_table_ref(slug_table)
                if slug_ref:
                    primary_ref = slug_ref

            if primary_ref:
                self.step_id_to_table[step_id] = primary_ref
                if workflow_slug and step_slug:
                    self.step_slug_to_table[f"{workflow_slug}:{step_slug}"] = primary_ref
                self._ensure_node(primary_ref)

            referenced_tables = set(self._collect_tables_from_step(step))
            for table_ref in referenced_tables:
                self._ensure_node(table_ref)

            fields_referenced: Set[str] = set(self.parser.extract_fields_from_step(selections or {}))
            if isinstance(slugified, dict):
                fields_referenced.update(self.parser.extract_fields_from_step(slugified))
            fields_list = sorted(fields_referenced)
            lineage = self.parser.extract_step_lineage(selections or {})
            if isinstance(slugified, dict):
                slug_lineage = self.parser.extract_step_lineage(slugified)
                lineage["step_ids"].update(slug_lineage["step_ids"])
                lineage["step_slugs"].update(slug_lineage["step_slugs"])

            lineage_tables = self._resolve_lineage_tables(lineage)
            for table_ref in lineage_tables:
                self._ensure_node(table_ref)

            if step_type in READ_STEP_TYPES and primary_ref:
                edge = TableEdge(
                    edge_id=f"{action_id}:{step_id}",
                    edge_type="read",
                    source_tables=[primary_ref],
                    target_tables=[],
                    metadata=self._edge_metadata(
                        action_id,
                        action_name,
                        workflow_id,
                        workflow_name,
                        step_id,
                        step_name,
                        step_type,
                        current_path,
                        fields_list,
                    ),
                )
                self._edges.append(edge)

            if step_type in WRITE_STEP_TYPES and primary_ref:
                source_tables = sorted(referenced_tables.union(lineage_tables) - {primary_ref})
                edge = TableEdge(
                    edge_id=f"{action_id}:{step_id}",
                    edge_type="write",
                    source_tables=source_tables,
                    target_tables=[primary_ref],
                    metadata=self._edge_metadata(
                        action_id,
                        action_name,
                        workflow_id,
                        workflow_name,
                        step_id,
                        step_name,
                        step_type,
                        current_path,
                        fields_list,
                    ),
                )
                self._edges.append(edge)

            for group in step.get("actionStepGroups", []) or []:
                group_steps = group.get("actionSteps", [])
                group_slug = group.get("slug") or group.get("name")
                next_path = current_path + ([group_slug] if group_slug else [])
                self._traverse_steps(
                    group_steps,
                    workflow_slug=workflow_slug,
                    action_id=action_id,
                    action_name=action_name,
                    workflow_id=workflow_id,
                    workflow_name=workflow_name,
                    action_slug=action_slug,
                    parent_path=next_path,
                )

    def _collect_tables_from_step(self, step: Dict[str, Any]) -> Set[str]:
        tables: Set[str] = set()
        selections = step.get("selectionsData")
        slugified = step.get("slugifiedSelectionsData")

        if isinstance(selections, dict):
            tables.update(self._normalize_many(self.parser.extract_tables_from_config(selections)))
        if isinstance(slugified, dict):
            tables.update(self._normalize_many(self.parser.extract_tables_from_config(slugified)))

        return tables

    def _resolve_lineage_tables(self, lineage: Dict[str, Set[str]]) -> Set[str]:
        tables: Set[str] = set()
        for step_id in lineage.get("step_ids", set()):
            table_ref = self.step_id_to_table.get(step_id)
            if table_ref:
                tables.add(table_ref)
        for slug in lineage.get("step_slugs", set()):
            table_ref = self.step_slug_to_table.get(slug)
            if table_ref:
                tables.add(table_ref)
        return tables

    def _process_triggers(
        self,
        action: Dict[str, Any],
        workflow_id: Optional[str],
        workflow_name: Optional[str],
        workflow_slug: str,
        action_id: Optional[str],
        action_name: Optional[str],
    ) -> None:
        trigger_targets = self._first_step_tables(action)

        def emit_trigger_edge(source_table: Optional[str], trigger_meta: Dict[str, Any]) -> None:
            if not source_table:
                return
            self._ensure_node(source_table)
            metadata = self._edge_metadata(
                action_id,
                action_name,
                workflow_id,
                workflow_name,
                step_id=trigger_meta.get("id"),
                step_name=trigger_meta.get("name") or trigger_meta.get("type"),
                step_type="TRIGGER",
                path=[],
                fields=[],
            )
            metadata["trigger_type"] = trigger_meta.get("type")
            edge = TableEdge(
                edge_id=f"{action_id}:trigger:{trigger_meta.get('id')}",
                edge_type="trigger",
                source_tables=[source_table],
                target_tables=sorted(trigger_targets),
                metadata=metadata,
            )
            self._edges.append(edge)

        auto_trigger = action.get("autoTrigger")
        if auto_trigger:
            table_ref = self._normalize_table_ref(auto_trigger.get("triggerMetadata", {}).get("tableId"))
            emit_trigger_edge(table_ref, auto_trigger)

        for manual in action.get("manualTriggers", []) or []:
            workspace = manual.get("parentWorkspace", {})
            table = workspace.get("table", {})
            table_ref = self._normalize_table_ref(table.get("id"))
            emit_trigger_edge(table_ref, manual)

        for freq in action.get("frequencyTriggers", []) or []:
            table_ref = self._normalize_table_ref(freq.get("tableId"))
            emit_trigger_edge(table_ref, freq)

        api_trigger = action.get("apiTrigger")
        if api_trigger:
            emit_trigger_edge(None, api_trigger)

    def _first_step_tables(self, action: Dict[str, Any]) -> Set[str]:
        tables: Set[str] = set()
        for step in action.get("steps", []) or []:
            table_ref = self._normalize_table_ref(step.get("selectionsData", {}).get("tableId"))
            if table_ref:
                tables.add(table_ref)
        return tables

    def _edge_metadata(
        self,
        action_id: Optional[str],
        action_name: Optional[str],
        workflow_id: Optional[str],
        workflow_name: Optional[str],
        step_id: Optional[str],
        step_name: Optional[str],
        step_type: Optional[str],
        path: List[str],
        fields: List[str],
    ) -> Dict[str, Any]:
        return {
            "action_id": action_id,
            "action_name": action_name,
            "workflow_id": workflow_id,
            "workflow_name": workflow_name,
            "step_id": step_id,
            "step_name": step_name,
            "step_type": step_type,
            "path": path,
            "fields": fields,
        }

    def _normalize_many(self, refs: Iterable[str]) -> Set[str]:
        return {ref for ref in (self._normalize_table_ref(r) for r in refs) if ref}

    def _normalize_table_ref(self, ref: Optional[str]) -> Optional[str]:
        if not ref or not isinstance(ref, str):
            return None

        if ref in self.alias_lookup:
            return self.alias_lookup[ref]

        if ref.startswith("Table:"):
            slug = ref.split(":", 1)[1]
            table_id = self.slug_to_table_id.get(slug)
            if table_id:
                self.alias_lookup[ref] = table_id
                self.alias_lookup[slug] = table_id
                return table_id
            self.alias_lookup[ref] = slug
            self.alias_lookup[slug] = slug
            return slug

        if len(ref) >= 32 and all(c.isalnum() or c == "-" for c in ref):
            self.alias_lookup.setdefault(ref, ref)
            return ref

        if ref in self.slug_to_table_id:
            table_id = self.slug_to_table_id[ref]
            self.alias_lookup[ref] = table_id
            return table_id

        self.alias_lookup.setdefault(ref, ref)
        return ref

    def _ensure_node(self, table_ref: str) -> None:
        if table_ref in self._nodes:
            return

        name = self.table_id_to_name.get(table_ref)
        node = TableNode(
            key=table_ref,
            table_id=table_ref if table_ref in self.table_id_to_name else None,
            name=name,
        )

        for alias, canonical in self.alias_lookup.items():
            if canonical == table_ref and alias != table_ref:
                node.aliases.add(alias)

        self._nodes[table_ref] = node

__all__ = ['TableGraphBuilder']
