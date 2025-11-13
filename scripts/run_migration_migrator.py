#!/usr/bin/env python3

"""Launch a Claude migrator session for a specific subproject."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from migration_automation.migrator import MigratorConfig, prepare_migrator_manifest
from migration_automation.sdk_runner import describe_command, launch_session, resolve_agent_cli


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a migration migrator sub-session")
    parser.add_argument("extracted_dir", type=Path, help="Path to the extracted organization directory")
    parser.add_argument("subproject_id", help="Identifier for the subproject")
    parser.add_argument("--model", help="Claude model slug")
    parser.add_argument("--max-steps", type=int, help="Maximum agent steps")
    parser.add_argument("--agent-cli", help="Explicit Claude Agent SDK executable")
    parser.add_argument("--launch", action="store_true", help="Launch the session after manifest creation")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        config = MigratorConfig(
            extracted_dir=args.extracted_dir,
            subproject_id=args.subproject_id,
            model=args.model,
            max_steps=args.max_steps,
            agent_cli=args.agent_cli,
            launch=args.launch,
        )
        result = prepare_migrator_manifest(config)
    except Exception as exc:  # pragma: no cover - CLI
        parser.error(str(exc))
        return 2

    manifest_path = result["manifest_path"]
    run_dir = result["run_dir"]
    print(f"Migrator manifest written to {manifest_path}")

    command = resolve_agent_cli(args.agent_cli)
    print("Claude Agent runner:", describe_command(command))

    if args.launch:
        if not command:
            parser.error(
                "Claude Agent SDK runner not found. Install the SDK or pass --agent-cli."
            )
            return 2
        launch_session(manifest_path, args.agent_cli)
        print("Session completed. Review outputs under", run_dir)
    else:
        if command:
            print("Launch with:", " ".join([*command, str(manifest_path)]))
        else:
            print("Install the Claude Agent SDK or supply --agent-cli to run the session.")

    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry
    sys.exit(main())
