"""Unified command-line interface for dummy data generation strategies."""

from __future__ import annotations

import argparse
import sys
from typing import Callable

from dummy_data.strategies.manual import cli as manual_cli
from dummy_data.strategies.openai import cli as openai_cli
from dummy_data.strategies.agent_sdk import cli as agent_sdk_cli


ProviderHandler = Callable[[argparse.Namespace], int]


def _add_manual_subparser(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "manual",
        help="Generate data using console or Claude responses",
    )
    manual_cli.configure_parser(parser)
    parser.set_defaults(_provider_handler=manual_cli.run_from_args)


def _add_openai_subparser(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "openai",
        help="Generate data using OpenAI structured outputs",
    )
    openai_cli.configure_parser(parser)
    parser.set_defaults(_provider_handler=openai_cli.run_from_args)


def _add_agent_sdk_subparser(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "agent",
        help="Generate data using Claude Agent SDK execution",
    )
    agent_sdk_cli.configure_parser(parser)
    parser.set_defaults(_provider_handler=agent_sdk_cli.run_from_args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Unified tooling for generating dummy data for DOSS organizations",
    )
    subparsers = parser.add_subparsers(dest="provider", required=True)
    _add_manual_subparser(subparsers)
    _add_openai_subparser(subparsers)
    _add_agent_sdk_subparser(subparsers)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    handler: ProviderHandler | None = getattr(args, "_provider_handler", None)
    if handler is None:
        parser.exit(status=2, message="error: provider handler not configured\n")

    try:
        return handler(args)
    except (FileNotFoundError, ValueError) as exc:
        parser.exit(status=2, message=f"error: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
