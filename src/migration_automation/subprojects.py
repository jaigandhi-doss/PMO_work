from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


@dataclass(slots=True)
class SubprojectState:
    identifier: str
    title: str
    status: str
    tables: List[str]
    source_files: List[str]
    template_files: List[str]
    notes: List[str] = field(default_factory=list)
    validation: Dict[str, object] = field(default_factory=dict)
    path: Optional[Path] = None

    def to_payload(self) -> Dict[str, object]:
        return {
            "id": self.identifier,
            "title": self.title,
            "status": self.status,
            "tables": self.tables,
            "source_files": self.source_files,
            "template_files": self.template_files,
            "notes": self.notes,
            "validation": self.validation,
            "updated_at": datetime.utcnow().isoformat() + "Z",
        }


def load_state(path: Path) -> SubprojectState:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return SubprojectState(
        identifier=payload.get("id", path.parent.name),
        title=payload.get("title", payload.get("id", path.parent.name)),
        status=payload.get("status", "pending"),
        tables=list(payload.get("tables", [])),
        source_files=list(payload.get("source_files", [])),
        template_files=list(payload.get("template_files", [])),
        notes=list(payload.get("notes", [])),
        validation=dict(payload.get("validation", {})),
        path=path,
    )


def save_state(state: SubprojectState) -> None:
    if not state.path:
        raise ValueError("SubprojectState.path must be set before saving")
    state.path.write_text(json.dumps(state.to_payload(), indent=2), encoding="utf-8")


def append_note(state: SubprojectState, message: str) -> None:
    state.notes.append(message)
    save_state(state)
