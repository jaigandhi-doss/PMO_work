"""Git repository operations for org tracking."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import NamedTuple


class GitStatus(NamedTuple):
    """Result of git status check."""

    has_changes: bool
    staged: list[str]
    unstaged: list[str]
    untracked: list[str]


class GitRepo:
    """Git repository operations."""

    def __init__(self, repo_root: Path):
        self.root = repo_root

    def _run_git(self, *args: str, check: bool = True) -> subprocess.CompletedProcess:
        """Run a git command in the repository."""
        return subprocess.run(
            ["git", *args],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=check,
        )

    def is_git_repo(self) -> bool:
        """Check if the directory is a git repository."""
        result = self._run_git("rev-parse", "--git-dir", check=False)
        return result.returncode == 0

    def init(self) -> None:
        """Initialize a new git repository."""
        self._run_git("init")

    def status(self, path: str | None = None) -> GitStatus:
        """Get status of the repository or a specific path."""
        args = ["status", "--porcelain"]
        if path:
            args.append(path)

        result = self._run_git(*args)

        staged = []
        unstaged = []
        untracked = []

        for line in result.stdout.strip().split("\n"):
            if not line:
                continue

            index_status = line[0]
            worktree_status = line[1]
            filepath = line[3:]

            if index_status == "?":
                untracked.append(filepath)
            elif index_status != " ":
                staged.append(filepath)

            if worktree_status != " " and worktree_status != "?":
                unstaged.append(filepath)

        has_changes = bool(staged or unstaged or untracked)
        return GitStatus(has_changes, staged, unstaged, untracked)

    def has_uncommitted_changes(self, path: str | None = None) -> bool:
        """Check if there are uncommitted changes."""
        return self.status(path).has_changes

    def add(self, *paths: str) -> None:
        """Stage files for commit."""
        if paths:
            self._run_git("add", *paths)
        else:
            self._run_git("add", "-A")

    def commit(self, message: str) -> bool:
        """Create a commit. Returns True if commit was created."""
        # Check if there's anything to commit
        result = self._run_git("diff", "--cached", "--quiet", check=False)
        if result.returncode == 0:
            # Nothing staged
            return False

        self._run_git("commit", "-m", message)
        return True

    def add_and_commit(self, message: str, paths: list[str] | None = None) -> bool:
        """Add files and commit. Returns True if commit was created."""
        if paths:
            self.add(*paths)
        else:
            self.add()

        return self.commit(message)

    def get_changed_files(self, since_commit: str = "HEAD~1") -> list[str]:
        """Get list of files changed since a commit."""
        result = self._run_git(
            "diff", "--name-only", since_commit, "HEAD",
            check=False,
        )
        if result.returncode != 0:
            return []
        return [f for f in result.stdout.strip().split("\n") if f]

    def get_last_commit_message(self) -> str | None:
        """Get the last commit message."""
        result = self._run_git("log", "-1", "--format=%s", check=False)
        if result.returncode != 0:
            return None
        return result.stdout.strip()


GITIGNORE_CONTENT = """\
# Local work directory (your scripts, notes, scratch work)
local/

# Browse directories (symlinks, regenerated on each sync)
**/doss-admin/**/_browse/

# OS files
.DS_Store
Thumbs.db

# Python
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/

# IDE
.idea/
.vscode/
*.swp
*.swo

# Logs
*.log

# Temporary files
*.tmp
*~
"""


def create_gitignore(repo_root: Path) -> None:
    """Create .gitignore file if it doesn't exist."""
    gitignore_path = repo_root / ".gitignore"
    if not gitignore_path.exists():
        gitignore_path.write_text(GITIGNORE_CONTENT, encoding="utf-8")
