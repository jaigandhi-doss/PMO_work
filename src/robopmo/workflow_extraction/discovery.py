"""Workflow discovery and extraction logic."""

from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Any, Dict, List, Optional, Set

from .api import WorkflowAPI
from .models import (
    DatastoreVariable,
    TriggerType,
    StepType,
    Workflow,
    WorkflowAction,
    WorkflowExtraction,
    WorkflowRelationship,
    WorkflowStatus,
    WorkflowStep,
    WorkflowTrigger,
)
from .parser import WorkflowParser

logger = logging.getLogger(__name__)


class WorkflowDiscovery:
    """Discovers and extracts all workflows from a DOSS organization."""

    def __init__(self, api: WorkflowAPI, max_workers: int = 5):
        self.api = api
        self.parser = WorkflowParser()
        self.max_workers = max_workers
        self.discovered_workflows: Dict[str, Workflow] = {}
        self.discovered_actions: Dict[str, WorkflowAction] = {}
        self.relationships: List[WorkflowRelationship] = []

    def discover_organization_workflows(self, org_id: str) -> WorkflowExtraction:
        logger.info("Starting workflow discovery for organization: %s", org_id)

        extraction = WorkflowExtraction(
            organization_id=org_id,
            organization_name="",
            extraction_timestamp=datetime.now(),
        )

        try:
            org_data = self.api.get_organization(org_id)
            if org_data and org_data.get("organization"):
                extraction.organization_name = org_data["organization"].get("name", "")
                logger.info("Organization: %s", extraction.organization_name)

            workflows = self._discover_workflows(org_id)
            extraction.workflows = workflows
            extraction.relationships = self._build_relationships()
            extraction.statistics = self._generate_statistics(extraction)

            logger.info("Discovery complete. Found %d workflows.", len(workflows))
        except Exception as exc:  # pylint: disable=broad-except
            logger.error("Error during workflow discovery: %s", exc)
            extraction.errors.append(str(exc))

        return extraction

    def _discover_workflows(self, org_id: str) -> List[Workflow]:
        workflows: List[Workflow] = []

        try:
            workflow_list = self.api.list_workflows(org_id)
            logger.info("Found %d workflows", len(workflow_list))

            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                futures = {
                    executor.submit(self._process_workflow, wf_data["id"]): wf_data["id"]
                    for wf_data in workflow_list
                }

                for future in as_completed(futures):
                    workflow_id = futures[future]
                    try:
                        workflow = future.result()
                        if workflow:
                            workflows.append(workflow)
                            self.discovered_workflows[workflow_id] = workflow
                    except Exception as exc:  # pylint: disable=broad-except
                        logger.error("Error processing workflow %s: %s", workflow_id, exc)
        except Exception as exc:  # pylint: disable=broad-except
            logger.error("Error listing workflows: %s", exc)

        return workflows

    def _process_workflow(self, workflow_id: str) -> Optional[Workflow]:
        try:
            logger.debug("Processing workflow: %s", workflow_id)
            wf_detail = self.api.get_workflow_detail(workflow_id)
            if not wf_detail:
                return None

            try:
                wf_json = self.api.download_workflow_json(workflow_id)
            except Exception as exc:  # pylint: disable=broad-except
                logger.warning("Could not download workflow JSON for %s: %s", workflow_id, exc)
                wf_json = None

            workflow = Workflow(
                id=wf_detail["id"],
                name=wf_detail["name"],
                description=wf_detail.get("description"),
                status=WorkflowStatus(wf_detail.get("status", "ACTIVE")),
                is_user_visible=wf_detail.get("isUserVisible", True),
                created_at=self._parse_datetime(wf_detail.get("createdAt")),
                updated_at=self._parse_datetime(wf_detail.get("updatedAt")),
                raw_configuration=wf_json,
            )

            for action_data in wf_detail.get("actions", []):
                action = self._process_action(action_data["id"], workflow_id, workflow.name)
                if action:
                    workflow.actions.append(action)
                    self.discovered_actions[action.id] = action

            workflow.tables_referenced = self._extract_workflow_tables(workflow, "referenced")
            workflow.tables_modified = self._extract_workflow_tables(workflow, "modified")

            return workflow
        except Exception as exc:  # pylint: disable=broad-except
            logger.error("Error processing workflow %s: %s", workflow_id, exc)
            return None

    def _process_action(self, action_id: str, workflow_id: str, workflow_name: str) -> Optional[WorkflowAction]:
        try:
            logger.debug("Processing action: %s", action_id)
            action_detail = self.api.get_action_detail(action_id)
            if not action_detail:
                return None

            try:
                action_json = self.api.download_action_json(action_id)
            except Exception as exc:  # pylint: disable=broad-except
                logger.warning("Could not download action JSON for %s: %s", action_id, exc)
                action_json = None

            action = WorkflowAction(
                id=action_detail["id"],
                name=action_detail["name"],
                slug=action_detail.get("slug", ""),
                description=action_detail.get("description"),
                status=WorkflowStatus(action_detail.get("status", "ACTIVE")),
                order=action_detail.get("order", 0),
                alert_slack=action_detail.get("alertSlack", False),
                show_notification=action_detail.get("showNotification", False),
                workflow_id=workflow_id,
                workflow_name=workflow_name,
                validation_messages=[msg.get("message", "") for msg in action_detail.get("validationMessages", [])],
                raw_configuration=action_json,
            )

            action.triggers = self._extract_triggers(action_detail)
            action.steps = self._extract_steps(action_detail.get("steps", []))
            if "datastoreVariables" in action_detail:
                action.datastore_variables = self._extract_datastore_variables(action_detail["datastoreVariables"])

            return action
        except Exception as exc:  # pylint: disable=broad-except
            logger.error("Error processing action %s: %s", action_id, exc)
            return None

    def _extract_triggers(self, action_detail: Dict[str, Any]) -> List[WorkflowTrigger]:
        triggers: List[WorkflowTrigger] = []

        for trigger_data in action_detail.get("manualTriggers", []):
            triggers.append(
                WorkflowTrigger(
                    id=trigger_data["id"],
                    type=TriggerType.MANUAL,
                    name=trigger_data.get("name"),
                    configuration=trigger_data.get("configuration", {}),
                )
            )

        if action_detail.get("apiTrigger"):
            trigger_data = action_detail["apiTrigger"]
            triggers.append(
                WorkflowTrigger(
                    id=trigger_data["id"],
                    type=TriggerType.API,
                    configuration=trigger_data.get("configuration", {}),
                )
            )

        if action_detail.get("autoTrigger"):
            trigger_data = action_detail["autoTrigger"]
            trigger_type = trigger_data.get("triggerType", "AUTO")
            try:
                trigger_type_enum = TriggerType[trigger_type.upper()]
            except KeyError:
                trigger_type_enum = TriggerType.AUTO

            triggers.append(
                WorkflowTrigger(
                    id=trigger_data["id"],
                    type=trigger_type_enum,
                    configuration=trigger_data.get("configuration", {}),
                )
            )

        for trigger_data in action_detail.get("frequencyTriggers", []):
            triggers.append(
                WorkflowTrigger(
                    id=trigger_data["id"],
                    type=TriggerType.FREQUENCY,
                    cron_expression=trigger_data.get("cronExpression"),
                    configuration=trigger_data.get("configuration", {}),
                )
            )

        return triggers

    def _extract_steps(self, steps_data: List[Dict[str, Any]]) -> List[WorkflowStep]:
        steps: List[WorkflowStep] = []

        for step_data in steps_data:
            actual_type = None
            selections_data = step_data.get("selectionsData")
            if selections_data and isinstance(selections_data, dict):
                actual_type = selections_data.get("type", "").upper()
            if not actual_type:
                actual_type = step_data.get("type", "").upper()

            try:
                step_type_enum = StepType[actual_type]
            except KeyError:
                fallback_map = {
                    "SCRIPT": StepType.SCRIPT,
                    "BRANCH": StepType.CONDITIONAL,
                    "TABLE_QUERY": StepType.QUERY,
                    "INSERT_TABLE_ROW": StepType.CREATE_TABLE_ROW,
                }
                step_type_enum = fallback_map.get(actual_type, StepType.SCRIPT)
                logger.debug("Unknown step type: %s", actual_type)

            step = WorkflowStep(
                id=step_data["id"],
                name=step_data.get("name", ""),
                type=step_type_enum,
                order=step_data.get("order", 0),
                configuration=selections_data if selections_data else {},
            )

            if step.configuration:
                step.table_id = self.parser.extract_table_from_step(step.configuration)
                step.fields_referenced = self.parser.extract_fields_from_step(step.configuration)
                step.step_references = self.parser.extract_step_references(step.configuration)

            if step_data.get("actionStepGroup"):
                step.configuration["actionStepGroup"] = step_data["actionStepGroup"]

            steps.append(step)

        return steps

    def _extract_datastore_variables(self, vars_data: List[Dict[str, Any]]) -> List[DatastoreVariable]:
        variables: List[DatastoreVariable] = []
        for var_data in vars_data:
            variables.append(
                DatastoreVariable(
                    id=var_data["id"],
                    name=var_data.get("name", ""),
                    type=var_data.get("type", "STRING"),
                    default_value=var_data.get("defaultValue"),
                    description=var_data.get("description"),
                )
            )
        return variables

    def _extract_workflow_tables(self, workflow: Workflow, mode: str) -> List[str]:
        tables: Set[str] = set()
        for action in workflow.actions:
            for step in action.steps:
                if step.table_id:
                    if mode == "modified" and step.type in {
                        StepType.CREATE_TABLE_ROW,
                        StepType.UPDATE_TABLE_ROW,
                        StepType.DELETE_TABLE_ROW,
                    }:
                        tables.add(step.table_id)
                    elif mode == "referenced":
                        tables.add(step.table_id)
            for trigger in action.triggers:
                if trigger.table_id and mode == "referenced":
                    tables.add(trigger.table_id)
        return list(tables)

    def _build_relationships(self) -> List[WorkflowRelationship]:
        relationships: List[WorkflowRelationship] = []

        for workflow in self.discovered_workflows.values():
            for action in workflow.actions:
                relationships.append(
                    WorkflowRelationship(
                        source_id=workflow.id,
                        source_name=workflow.name,
                        source_type="workflow",
                        target_id=action.id,
                        target_name=action.name,
                        target_type="action",
                        relationship_type="contains",
                    )
                )

                for step in action.steps:
                    for ref_step_id in step.step_references:
                        ref_step = self._find_step_by_id(ref_step_id)
                        if ref_step:
                            relationships.append(
                                WorkflowRelationship(
                                    source_id=step.id,
                                    source_name=step.name,
                                    source_type="step",
                                    target_id=ref_step_id,
                                    target_name=ref_step.name,
                                    target_type="step",
                                    relationship_type="depends_on",
                                )
                            )

                    if step.table_id:
                        rel_type = "modifies" if step.type in {
                            StepType.CREATE_TABLE_ROW,
                            StepType.UPDATE_TABLE_ROW,
                            StepType.DELETE_TABLE_ROW,
                        } else "reads"

                        relationships.append(
                            WorkflowRelationship(
                                source_id=step.id,
                                source_name=step.name,
                                source_type="step",
                                target_id=step.table_id,
                                target_name=step.table_name or step.table_id,
                                target_type="table",
                                relationship_type=rel_type,
                            )
                        )

        return relationships

    def _find_step_by_id(self, step_id: str) -> Optional[WorkflowStep]:
        for action in self.discovered_actions.values():
            for step in action.steps:
                if step.id == step_id:
                    return step
        return None

    def _generate_statistics(self, extraction: WorkflowExtraction) -> Dict[str, Any]:
        total_actions = sum(len(w.actions) for w in extraction.workflows)
        total_steps = sum(len(a.steps) for w in extraction.workflows for a in w.actions)
        total_triggers = sum(len(a.triggers) for w in extraction.workflows for a in w.actions)

        trigger_types: Dict[str, int] = {}
        step_types: Dict[str, int] = {}

        for workflow in extraction.workflows:
            for action in workflow.actions:
                for trigger in action.triggers:
                    trigger_type = trigger.type.value
                    trigger_types[trigger_type] = trigger_types.get(trigger_type, 0) + 1
                for step in action.steps:
                    step_type = step.type.value
                    step_types[step_type] = step_types.get(step_type, 0) + 1

        return {
            "total_workflows": len(extraction.workflows),
            "total_actions": total_actions,
            "total_steps": total_steps,
            "total_triggers": total_triggers,
            "total_relationships": len(extraction.relationships),
            "trigger_types": trigger_types,
            "step_types": step_types,
            "active_workflows": len(
                [w for w in extraction.workflows if w.status == WorkflowStatus.ACTIVE]
            ),
            "tables_referenced": len({t for w in extraction.workflows for t in w.tables_referenced}),
            "tables_modified": len({t for w in extraction.workflows for t in w.tables_modified}),
        }

    @staticmethod
    def _parse_datetime(dt_str: Optional[str]) -> Optional[datetime]:
        if not dt_str:
            return None
        try:
            return datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        except Exception:  # pylint: disable=broad-except
            return None

__all__ = ['WorkflowDiscovery']
