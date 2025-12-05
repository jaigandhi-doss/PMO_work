"""Organization configuration management."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class OrgConfig:
    """Configuration for a git-tracked organization."""

    org_id: str
    org_name: str
    created: str = field(default_factory=lambda: datetime.now().isoformat())
    last_sync: str | None = None

    # Sync statistics from last run
    last_sync_stats: dict[str, Any] = field(default_factory=dict)

    CONFIG_DIR = ".robopmo"
    CONFIG_FILE = "config.json"

    @classmethod
    def load(cls, repo_root: Path) -> OrgConfig:
        """Load config from a repository root directory."""
        config_path = repo_root / cls.CONFIG_DIR / cls.CONFIG_FILE
        if not config_path.exists():
            raise FileNotFoundError(f"No config found at {config_path}")

        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return cls(
            org_id=data["org_id"],
            org_name=data["org_name"],
            created=data.get("created", ""),
            last_sync=data.get("last_sync"),
            last_sync_stats=data.get("last_sync_stats", {}),
        )

    def save(self, repo_root: Path) -> None:
        """Save config to the repository."""
        config_dir = repo_root / self.CONFIG_DIR
        config_dir.mkdir(parents=True, exist_ok=True)

        config_path = config_dir / self.CONFIG_FILE
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, sort_keys=True)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "org_id": self.org_id,
            "org_name": self.org_name,
            "created": self.created,
            "last_sync": self.last_sync,
            "last_sync_stats": self.last_sync_stats,
        }

    def update_sync_time(self) -> None:
        """Update last_sync to current time."""
        self.last_sync = datetime.now().isoformat()


def find_repo_root(start_path: Path | None = None) -> Path | None:
    """Find the repository root by looking for .robopmo/config.json."""
    path = start_path or Path.cwd()

    # Walk up the directory tree
    for parent in [path] + list(path.parents):
        config_path = parent / OrgConfig.CONFIG_DIR / OrgConfig.CONFIG_FILE
        if config_path.exists():
            return parent

    return None
