"""Index file management and symlink creation."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import Any


class IndexManager:
    """Manages _index.json files and _browse/ symlink directories."""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.index_path = base_dir / "_index.json"
        self.browse_dir = base_dir / "_browse"

    def load_index(self) -> dict[str, Any]:
        """Load the current index, or empty dict if not exists."""
        if not self.index_path.exists():
            return {}

        with open(self.index_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_index(self, index: dict[str, Any]) -> None:
        """Save the index with sorted keys for stable git diffs."""
        self.base_dir.mkdir(parents=True, exist_ok=True)

        with open(self.index_path, "w", encoding="utf-8") as f:
            json.dump(index, f, indent=2, sort_keys=True)

    def get_existing_ids(self) -> set[str]:
        """Get set of IDs currently in the index."""
        return set(self.load_index().keys())

    def rebuild_browse_dir(
        self,
        index: dict[str, Any],
        name_key: str = "name",
        subdir_key: str | None = None,
    ) -> None:
        """Rebuild the _browse/ directory with symlinks.

        Args:
            index: The index dictionary mapping IDs to metadata
            name_key: Key in metadata to use for symlink name
            subdir_key: Optional key for subdirectory grouping (e.g., workflow name)
        """
        # Remove existing browse directory
        if self.browse_dir.exists():
            shutil.rmtree(self.browse_dir)

        self.browse_dir.mkdir(parents=True, exist_ok=True)

        # Track used slugs to handle duplicates
        used_slugs: dict[str, dict[str, int]] = {}  # subdir -> slug -> count

        for item_id, metadata in index.items():
            name = metadata.get(name_key, "unnamed")
            slug = slugify(name)

            # Determine subdirectory
            if subdir_key and subdir_key in metadata:
                subdir_name = slugify(metadata[subdir_key])
                target_dir = self.browse_dir / subdir_name
            else:
                subdir_name = ""
                target_dir = self.browse_dir

            target_dir.mkdir(parents=True, exist_ok=True)

            # Track slugs per subdirectory
            if subdir_name not in used_slugs:
                used_slugs[subdir_name] = {}

            # Handle duplicate slugs
            if slug in used_slugs[subdir_name]:
                used_slugs[subdir_name][slug] += 1
                slug = f"{slug}-{used_slugs[subdir_name][slug]}"
            else:
                used_slugs[subdir_name][slug] = 1

            # Create symlink
            symlink_path = target_dir / f"{slug}.json"

            # Calculate relative path to target file
            if subdir_name:
                target_path = os.path.join("..", "..", f"{item_id}.json")
            else:
                target_path = os.path.join("..", f"{item_id}.json")

            try:
                os.symlink(target_path, symlink_path)
            except OSError:
                # Symlinks may fail on some systems
                pass


def slugify(name: str, max_length: int = 50) -> str:
    """Convert a name to a filesystem-friendly slug."""
    if not name:
        return "unnamed"

    # Lowercase and replace spaces/underscores with hyphens
    slug = name.lower().strip()
    for char in " _":
        slug = slug.replace(char, "-")

    # Remove non-alphanumeric characters (except hyphens)
    slug = "".join(c for c in slug if c.isalnum() or c == "-")

    # Collapse multiple hyphens
    while "--" in slug:
        slug = slug.replace("--", "-")

    # Strip leading/trailing hyphens and truncate
    slug = slug.strip("-")[:max_length].rstrip("-")

    return slug or "unnamed"


def write_json_file(path: Path, data: Any) -> None:
    """Write JSON with sorted keys for stable git diffs."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, sort_keys=True)


def delete_removed_files(
    directory: Path,
    current_ids: set[str],
    extension: str = ".json",
) -> list[str]:
    """Delete files for IDs that no longer exist.

    Returns list of deleted file names.
    """
    deleted = []

    if not directory.exists():
        return deleted

    for file_path in directory.glob(f"*{extension}"):
        # Skip index and other special files
        if file_path.name.startswith("_"):
            continue

        # Extract ID from filename
        file_id = file_path.stem

        if file_id not in current_ids:
            file_path.unlink()
            deleted.append(file_path.name)

    return deleted
