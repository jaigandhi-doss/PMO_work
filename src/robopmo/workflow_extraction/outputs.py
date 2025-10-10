"""Output generators for workflow extraction results."""

from __future__ import annotations

import csv
import json
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from .models import Workflow, WorkflowAction, WorkflowExtraction, WorkflowStep

logger = logging.getLogger(__name__)


class WorkflowOutputGenerator:
    """Generates various output formats for workflow extraction results."""

    def __init__(self, data_model_csv: Optional[str] = None):
        self.data_model: Dict[str, Dict[str, Any]] = {}
        if data_model_csv and os.path.exists(data_model_csv):
            self._load_data_model(data_model_csv)

    def _load_data_model(self, csv_path: str) -> None:
        try:
            with open(csv_path, "r", encoding="utf-8") as handle:
                reader = csv.DictReader(handle)
                for row in reader:
                    table_id = row.get("Table ID", "")
                    field_id = row.get("Field ID", "")

                    if table_id and table_id not in self.data_model:
                        self.data_model[table_id] = {
                            "name": row.get("Table Name", ""),
                            "fields": {},
                        }

                    if table_id and field_id:
                        self.data_model[table_id]["fields"][field_id] = {
                            "name": row.get("Field Name", ""),
                            "type": row.get("Field Type", ""),
                        }
        except Exception as exc:  # pylint: disable=broad-except
            logger.warning("Could not load data model: %s", exc)

    def generate_all_outputs(self, extraction: WorkflowExtraction, output_dir: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        org_name = extraction.organization_name.replace(" ", "_") if extraction.organization_name else "Unknown_Org"
        output_path = Path(output_dir) / f"{org_name}_Workflows_{timestamp}"
        output_path.mkdir(parents=True, exist_ok=True)

        logger.info("Generating outputs in: %s", output_path)

        self.generate_csv(extraction, str(output_path / "workflows.csv"))
        self.generate_json(extraction, str(output_path / "workflows.json"))
        self.generate_markdown_report(extraction, str(output_path / "workflows_report.md"))
        self.generate_visualization_data(extraction, str(output_path / "workflows_viz.json"))
        self._generate_summary(extraction, str(output_path / "summary.txt"))

        logger.info("All outputs generated in: %s", output_path)
        return str(output_path)

    def generate_csv(self, extraction: WorkflowExtraction, output_file: str) -> None:
        with open(output_file, "w", newline="", encoding="utf-8") as handle:
            fieldnames = [
                "Workflow Name",
                "Workflow ID",
                "Workflow Status",
                "Action Name",
                "Action ID",
                "Action Order",
                "Step Name",
                "Step ID",
                "Step Type",
                "Step Order",
                "Table Referenced",
                "Table ID",
                "Fields Referenced",
                "Trigger Type",
                "Trigger Configuration",
                "Validation Messages",
            ]
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()

            for workflow in extraction.workflows:
                for action in workflow.actions:
                    trigger_info = ", ".join(t.type.value for t in action.triggers) if action.triggers else ""
                    for step in action.steps:
                        table_name = step.table_name
                        if not table_name and step.table_id and step.table_id in self.data_model:
                            table_name = self.data_model[step.table_id]["name"]

                        writer.writerow(
                            {
                                "Workflow Name": workflow.name,
                                "Workflow ID": workflow.id,
                                "Workflow Status": workflow.status.value,
                                "Action Name": action.name,
                                "Action ID": action.id,
                                "Action Order": action.order,
                                "Step Name": step.name,
                                "Step ID": step.id,
                                "Step Type": step.type.value,
                                "Step Order": step.order,
                                "Table Referenced": table_name or "",
                                "Table ID": step.table_id or "",
                                "Fields Referenced": ", ".join(step.fields_referenced),
                                "Trigger Type": trigger_info,
                                "Trigger Configuration": json.dumps(action.triggers[0].configuration)
                                if action.triggers
                                else "",
                                "Validation Messages": ", ".join(action.validation_messages),
                            }
                        )

        logger.info("CSV generated: %s", output_file)

    def generate_json(self, extraction: WorkflowExtraction, output_file: str) -> None:
        output_data: Dict[str, Any] = {
            "organization_id": extraction.organization_id,
            "organization_name": extraction.organization_name,
            "extraction_timestamp": extraction.extraction_timestamp.isoformat(),
            "statistics": extraction.statistics,
            "workflows": [],
            "relationships": [],
        }

        for workflow in extraction.workflows:
            wf_data = {
                "id": workflow.id,
                "name": workflow.name,
                "description": workflow.description,
                "status": workflow.status.value,
                "is_user_visible": workflow.is_user_visible,
                "created_at": workflow.created_at.isoformat() if workflow.created_at else None,
                "updated_at": workflow.updated_at.isoformat() if workflow.updated_at else None,
                "tables_referenced": workflow.tables_referenced,
                "tables_modified": workflow.tables_modified,
                "actions": [],
            }

            for action in workflow.actions:
                action_data = {
                    "id": action.id,
                    "name": action.name,
                    "slug": action.slug,
                    "description": action.description,
                    "status": action.status.value,
                    "order": action.order,
                    "alert_slack": action.alert_slack,
                    "show_notification": action.show_notification,
                    "validation_messages": action.validation_messages,
                    "triggers": [],
                    "steps": [],
                    "datastore_variables": [],
                }

                for trigger in action.triggers:
                    action_data["triggers"].append(
                        {
                            "id": trigger.id,
                            "type": trigger.type.value,
                            "name": trigger.name,
                            "configuration": trigger.configuration,
                            "table_id": trigger.table_id,
                            "cron_expression": trigger.cron_expression,
                        }
                    )

                for step in action.steps:
                    step_data = self._serialize_step(step)
                    action_data["steps"].append(step_data)

                for var in action.datastore_variables:
                    action_data["datastore_variables"].append(
                        {
                            "id": var.id,
                            "name": var.name,
                            "type": var.type,
                            "default_value": var.default_value,
                            "description": var.description,
                        }
                    )

                wf_data["actions"].append(action_data)

            output_data["workflows"].append(wf_data)

        for rel in extraction.relationships:
            output_data["relationships"].append(
                {
                    "source_id": rel.source_id,
                    "source_name": rel.source_name,
                    "source_type": rel.source_type,
                    "target_id": rel.target_id,
                    "target_name": rel.target_name,
                    "target_type": rel.target_type,
                    "relationship_type": rel.relationship_type,
                }
            )

        with open(output_file, "w", encoding="utf-8") as handle:
            json.dump(output_data, handle, indent=2)

        logger.info("JSON generated: %s", output_file)

    def generate_markdown_report(self, extraction: WorkflowExtraction, output_file: str) -> None:
        lines: List[str] = ["# Workflow Extraction Report", ""]
        lines.append(f"**Organization:** {extraction.organization_name}")
        lines.append(f"**Organization ID:** {extraction.organization_id}")
        lines.append(
            f"**Extraction Date:** {extraction.extraction_timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        lines.append("")

        if extraction.statistics:
            lines.append("## Summary Statistics\n")
            stats = extraction.statistics
            lines.extend(
                [
                    f"- **Total Workflows:** {stats.get('total_workflows', 0)}",
                    f"- **Total Actions:** {stats.get('total_actions', 0)}",
                    f"- **Total Steps:** {stats.get('total_steps', 0)}",
                    f"- **Total Triggers:** {stats.get('total_triggers', 0)}",
                    f"- **Active Workflows:** {stats.get('active_workflows', 0)}",
                    f"- **Tables Referenced:** {stats.get('tables_referenced', 0)}",
                    f"- **Tables Modified:** {stats.get('tables_modified', 0)}",
                    "",
                ]
            )

            if "trigger_types" in stats:
                lines.append("### Trigger Types")
                for trigger_type, count in stats["trigger_types"].items():
                    lines.append(f"- {trigger_type}: {count}")
                lines.append("")

            if "step_types" in stats:
                lines.append("### Step Types")
                for step_type, count in stats["step_types"].items():
                    lines.append(f"- {step_type}: {count}")
                lines.append("")

        lines.append("## Workflows\n")

        for workflow in extraction.workflows:
            lines.append(f"### {workflow.name}")
            lines.append(f"**ID:** `{workflow.id}`")
            lines.append(f"**Status:** {workflow.status.value}")
            if workflow.description:
                lines.append(f"**Description:** {workflow.description}")
            if workflow.tables_referenced:
                lines.append(
                    "**Tables Referenced:** "
                    + ", ".join(self._get_table_name(t) or t for t in workflow.tables_referenced)
                )
            if workflow.tables_modified:
                lines.append(
                    "**Tables Modified:** "
                    + ", ".join(self._get_table_name(t) or t for t in workflow.tables_modified)
                )
            lines.append("")

            if workflow.actions:
                lines.append("#### Actions")
                for action in workflow.actions:
                    lines.append(f"##### {action.name}")
                    lines.append(f"- **Order:** {action.order}")

                    if action.triggers:
                        lines.append("- **Triggers:**")
                        for trigger in action.triggers:
                            lines.append(f"  - {trigger.type.value}")
                            if trigger.cron_expression:
                                lines.append(f"    - Cron: `{trigger.cron_expression}`")

                    if action.steps:
                        lines.append("- **Steps:**")
                        for step in action.steps:
                            lines.append(f"  - {step.name} ({step.type.value})")
                            if step.table_id:
                                lines.append(
                                    f"    - Table: {self._get_table_name(step.table_id) or step.table_id}"
                                )
                            if step.step_references:
                                lines.append(
                                    f"    - References: {', '.join(step.step_references)}"
                                )

                    if action.validation_messages:
                        lines.append("- **Validation Messages:**")
                        for msg in action.validation_messages:
                            lines.append(f"  - ⚠️ {msg}")

                    lines.append("")

            lines.append("---\n")

        if extraction.errors:
            lines.append("## Errors")
            for error in extraction.errors:
                lines.append(f"- ❌ {error}")
            lines.append("")

        if extraction.warnings:
            lines.append("## Warnings")
            for warning in extraction.warnings:
                lines.append(f"- ⚠️ {warning}")
            lines.append("")

        with open(output_file, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))

        logger.info("Markdown report generated: %s", output_file)

    def generate_visualization_data(self, extraction: WorkflowExtraction, output_file: str) -> None:
        viz_data: Dict[str, Any] = {"nodes": [], "edges": []}

        for workflow in extraction.workflows:
            viz_data["nodes"].append(
                {
                    "id": workflow.id,
                    "label": workflow.name,
                    "type": "workflow",
                    "status": workflow.status.value,
                    "group": "workflows",
                }
            )

            for action in workflow.actions:
                viz_data["nodes"].append(
                    {
                        "id": action.id,
                        "label": action.name,
                        "type": "action",
                        "group": f"workflow_{workflow.id}",
                    }
                )
                viz_data["edges"].append(
                    {
                        "from": workflow.id,
                        "to": action.id,
                        "type": "contains",
                        "label": "contains",
                    }
                )

                for step in action.steps:
                    viz_data["nodes"].append(
                        {
                            "id": step.id,
                            "label": f"{step.name} ({step.type.value})",
                            "type": "step",
                            "stepType": step.type.value,
                            "group": f"action_{action.id}",
                        }
                    )
                    viz_data["edges"].append(
                        {
                            "from": action.id,
                            "to": step.id,
                            "type": "contains",
                            "label": f"step {step.order}",
                        }
                    )
                    for ref_step_id in step.step_references:
                        viz_data["edges"].append(
                            {
                                "from": step.id,
                                "to": ref_step_id,
                                "type": "references",
                                "label": "uses output",
                            }
                        )

        if self.data_model:
            for table_id, table_info in self.data_model.items():
                viz_data["nodes"].append(
                    {
                        "id": f"table_{table_id}",
                        "label": table_info["name"],
                        "type": "table",
                        "group": "tables",
                    }
                )
            for workflow in extraction.workflows:
                for action in workflow.actions:
                    for step in action.steps:
                        if step.table_id:
                            viz_data["edges"].append(
                                {
                                    "from": step.id,
                                    "to": f"table_{step.table_id}",
                                    "type": "uses",
                                    "label": "modifies"
                                    if any(keyword in step.type.value for keyword in ("CREATE", "UPDATE"))
                                    else "reads",
                                }
                            )

        with open(output_file, "w", encoding="utf-8") as handle:
            json.dump(viz_data, handle, indent=2)

        logger.info("Visualization data generated: %s", output_file)

    def _generate_summary(self, extraction: WorkflowExtraction, output_file: str) -> None:
        lines = [
            "Workflow Extraction Summary",
            "=" * 50,
            f"Organization: {extraction.organization_name}",
            f"Organization ID: {extraction.organization_id}",
            f"Extraction Date: {extraction.extraction_timestamp.strftime('%Y-%m-%d %H:%M:%S')}",
            "",
        ]

        if extraction.statistics:
            lines.extend(
                [
                    "Statistics:",
                    f"  Total Workflows: {extraction.statistics.get('total_workflows', 0)}",
                    f"  Total Actions: {extraction.statistics.get('total_actions', 0)}",
                    f"  Total Steps: {extraction.statistics.get('total_steps', 0)}",
                    f"  Total Triggers: {extraction.statistics.get('total_triggers', 0)}",
                    "",
                ]
            )

        lines.append("Workflows:")
        for workflow in extraction.workflows:
            lines.append(f"  - {workflow.name} ({workflow.status.value})")
            for action in workflow.actions:
                lines.append(
                    f"    - Action: {action.name} ({len(action.steps)} steps)"
                )

        if extraction.errors:
            lines.extend(["", f"Errors: {len(extraction.errors)}"])
        if extraction.warnings:
            lines.append(f"Warnings: {len(extraction.warnings)}")

        with open(output_file, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))

    def _serialize_step(self, step: WorkflowStep) -> Dict[str, Any]:
        step_data: Dict[str, Any] = {
            "id": step.id,
            "name": step.name,
            "type": step.type.value,
            "order": step.order,
            "table_id": step.table_id,
            "table_name": self._get_table_name(step.table_id) if step.table_id else None,
            "fields_referenced": step.fields_referenced,
            "fields_modified": step.fields_modified,
            "step_references": step.step_references,
        }

        try:
            serialized_config = json.dumps(step.configuration)
        except TypeError:
            serialized_config = None

        if step.configuration and serialized_config and len(serialized_config) < 5000:
            step_data["configuration"] = step.configuration

        return step_data

    def _get_table_name(self, table_id: Optional[str]) -> Optional[str]:
        if not table_id:
            return None
        if table_id in self.data_model:
            return self.data_model[table_id]["name"]
        return None

__all__ = ['WorkflowOutputGenerator']
