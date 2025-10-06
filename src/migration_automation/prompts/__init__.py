"""Houses static prompt templates consumed by migration automation sessions."""

from importlib import resources
from pathlib import Path
from typing import Optional


def load_prompt(name: str) -> str:
    """Load a prompt template bundled alongside this module."""

    package = __name__
    filename = f"{name}.txt"
    try:
        with resources.files(package).joinpath(filename).open("r", encoding="utf-8") as handle:
            return handle.read()
    except (FileNotFoundError, IsADirectoryError):
        raise ValueError(f"Prompt template not found: {filename}") from None


def prompt_path(name: str) -> Optional[Path]:
    """Return the filesystem path to a prompt, if available."""

    try:
        resource = resources.files(__name__).joinpath(f"{name}.txt")
    except FileNotFoundError:
        return None
    return Path(resource)
