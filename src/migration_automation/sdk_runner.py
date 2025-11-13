from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional


REPO_ROOT = Path(__file__).resolve().parents[2]
RUNNER_SCRIPT = REPO_ROOT / "src" / "migration_automation" / "runner.mjs"


@dataclass(slots=True)
class SessionLaunchResult:
    manifest_path: Path
    runner_command: Optional[List[str]]


def write_manifest(manifest: dict, target_dir: Path, filename: str = "session_manifest.json") -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = target_dir / filename
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest_path


def launch_session(manifest_path: Path, agent_cli: Optional[str]) -> None:
    resolved = resolve_agent_cli(agent_cli)
    if not resolved:
        raise RuntimeError(
            "Claude Agent SDK runner not found. Install @anthropic-ai/claude-agent-sdk or supply --agent-cli."
        )

    command = [*resolved, str(manifest_path)]
    subprocess.run(command, check=True)


def resolve_agent_cli(explicit: Optional[str]) -> Optional[List[str]]:
    if explicit:
        tokens = shlex.split(explicit)
        if tokens:
            candidate = Path(tokens[0]).expanduser()
            if candidate.exists():
                tokens[0] = str(candidate.resolve())
        return tokens

    env_path = os.getenv("CLAUDE_AGENT_SDK_BIN")
    if env_path:
        tokens = shlex.split(env_path)
        if len(tokens) == 1:
            candidate = Path(tokens[0]).expanduser().resolve()
            if candidate.exists():
                return [str(candidate)]
        return tokens

    node_bin = shutil.which("node")
    if node_bin and RUNNER_SCRIPT.exists():
        return [node_bin, str(RUNNER_SCRIPT)]

    cli_bin = shutil.which("claude-agent")
    if cli_bin:
        return [cli_bin]

    return None


def describe_command(tokens: Optional[Iterable[str]]) -> str:
    if not tokens:
        return "not found"
    return " ".join(tokens)
