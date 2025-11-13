from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from migration_automation.core import AutomationPaths, ensure_automation_paths
from migration_automation.migrator import MigratorConfig, prepare_migrator_manifest
from migration_automation.organizer import OrganizerConfig, run_organizer
from migration_automation.orchestrator import (
    OrchestratorConfig,
    apply_validation_feedback,
    record_validation_result,
    run_orchestrator,
)
from migration_automation.sdk_runner import launch_session, resolve_agent_cli
from migration_automation.subprojects import load_state, save_state
from migration_automation.validation import parse_validation_report

REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass(slots=True)
class AutomationSettings:
    extracted_dir: Path
    theme: Optional[str] = None
    agent_cli: Optional[str] = None
    model: Optional[str] = None
    max_steps: Optional[int] = None
    auto_launch: bool = False
    max_attempts: int = 3
    organizer_resume: bool = False
    orchestrator_resume: bool = False


class MigrationAutomationRunner:
    def __init__(self, settings: AutomationSettings) -> None:
        self.settings = settings
        self.extracted_dir = settings.extracted_dir.resolve()
        self.automation_paths: AutomationPaths = ensure_automation_paths(self.extracted_dir)

    # Organizer
    def prepare_subprojects(self) -> Path:
        config = OrganizerConfig(
            extracted_dir=self.extracted_dir,
            theme=self.settings.theme,
            resume=self.settings.organizer_resume,
            model=self.settings.model,
            max_steps=self.settings.max_steps,
            agent_cli=self.settings.agent_cli,
            launch=False,
        )
        run_dir = run_organizer(config)
        if self.settings.auto_launch:
            manifest = run_dir / "session_manifest.json"
            self._try_launch(manifest)
        return run_dir

    # Orchestrator
    def run_orchestrator(self) -> Path:
        config = OrchestratorConfig(
            extracted_dir=self.extracted_dir,
            resume=self.settings.orchestrator_resume,
            max_parallel=1,
            model=self.settings.model,
            max_steps=self.settings.max_steps,
            agent_cli=self.settings.agent_cli,
            launch=False,
        )
        run_dir = run_orchestrator(config)
        if self.settings.auto_launch:
            manifest = run_dir / "master_manifest.json"
            self._try_launch(manifest)
        return run_dir

    # Migrators
    def run_migrators(self) -> Dict[str, str]:
        outcomes: Dict[str, str] = {}
        subprojects = sorted(self.automation_paths.subprojects_root.iterdir())
        for subproject_dir in subprojects:
            if not subproject_dir.is_dir():
                continue

            state_path = subproject_dir / "state.json"
            if not state_path.exists():
                continue

            state = load_state(state_path)
            attempts = 0
            status = "pending"
            while attempts < self.settings.max_attempts:
                attempts += 1
                manifest_data = prepare_migrator_manifest(
                    MigratorConfig(
                        extracted_dir=self.extracted_dir,
                        subproject_id=subproject_dir.name,
                        agent_cli=self.settings.agent_cli,
                        model=self.settings.model,
                        max_steps=self.settings.max_steps,
                        launch=False,
                    )
                )
                manifest_path: Path = manifest_data["manifest_path"]
                if self.settings.auto_launch:
                    self._try_launch(manifest_path)

                validation_status = self._run_validation()
                if validation_status == "success":
                    state.status = "complete"
                    state.notes.append(
                        f"Validation succeeded after {attempts} attempt(s)."
                    )
                    save_state(state)
                    status = "complete"
                    break

                # Attach feedback and continue
                apply_validation_feedback(
                    self.automation_paths,
                    extracted_dir=self.extracted_dir,
                )
                state.status = "blocked"
                state.notes.append(
                    f"Validation failed on attempt {attempts}; see validation_warnings.csv."
                )
                save_state(state)
            else:
                status = "failed"
            outcomes[subproject_dir.name] = status
        return outcomes

    def _run_validation(self) -> str:
        command = [
            "python3",
            str(REPO_ROOT / "scripts" / "validate_migration.py"),
            str(self.extracted_dir),
        ]
        try:
            subprocess.run(command, check=True, cwd=REPO_ROOT)
            record_validation_result(
                self.automation_paths,
                status="success",
                log_path=self.extracted_dir / "validation_warnings.csv",
            )
        except subprocess.CalledProcessError:
            record_validation_result(
                self.automation_paths,
                status="failed",
                log_path=self.extracted_dir / "validation_warnings.csv",
            )
            return "failed"

        issues = parse_validation_report(self.extracted_dir)
        if any(issues.values()):
            return "warnings"
        return "success"

    def _try_launch(self, manifest_path: Path) -> None:
        runner = resolve_agent_cli(self.settings.agent_cli)
        if not runner:
            raise RuntimeError(
                "Claude Agent SDK runner not found. Install the SDK or supply agent_cli."
            )
        launch_session(manifest_path, self.settings.agent_cli)
