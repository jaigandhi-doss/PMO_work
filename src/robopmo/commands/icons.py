"""Icon copy CLI command."""

from __future__ import annotations

import argparse

from doss_api import DossAPI

from ..icons import copy_icons_between_orgs


def register(subparsers) -> None:
    parser = subparsers.add_parser(
        "copy-icons-from-org",
        help="Copy table icons from a source organization into a target organization by name",
    )
    parser.add_argument("source_org_id", help="Organization ID to copy icons from")
    parser.add_argument("target_org_id", help="Organization ID to update icons in")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Plan icon updates without performing the API mutations",
    )
    parser.set_defaults(handler=_run)


def _run(args: argparse.Namespace) -> int:
    api = DossAPI()
    summary = copy_icons_between_orgs(
        api,
        args.source_org_id,
        args.target_org_id,
        dry_run=args.dry_run,
    )

    print(f"Source org: {summary.source_org_id}")
    print(f"Target org: {summary.target_org_id}")
    if args.dry_run:
        print("Dry run: no icon updates were sent")

    if summary.updates:
        print(f"Icons to update: {len(summary.updates)}")
        for update in summary.updates:
            print(
                f"  - {update.table_name}: {update.previous_icon_id or 'None'} -> {update.source_icon_id}"
            )
    else:
        print("No icon changes required")

    if summary.unchanged:
        print(f"Already matching: {len(summary.unchanged)}")

    if summary.missing_matches:
        print("No target match:")
        for name in summary.missing_matches:
            print(f"  - {name}")

    if summary.ambiguous_matches:
        print("Ambiguous matches:")
        for name in summary.ambiguous_matches:
            print(f"  - {name}")

    if summary.missing_icons:
        print("No icon in source:")
        for name in summary.missing_icons:
            print(f"  - {name}")

    return 0
