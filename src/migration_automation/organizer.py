from __future__ import annotations

import json
import os
import re
import shutil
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


DEFAULT_REFERENCE_FILENAMES = (
    "tables_and_fields_reference.csv",
    "tables_and_fields.csv",
)

DEFAULT_AGENT_MODEL = os.getenv("CLAUDE_AGENT_MODEL", "claude-sonnet-4-5-20250929")
REPO_ROOT = Path(__file__).resolve().parents[2]


@dataclass(slots=True)
class OrganizerConfig:
    extracted_dir: Path
    theme: Optional[str] = None
    reference_csv: Optional[Path] = None
    source_dir: Optional[Path] = None
    templates_dir: Optional[Path] = None
    resume: bool = False
    force_overwrite: bool = False
    model: Optional[str] = None
    max_steps: Optional[int] = None
    metadata: Dict[str, str] = field(default_factory=dict)
    agent_cli: Optional[str] = None
    launch: bool = False


@dataclass(slots=True)
class SubprojectRecord:
    identifier: str
    title: str
    source_files: List[str]
    template_files: List[str]
    path: Path

    def to_dict(self) -> Dict[str, object]:  # pragma: no cover - trivial serialization
        return {
            "id": self.identifier,
            "title": self.title,
            "source_files": self.source_files,
            "template_files": self.template_files,
            "path": str(self.path),
        }


def run_organizer(config: OrganizerConfig) -> Path:
    extracted_dir = config.extracted_dir.resolve()
    if not extracted_dir.exists():
        raise FileNotFoundError(f"Extracted directory not found: {extracted_dir}")

    source_dir = _resolve_source_dir(extracted_dir, config.source_dir)
    templates_dir = _resolve_templates_dir(extracted_dir, config.templates_dir)
    reference_csv = _resolve_reference_csv(extracted_dir, config.reference_csv)

    automation_paths = ensure_automation_paths(extracted_dir)
    run_dir = automation_paths.new_run_dir("organizer")

    subprojects = _prepare_subprojects(
        automation_paths=automation_paths,
        source_dir=source_dir,
        templates_dir=templates_dir,
        reference_csv=reference_csv,
        resume=config.resume,
        force=config.force_overwrite,
    )

    agent_model = config.model or DEFAULT_AGENT_MODEL

    manifest = _build_manifest(
        extracted_dir=extracted_dir,
        source_dir=source_dir,
        templates_dir=templates_dir,
        reference_csv=reference_csv,
        automation_paths=automation_paths,
        config=config,
        subprojects=subprojects,
        model=agent_model,
    )
    manifest.setdefault("paths", {})
    manifest["paths"]["repo_root"] = str(REPO_ROOT)
    manifest["paths"]["session_dir"] = str(run_dir)
    manifest_path = write_manifest(manifest, run_dir)

    summary_path = run_dir / "summary.json"
    summary_path.write_text(
        json.dumps([record.to_dict() for record in subprojects], indent=2),
        encoding="utf-8",
    )

    master_summary = automation_paths.automation_root / "organizer_summary.json"
    master_summary.write_text(
        json.dumps(
            {
                "generated_at": datetime.utcnow().isoformat() + "Z",
                "subprojects": [record.to_dict() for record in subprojects],
                "manifest_path": str(manifest_path),
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    runner_command = resolve_agent_cli(config.agent_cli)
    (run_dir / "runner_command.txt").write_text(
        describe_command(runner_command),
        encoding="utf-8",
    )

    if config.launch:
        launch_session(manifest_path, config.agent_cli)

    return run_dir


def _resolve_source_dir(extracted_dir: Path, explicit: Optional[Path]) -> Path:
    candidate = (explicit or (extracted_dir / "Source_Data")).resolve()
    if not candidate.exists() or not candidate.is_dir():
        raise FileNotFoundError(
            "Source data directory not found. Provide --source-dir or create 'Source_Data/'."
        )
    return candidate


def _resolve_templates_dir(extracted_dir: Path, explicit: Optional[Path]) -> Path:
    if explicit is not None:
        candidate = explicit.resolve()
        if not candidate.exists() or not candidate.is_dir():
            raise FileNotFoundError(f"Templates directory not found: {candidate}")
        return candidate

    default = extracted_dir / "migration" / "templates"
    if default.exists() and default.is_dir():
        return default

    fallback = extracted_dir / "migration"
    if fallback.exists() and fallback.is_dir():
        return fallback

    raise FileNotFoundError(
        "Migration templates directory not found. Create 'migration/templates/' or pass --templates-dir."
    )


def _resolve_reference_csv(extracted_dir: Path, explicit: Optional[Path]) -> Path:
    if explicit is not None:
        candidate = explicit.resolve()
        if not candidate.exists() or not candidate.is_file():
            raise FileNotFoundError(f"Reference CSV not found: {candidate}")
        return candidate

    for name in DEFAULT_REFERENCE_FILENAMES:
        candidate = extracted_dir / name
        if candidate.exists() and candidate.is_file():
            return candidate

    raise FileNotFoundError(
        "tables_and_fields reference CSV not found. Supply --reference-csv explicitly."
    )


def _prepare_subprojects(
    *,
    automation_paths: AutomationPaths,
    source_dir: Path,
    templates_dir: Path,
    reference_csv: Path,
    resume: bool,
    force: bool,
) -> List[SubprojectRecord]:
    subprojects: List[SubprojectRecord] = []
    used_identifiers: Dict[str, int] = {}

    for csv_path in sorted(source_dir.glob("*.csv")):
        table_name = csv_path.stem
        identifier = _slugify(table_name)
        if identifier in used_identifiers:
            used_identifiers[identifier] += 1
            identifier = f"{identifier}-{used_identifiers[identifier]}"
        else:
            used_identifiers[identifier] = 0

        subproject_dir = automation_paths.subprojects_root / identifier
        exists = subproject_dir.exists()

        if exists and not (resume or force):
            raise FileExistsError(
                f"Subproject directory already exists: {subproject_dir}. Use --resume or --force-overwrite."
            )

        if exists and force:
            shutil.rmtree(subproject_dir)

        subproject_dir.mkdir(parents=True, exist_ok=True)

        source_target_dir = subproject_dir / "source"
        source_target_dir.mkdir(exist_ok=True)
        shutil.copy2(csv_path, source_target_dir / csv_path.name)

        template_target_dir = subproject_dir / "templates"
        template_target_dir.mkdir(exist_ok=True)
        template_path = _find_template(templates_dir, csv_path.name)
        template_files: List[str] = []
        if template_path:
            shutil.copy2(template_path, template_target_dir / template_path.name)
            template_files.append(template_path.name)

        reference_target = subproject_dir / "tables_and_fields_reference.csv"
        shutil.copy2(reference_csv, reference_target)

        state_path = subproject_dir / "state.json"
        if not (resume and state_path.exists()):
            _initialize_state_file(
                state_path=state_path,
                identifier=identifier,
                table_name=table_name,
                source_files=[csv_path.name],
                template_files=template_files,
            )

        subprojects.append(
            SubprojectRecord(
                identifier=identifier,
                title=table_name,
                source_files=[csv_path.name],
                template_files=template_files,
                path=subproject_dir,
            )
        )

    return subprojects


def _find_template(templates_dir: Path, filename: str) -> Optional[Path]:
    direct = templates_dir / filename
    if direct.exists() and direct.is_file():
        return direct

    matches = list(templates_dir.glob("*.csv"))
    for candidate in matches:
        if candidate.stem.lower() == Path(filename).stem.lower():
            return candidate
    return None


def _initialize_state_file(
    *,
    state_path: Path,
    identifier: str,
    table_name: str,
    source_files: List[str],
    template_files: List[str],
) -> None:
    payload = {
        "id": identifier,
        "title": table_name,
        "status": "pending",
        "notes": [],
        "tables": [table_name],
        "source_files": source_files,
        "template_files": template_files,
        "updated_at": datetime.utcnow().isoformat() + "Z",
        "validation": {},
    }
    state_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _build_manifest(
    *,
    extracted_dir: Path,
    source_dir: Path,
    templates_dir: Path,
    reference_csv: Path,
    automation_paths: AutomationPaths,
    config: OrganizerConfig,
    subprojects: List[SubprojectRecord],
    model: str,
) -> Dict[str, object]:
    organizer_prompt = load_prompt("organizer_system")

    return {
        "session_type": "migration_organizer",
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "paths": {
            "extracted_dir": str(extracted_dir),
            "source_dir": str(source_dir),
            "templates_dir": str(templates_dir),
            "reference_csv": str(reference_csv),
            "automation_root": str(automation_paths.automation_root),
            "subprojects_root": str(automation_paths.subprojects_root),
        },
        "agent": {
            "model": model,
            "max_steps": config.max_steps,
            "theme": config.theme,
        },
        "metadata": {
            **config.metadata,
            "subproject_count": len(subprojects),
        },
        "subprojects": [record.to_dict() for record in subprojects],
        "prompt": {
            "system": organizer_prompt,
            "context": {
                "theme": config.theme,
                "subproject_count": len(subprojects),
            },
        },
    }


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "subproject"
