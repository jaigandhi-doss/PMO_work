#!/usr/bin/env python3

"""Prepare migration subprojects and Claude manifests for automation."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict

from migration_automation import OrganizerConfig, run_organizer


def parse_kv_pairs(pairs: list[str]) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for pair in pairs:
        if "=" not in pair:
            raise argparse.ArgumentTypeError(
                f"Metadata entries must use key=value format (received: {pair})."
            )
        key, value = pair.split("=", 1)
        result[key.strip()] = value.strip()
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prepare migration automation subprojects")
    parser.add_argument(
        "extracted_dir",
        type=Path,
        help="Path to the extracted organization directory",
    )
    parser.add_argument(
        "--theme",
        help="Optional thematic description forwarded to Claude sessions",
    )
    parser.add_argument(
        "--reference-csv",
        type=Path,
        help="Explicit path to tables_and_fields_reference.csv",
    )
    parser.add_argument(
        "--source-dir",
        type=Path,
        help="Override the default Source_Data directory path",
    )
    parser.add_argument(
        "--templates-dir",
        type=Path,
        help="Override the default migration templates directory",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Reuse existing subproject folders where present",
    )
    parser.add_argument(
        "--force-overwrite",
        action="store_true",
        help="Delete and recreate subproject folders if they already exist",
    )
    parser.add_argument(
        "--model",
        help="Claude model slug to record in the manifest",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        help="Maximum tool-call steps shared with Claude sessions",
    )
    parser.add_argument(
        "--agent-cli",
        help="Explicit Claude Agent SDK executable to invoke",
    )
    parser.add_argument(
        "--launch",
        action="store_true",
        help="Immediately invoke the Claude Agent SDK after preparing the manifest",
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
        metadata = parse_kv_pairs(list(args.metadata)) if args.metadata else {}
        config = OrganizerConfig(
            extracted_dir=args.extracted_dir,
            theme=args.theme,
            reference_csv=args.reference_csv,
            source_dir=args.source_dir,
            templates_dir=args.templates_dir,
            resume=args.resume,
            force_overwrite=args.force_overwrite,
            model=args.model,
            max_steps=args.max_steps,
            metadata=metadata,
            agent_cli=args.agent_cli,
            launch=args.launch,
        )
        run_dir = run_organizer(config)
    except Exception as exc:  # pragma: no cover - CLI surface
        parser.error(str(exc))
        return 2

    print(f"Organizer artifacts written to {run_dir}")
    if not args.launch:
        from migration_automation.sdk_runner import describe_command, resolve_agent_cli

        command = resolve_agent_cli(args.agent_cli)
        print("Claude Agent runner:", describe_command(command))
        if command:
            print("Launch with:", " ".join([*command, str(run_dir / "session_manifest.json")]))
        else:
            print("Install the Claude Agent SDK or supply --agent-cli to run the session.")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry
    sys.exit(main())
