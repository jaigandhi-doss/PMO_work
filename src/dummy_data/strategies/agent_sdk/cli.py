"""Command-line integration using the Claude Agent SDK runtime."""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from dummy_data.strategies.manual.cli import (
    ensure_output_dir,
    select_migration_dir,
    select_reference_csv,
)


REPO_ROOT = Path(__file__).resolve().parents[4]
RUNNER_SCRIPT = (
    REPO_ROOT
    / "src"
    / "dummy_data"
    / "strategies"
    / "agent_sdk"
    / "runner.mjs"
)


def configure_parser(parser) -> None:
    parser.description = "Generate dummy data by delegating to the Claude Agent SDK runtime"
    parser.add_argument("extracted_dir", type=Path, help="Path to extracted organization directory")
    parser.add_argument(
        "--theme",
        help="Optional short description of the data theme (defaults to prompt-derived summary)",
    )
    parser.add_argument("--rows", type=int, default=5, help="Number of rows per table to target")
    parser.add_argument(
        "--reference-csv",
        type=Path,
        help="Optional explicit path to the tables_and_fields reference CSV",
    )
    parser.add_argument(
        "--migration-dir",
        type=Path,
        help="Optional explicit migration templates directory",
    )
    parser.add_argument(
        "--creation-order",
        type=Path,
        help="Optional path to the creation order instructions file",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Directory to hold generated CSVs and agent run artifacts (default: <extracted_dir>/dummy_data)",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("CLAUDE_AGENT_MODEL", "claude-sonnet-4-5-20250929"),
        help="Claude model slug to request for the agent runtime",
    )
    parser.add_argument(
        "--initial-prompt-text",
        type=str,
        help="Additional instructions appended to the agent mission prompt",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=50,
        help="Maximum agent steps / tool calls before aborting",
    )
    parser.add_argument(
        "--agent-cli",
        type=str,
        help="Explicit path to the Claude Agent SDK executable (defaults to searching PATH)",
    )
    parser.add_argument(
        "--launch",
        action="store_true",
        help="Invoke the agent CLI immediately; otherwise just prepare the manifest",
    )


def _derive_theme(user_theme: Optional[str], initial_prompt: Optional[str]) -> str:
    if user_theme:
        return user_theme
    if initial_prompt:
        for line in initial_prompt.splitlines():
            candidate = line.strip()
            if candidate:
                return candidate[:120]
    return "Custom Dummy Data"


def run_from_args(args) -> int:
    extracted_dir: Path = args.extracted_dir.resolve()
    if not extracted_dir.exists():
        raise FileNotFoundError(f"Extracted directory not found: {extracted_dir}")

    reference_csv = select_reference_csv(extracted_dir, args.reference_csv)
    migration_dir = select_migration_dir(extracted_dir, args.migration_dir)
    output_dir = ensure_output_dir(args.output_dir or (extracted_dir / "dummy_data"))
    initial_prompt = getattr(args, "initial_prompt_text", None)
    theme = _derive_theme(args.theme, initial_prompt)

    session_dir = _prepare_session_dir(output_dir)
    manifest_path = session_dir / "agent_manifest.json"

    creation_arg = getattr(args, "creation_order", None)
    creation_order = creation_arg.resolve() if creation_arg else None

    manifest = _build_manifest(
        extracted_dir=extracted_dir,
        reference_csv=reference_csv,
        migration_dir=migration_dir,
        output_dir=output_dir,
        theme=theme,
        rows=args.rows,
        model=args.model,
        max_steps=args.max_steps,
        session_dir=session_dir,
        initial_prompt=initial_prompt,
        creation_order=creation_order,
    )

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"Prepared Claude Agent manifest at {manifest_path}")
    cli_command = _resolve_agent_cli(args.agent_cli)
    pretty = " ".join(cli_command) if cli_command else "not found"
    print(f"Using Claude Agent SDK runner: {pretty}")

    if not args.launch:
        if not cli_command:
            print(
                "Install Node.js and the Claude Agent SDK (e.g., `npm install @anthropic-ai/claude-agent-sdk`) "
                "or supply --agent-cli to point at a compatible runner."
            )
        else:
            command_preview = " ".join([*cli_command, str(manifest_path)])
            print(f"Run `{command_preview}` to start the agent session.")
        return 0

    if not cli_command:
        raise RuntimeError(
            "Claude Agent SDK runner not found. Install the SDK or supply --agent-cli."
        )

    command = [*cli_command, str(manifest_path)]
    print("Launching Claude Agent SDK...")
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(
            f"Claude Agent SDK exited with status {exc.returncode}. Check logs under {session_dir}."
        ) from exc

    print(f"Agent session completed. Review outputs in {output_dir}.")
    return 0


def _prepare_session_dir(output_dir: Path) -> Path:
    runs_root = output_dir / "agent_runs"
    runs_root.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    session_dir = runs_root / f"session_{timestamp}"
    session_dir.mkdir(parents=True)
    return session_dir


def _build_manifest(
    *,
    extracted_dir: Path,
    reference_csv: Path,
    migration_dir: Path,
    output_dir: Path,
    theme: str,
    rows: int,
    model: str,
    max_steps: int,
    session_dir: Path,
    initial_prompt: Optional[str],
    creation_order: Optional[Path],
) -> dict:
    return {
        "metadata": {
            "theme": theme,
            "rows_per_table": rows,
            "generated_at": datetime.utcnow().isoformat() + "Z",
            "additional_prompt": initial_prompt or "",
        },
        "paths": {
            "extracted_dir": str(extracted_dir),
            "reference_csv": str(reference_csv),
            "templates_dir": str(migration_dir),
            "output_dir": str(output_dir),
            "repo_root": str(REPO_ROOT),
            "session_dir": str(session_dir),
            "creation_order": str(creation_order) if creation_order else None,
        },
        "agent": {
            "model": model,
            "max_steps": max_steps,
        },
    }


def _resolve_agent_cli(explicit: Optional[str]) -> Optional[List[str]]:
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
            env = Path(tokens[0]).expanduser().resolve()
            if env.exists():
                return [str(env)]
        else:
            return tokens

    node_bin = shutil.which("node")
    if node_bin and RUNNER_SCRIPT.exists():
        return [node_bin, str(RUNNER_SCRIPT)]

    return None
