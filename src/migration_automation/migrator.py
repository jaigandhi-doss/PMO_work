from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

from migration_automation.core import ensure_automation_paths
from migration_automation.prompts import load_prompt
from migration_automation.sdk_runner import write_manifest
from migration_automation.subprojects import load_state


DEFAULT_AGENT_MODEL = os.getenv("CLAUDE_AGENT_MODEL", "claude-sonnet-4-5-20250929")
REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass(slots=True)
class MigratorConfig:
    extracted_dir: Path
    subproject_id: str
    agent_cli: Optional[str] = None
    model: Optional[str] = None
    max_steps: Optional[int] = None
    launch: bool = False


def prepare_migrator_manifest(config: MigratorConfig) -> Dict[str, object]:
    extracted_dir = config.extracted_dir.resolve()
    automation_paths = ensure_automation_paths(extracted_dir)
    subproject_dir = automation_paths.subprojects_root / config.subproject_id
    if not subproject_dir.exists():
        raise FileNotFoundError(
            f"Subproject '{config.subproject_id}' not found under {automation_paths.subprojects_root}"
        )

    state_path = subproject_dir / "state.json"
    if not state_path.exists():
        raise FileNotFoundError(f"state.json missing for subproject {config.subproject_id}")

    state = load_state(state_path)

    prompt = load_prompt("migrator_system")
    agent_model = config.model or DEFAULT_AGENT_MODEL
    manifest = {
        "session_type": "migration_migrator",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "paths": {
            "subproject": str(subproject_dir),
            "source": str(subproject_dir / "source"),
            "templates": str(subproject_dir / "templates"),
            "state": str(state_path),
            "reference_csv": str(subproject_dir / "tables_and_fields_reference.csv"),
        },
        "agent": {
            "model": agent_model,
            "max_steps": config.max_steps,
        },
        "prompt": {
            "system": prompt,
            "context": {
                "id": state.identifier,
                "title": state.title,
                "tables": state.tables,
                "source_files": state.source_files,
                "template_files": state.template_files,
            },
        },
    }

    run_dir = subproject_dir / "migrator_runs"
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    run_dir = run_dir / f"run_{timestamp}"
    manifest.setdefault("paths", {})
    manifest["paths"]["repo_root"] = str(REPO_ROOT)
    manifest["paths"]["session_dir"] = str(run_dir)
    manifest_path = write_manifest(manifest, run_dir)
    return {
        "manifest": manifest,
        "manifest_path": manifest_path,
        "run_dir": run_dir,
    }
