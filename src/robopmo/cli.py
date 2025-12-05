"""Unified command-line interface tailored for PMO workflows."""

from __future__ import annotations

import argparse
import sys
from typing import Callable, Iterable

from .commands import backfill, bootloader, copy_table, dummy_data, existing_table_gsheet, icons, migration, pull, retrieve, setup, sheets_validator, workflows


Handler = Callable[[argparse.Namespace], int]


def _configure_subcommands(subparsers: argparse._SubParsersAction) -> None:
    """Register all CLI subcommands."""

    for registrar in _iter_registrars():
        registrar(subparsers)


def _iter_registrars() -> Iterable[Callable[[argparse._SubParsersAction], None]]:
    yield setup.register
    yield retrieve.register
    yield pull.register
    yield bootloader.register
    yield copy_table.register
    yield icons.register
    yield dummy_data.register
    yield backfill.register
    yield migration.register
    yield sheets_validator.register
    yield existing_table_gsheet.register
    yield workflows.register


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="robopmo",
        description="Consolidated tooling for DOSS PMO workflows",
    )
    subparsers = parser.add_subparsers(dest="command")
    subparsers.required = True
    _configure_subcommands(subparsers)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    handler: Handler | None = getattr(args, "handler", None)
    if handler is None:
        parser.print_help(sys.stderr)
        return 2

    try:
        return handler(args)
    except KeyboardInterrupt:
        parser.exit(status=130, message="\nInterrupted by user\n")


__all__ = ["build_parser", "main"]
