#!/usr/bin/env python3

"""Coordinate Claude-driven migration subprojects."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict

from migration_automation import OrchestratorConfig, run_orchestrator


def parse_metadata(pairs: list[str]) -> Dict[str, str]:
    metadata: Dict[str, str] = {}
    for pair in pairs:
        if "=" not in pair:
            raise argparse.ArgumentTypeError(
                f"Metadata entries must use key=value format (received: {pair})."
            )
        key, value = pair.split("=", 1)
        metadata[key.strip()] = value.strip()
    return metadata


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the migration orchestrator")
    parser.add_argument(
        "extracted_dir",
        type=Path,
        help="Path to the extracted organization directory",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reuse existing todo_state.json and transcripts",
    )
    parser.add_argument(
        "--max-parallel",
        type=int,
        default=1,
        help="Maximum number of concurrent subagents to request",
    )
    parser.add_argument(
        "--model",
        help="Claude model slug to record in the orchestrator manifest",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        help="Maximum tool-call steps shared with orchestrator sessions",
    )
    parser.add_argument(
        "--agent-cli",
        help="Explicit Claude Agent SDK executable to invoke",
    )
    parser.add_argument(
        "--launch",
        action="store_true",
        help="Immediately invoke the orchestrator Claude session",
    )
    parser.add_argument(
        "--metadata",
        nargs="*",
        default=(),
        help="Arbitrary key=value metadata pairs stored alongside the manifest",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        metadata = parse_metadata(list(args.metadata)) if args.metadata else {}
        config = OrchestratorConfig(
            extracted_dir=args.extracted_dir,
            resume=args.resume,
            max_parallel=args.max_parallel,
            model=args.model,
            max_steps=args.max_steps,
            metadata=metadata,
            agent_cli=args.agent_cli,
            launch=args.launch,
        )
        run_dir = run_orchestrator(config)
    except Exception as exc:  # pragma: no cover - CLI surface
        parser.error(str(exc))
        return 2

    print(f"Orchestrator artifacts written to {run_dir}")
    if not args.launch:
        from migration_automation.sdk_runner import describe_command, resolve_agent_cli

        command = resolve_agent_cli(args.agent_cli)
        manifest = run_dir / "master_manifest.json"
        print("Claude Agent runner:", describe_command(command))
        if command:
            print("Launch with:", " ".join([*command, str(manifest)]))
        else:
            print("Install the Claude Agent SDK or supply --agent-cli to run the session.")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry
    sys.exit(main())
