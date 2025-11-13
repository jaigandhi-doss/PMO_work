#!/usr/bin/env python3

"""End-to-end automation driver for Claude-based CSV migrations."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from migration_automation.runner import AutomationSettings, MigrationAutomationRunner


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the migration automation pipeline")
    parser.add_argument("extracted_dir", type=Path, help="Path to the extracted organization directory")
    parser.add_argument("--theme", help="Optional theme forwarded to the organizer session")
    parser.add_argument("--agent-cli", help="Explicit Claude Agent SDK executable")
    parser.add_argument("--model", help="Claude model slug")
    parser.add_argument("--max-steps", type=int, help="Maximum agent steps per session")
    parser.add_argument("--auto-launch", action="store_true", help="Automatically invoke Claude sessions after manifest creation")
    parser.add_argument("--max-attempts", type=int, default=3, help="Maximum validation attempts per subproject")
    parser.add_argument("--organizer-resume", action="store_true", help="Reuse existing organizer subproject structure")
    parser.add_argument("--orchestrator-resume", action="store_true", help="Reuse existing orchestrator todo state")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    settings = AutomationSettings(
        extracted_dir=args.extracted_dir,
        theme=args.theme,
        agent_cli=args.agent_cli,
        model=args.model,
        max_steps=args.max_steps,
        auto_launch=args.auto_launch,
        max_attempts=args.max_attempts,
        organizer_resume=args.organizer_resume,
        orchestrator_resume=args.orchestrator_resume,
    )

    runner = MigrationAutomationRunner(settings)
    try:
        organizer_run = runner.prepare_subprojects()
        print(f"Organizer manifest ready: {organizer_run / 'session_manifest.json'}")
        orchestrator_run = runner.run_orchestrator()
        print(f"Orchestrator manifest ready: {orchestrator_run / 'master_manifest.json'}")
        outcomes = runner.run_migrators()
    except Exception as exc:  # pragma: no cover - CLI surface
        parser.error(str(exc))
        return 2

    print("Migration outcomes:")
    for subproject, status in outcomes.items():
        print(f"  - {subproject}: {status}")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry
    sys.exit(main())
