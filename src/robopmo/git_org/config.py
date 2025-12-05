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


def find_existing_org_repo(
    org_id: str,
    search_paths: list[Path] | None = None,
    max_depth: int = 3,
) -> Path | None:
    """Search for an existing org repository by org_id.

    Args:
        org_id: The organization ID to search for
        search_paths: Directories to search in (default: cwd and parents)
        max_depth: Maximum directory depth to search (default: 3)

    Returns:
        Path to the repository root if found, None otherwise
    """
    if search_paths is None:
        cwd = Path.cwd()
        # Search current directory, parent, grandparent, and siblings
        search_paths = [cwd]
        # Add parent directories
        for parent in list(cwd.parents)[:2]:
            search_paths.append(parent)

    checked = set()

    for search_root in search_paths:
        if not search_root.exists():
            continue

        # Use iterative approach to respect max_depth
        found = _search_for_org_config(search_root, org_id, max_depth, checked)
        if found:
            return found

    return None


def _search_for_org_config(
    directory: Path,
    org_id: str,
    max_depth: int,
    checked: set,
    current_depth: int = 0,
) -> Path | None:
    """Recursively search for .robopmo/config.json with matching org_id."""
    if current_depth > max_depth:
        return None

    # Avoid re-checking directories
    try:
        resolved = directory.resolve()
    except (OSError, RuntimeError):
        return None

    if resolved in checked:
        return None
    checked.add(resolved)

    # Check if this directory has a .robopmo/config.json
    config_path = directory / OrgConfig.CONFIG_DIR / OrgConfig.CONFIG_FILE
    if config_path.exists():
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if data.get("org_id") == org_id:
                    return directory
        except (json.JSONDecodeError, OSError):
            pass

    # Search subdirectories
    if current_depth < max_depth:
        try:
            for child in directory.iterdir():
                if child.is_dir() and not child.name.startswith("."):
                    # Skip common non-project directories
                    if child.name in {"node_modules", "__pycache__", "venv", ".venv", ".git"}:
                        continue
                    found = _search_for_org_config(
                        child, org_id, max_depth, checked, current_depth + 1
                    )
                    if found:
                        return found
        except PermissionError:
            pass

    return None


def list_org_repos(search_path: Path | None = None, max_depth: int = 3) -> list[tuple[Path, OrgConfig]]:
    """Find all org repositories under a search path.

    Args:
        search_path: Directory to search in (default: cwd)
        max_depth: Maximum directory depth to search

    Returns:
        List of (repo_root, config) tuples
    """
    search_root = search_path or Path.cwd()
    results = []
    checked = set()

    def search(directory: Path, depth: int = 0):
        if depth > max_depth:
            return

        try:
            resolved = directory.resolve()
        except (OSError, RuntimeError):
            return

        if resolved in checked:
            return
        checked.add(resolved)

        # Check if this directory has a .robopmo/config.json
        config_path = directory / OrgConfig.CONFIG_DIR / OrgConfig.CONFIG_FILE
        if config_path.exists():
            try:
                config = OrgConfig.load(directory)
                results.append((directory, config))
                return  # Don't search inside org repos
            except (json.JSONDecodeError, OSError, KeyError):
                pass

        # Search subdirectories
        if depth < max_depth:
            try:
                for child in directory.iterdir():
                    if child.is_dir() and not child.name.startswith("."):
                        if child.name in {"node_modules", "__pycache__", "venv", ".venv"}:
                            continue
                        search(child, depth + 1)
            except PermissionError:
                pass

    search(search_root)
    return results
