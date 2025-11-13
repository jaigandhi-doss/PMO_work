from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from migration_automation.core import AutomationPaths, ensure_automation_paths
from migration_automation.prompts import load_prompt
from migration_automation.sdk_runner import (
    describe_command,
    launch_session,
    resolve_agent_cli,
    write_manifest,
)
from migration_automation.subprojects import append_note, load_state, save_state
from migration_automation.validation import parse_validation_report


REPO_ROOT = Path(__file__).resolve().parents[2]
VALIDATION_SCRIPT = REPO_ROOT / "scripts" / "validate_migration.py"
DEFAULT_AGENT_MODEL = os.getenv("CLAUDE_AGENT_MODEL", "claude-sonnet-4-5-20250929")


@dataclass(slots=True)
class OrchestratorConfig:
    extracted_dir: Path
    resume: bool = False
    max_parallel: int = 1
    model: Optional[str] = None
    max_steps: Optional[int] = None
    metadata: Dict[str, str] = field(default_factory=dict)
    agent_cli: Optional[str] = None
    launch: bool = False


def run_orchestrator(config: OrchestratorConfig) -> Path:
    extracted_dir = config.extracted_dir.resolve()
    if not extracted_dir.exists():
        raise FileNotFoundError(f"Extracted directory not found: {extracted_dir}")

    automation_paths = ensure_automation_paths(extracted_dir)
    subprojects = _discover_subprojects(automation_paths.subprojects_root)
    if not subprojects:
        raise FileNotFoundError(
            "No subprojects found. Run the migration organizer before launching the orchestrator."
        )

    run_dir = automation_paths.new_run_dir("orchestrator")

    todo_state = _load_or_initialize_todo(
        automation_paths=automation_paths,
        subprojects=subprojects,
        resume=config.resume,
    )

    agent_model = config.model or DEFAULT_AGENT_MODEL

    manifest = _build_manifest(
        automation_paths=automation_paths,
        subprojects=subprojects,
        todo_state=todo_state,
        config=config,
        model=agent_model,
    )
    manifest.setdefault("paths", {})
    manifest["paths"]["repo_root"] = str(REPO_ROOT)
    manifest["paths"]["session_dir"] = str(run_dir)
    manifest_path = write_manifest(manifest, run_dir, filename="master_manifest.json")

    transcript_path = run_dir / "orchestrator_transcript.json"
    if not transcript_path.exists():
        transcript_path.write_text("[]\n", encoding="utf-8")

    runner_command = resolve_agent_cli(config.agent_cli)
    (run_dir / "runner_command.txt").write_text(
        describe_command(runner_command),
        encoding="utf-8",
    )

    if config.launch:
        launch_session(manifest_path, config.agent_cli)

    return run_dir


def record_validation_result(
    automation_paths: AutomationPaths,
    *,
    status: str,
    log_path: Optional[Path] = None,
) -> None:
    """Persist the latest validation run metadata into todo_state.json."""

    todo_path = automation_paths.automation_root / "todo_state.json"
    if not todo_path.exists():
        return

    with todo_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)

    payload.setdefault("validation", {})
    payload["validation"].update(
        {
            "last_run": datetime.utcnow().isoformat() + "Z",
            "status": status,
            "log_path": str(log_path) if log_path else None,
        }
    )
    payload["updated_at"] = datetime.utcnow().isoformat() + "Z"

    todo_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def apply_validation_feedback(
    automation_paths: AutomationPaths,
    *,
    extracted_dir: Path,
) -> Dict[str, int]:
    """Attach validation issues to subproject notes and return aggregated counts."""

    issues = parse_validation_report(extracted_dir)
    totals: Dict[str, int] = {"total": 0}

    for identifier_dir in automation_paths.subprojects_root.iterdir():
        if not identifier_dir.is_dir():
            continue
        state_path = identifier_dir / "state.json"
        if not state_path.exists():
            continue
        state = load_state(state_path)
        matched_tables = [tbl for tbl in state.tables if tbl in issues]
        count = sum(len(issues[tbl]) for tbl in matched_tables)
        if not count:
            continue
        totals[state.identifier] = count
        totals["total"] += count
        note_lines = [
            f"Validation reported {count} issue(s) across tables: {', '.join(matched_tables)}",
        ]
        for tbl in matched_tables:
            for issue in issues[tbl][:5]:  # limit detail
                detail = f"[{issue.code}] {tbl}.{issue.column} row {issue.row_number}: {issue.message}".strip()
                note_lines.append(detail)
        append_note(state, "\n".join(note_lines))
        if state.status == "complete":
            state.status = "needs_review"
            save_state(state)

    return totals


def _discover_subprojects(subprojects_root: Path) -> Dict[str, Path]:
    subprojects: Dict[str, Path] = {}
    if not subprojects_root.exists():
        return subprojects

    for child in sorted(subprojects_root.iterdir()):
        if child.is_dir():
            subprojects[child.name] = child
    return subprojects


def _load_or_initialize_todo(
    *,
    automation_paths: AutomationPaths,
    subprojects: Dict[str, Path],
    resume: bool,
) -> Dict[str, object]:
    todo_path = automation_paths.automation_root / "todo_state.json"
    if resume and todo_path.exists():
        with todo_path.open("r", encoding="utf-8") as handle:
            existing = json.load(handle)
        # Ensure new subprojects are represented
        known_ids = {task["id"] for task in existing.get("tasks", [])}
        additions = []
        for identifier, path in subprojects.items():
            if identifier not in known_ids:
                additions.append(
                    {
                        "id": identifier,
                        "title": identifier.replace("-", " ").title(),
                        "status": "pending",
                        "path": str(path),
                        "history": [],
                    }
                )
        if additions:
            existing.setdefault("tasks", []).extend(additions)
            existing["updated_at"] = datetime.utcnow().isoformat() + "Z"
            existing.setdefault(
                "validation",
                {
                    "last_run": None,
                    "status": "unknown",
                    "log_path": None,
                },
            )
            todo_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
        return existing

    tasks = []
    for identifier, path in subprojects.items():
        state_path = path / "state.json"
        title = identifier
        status = "pending"
        history: List[str] = []
        if state_path.exists():
            with state_path.open("r", encoding="utf-8") as handle:
                state_data = json.load(handle)
            title = state_data.get("title", identifier)
            status = state_data.get("status", "pending")
            history = state_data.get("notes", [])
        tasks.append(
            {
                "id": identifier,
                "title": title,
                "status": status,
                "path": str(path),
                "history": history,
            }
        )

    payload = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "updated_at": datetime.utcnow().isoformat() + "Z",
        "tasks": tasks,
        "active_sessions": [],
        "validation": {
            "last_run": None,
            "status": "unknown",
            "log_path": None,
        },
    }
    todo_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def _build_manifest(
    *,
    automation_paths: AutomationPaths,
    subprojects: Dict[str, Path],
    todo_state: Dict[str, object],
    config: OrchestratorConfig,
    model: str,
) -> Dict[str, object]:
    subproject_entries = []
    for identifier, path in subprojects.items():
        state_path = path / "state.json"
        state_data: Dict[str, object] = {}
        if state_path.exists():
            with state_path.open("r", encoding="utf-8") as handle:
                state_data = json.load(handle)
        subproject_entries.append(
            {
                "id": identifier,
                "path": str(path),
                "state": state_data,
                "paths": {
                    "source": str(path / "source"),
                    "templates": str(path / "templates"),
                    "state": str(state_path),
                    "reference_csv": str(path / "tables_and_fields_reference.csv"),
                },
            }
        )

    organizer_prompt = load_prompt("organizer_system")
    orchestrator_prompt = load_prompt("orchestrator_system")
    migrator_prompt = load_prompt("migrator_system")

    return {
        "session_type": "migration_orchestrator",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "paths": {
            "automation_root": str(automation_paths.automation_root),
            "subprojects_root": str(automation_paths.subprojects_root),
            "todo_state": str(automation_paths.automation_root / "todo_state.json"),
            "extracted_dir": str(config.extracted_dir.resolve()),
        },
        "agent": {
            "model": model,
            "max_steps": config.max_steps,
            "max_parallel": config.max_parallel,
        },
        "metadata": {
            **config.metadata,
            "subproject_count": len(subproject_entries),
        },
        "subprojects": subproject_entries,
        "todo_state": todo_state,
        "commands": {
            "validate_migration": [
                "python3",
                str(VALIDATION_SCRIPT),
                str(config.extracted_dir.resolve()),
            ],
        },
        "artifacts": {
            "validation_warnings": str(config.extracted_dir.resolve() / "validation_warnings.csv"),
            "upload_order": str(config.extracted_dir.resolve() / "upload_order_with_instructions.txt"),
        },
        "prompt": {
            "system": orchestrator_prompt,
            "context": {
                "subproject_count": len(subproject_entries),
                "resume": config.resume,
            },
        },
        "prompts": {
            "orchestrator_system": orchestrator_prompt,
            "migrator_system": migrator_prompt,
            "organizer_system": organizer_prompt,
        },
    }
