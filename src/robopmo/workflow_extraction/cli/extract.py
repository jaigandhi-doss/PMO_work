"""Command-line utilities for running workflow extractions."""

from __future__ import annotations

import argparse
import logging
from typing import Optional, Sequence

from .. import (
    DossAPIConfig,
    WorkflowAPI,
    WorkflowDiscovery,
    WorkflowOutputGenerator,
    get_auth_token,
)


def setup_logging(verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    format_str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    logging.basicConfig(
        level=level,
        format=format_str,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("workflow_extraction.log"),
        ],
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract workflows from a DOSS organization")
    parser.add_argument("organization_id", help="The organization ID to extract workflows from")
    parser.add_argument("--auth-token", help="Authentication token (overrides environment settings)")
    parser.add_argument(
        "--api-url",
        default="https://api-admin.doss.com/graphql",
        help="GraphQL API endpoint URL",
    )
    parser.add_argument("--data-model-csv", help="Path to data model CSV for enrichment")
    parser.add_argument("--output-dir", default="./output", help="Directory for output files")
    parser.add_argument("--max-workers", type=int, default=5, help="Maximum parallel workers for API requests")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    parser.add_argument("--dry-run", action="store_true", help="Test connection without full extraction")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    try:
        auth_token: Optional[str] = args.auth_token
        if not auth_token:
            auth_token = get_auth_token()

        logger.info("Connecting to DOSS API at %s", args.api_url)
        config = DossAPIConfig(
            auth_token=auth_token,
            api_url=args.api_url,
            organization_id=args.organization_id,
        )
        api = WorkflowAPI(config)

        logger.info("Testing connection for organization: %s", args.organization_id)
        org_data = api.get_organization(args.organization_id)

        if not org_data or "organization" not in org_data:
            logger.error("Failed to connect to organization. Check your auth token and org ID.")
            return 1

        org_name = org_data["organization"].get("name", "Unknown")
        logger.info("Connected to organization: %s", org_name)

        if args.dry_run:
            logger.info("Dry run complete. Connection successful.")
            workflows = api.list_workflows(args.organization_id)
            logger.info("Found %d workflows:", len(workflows))
            for wf in workflows[:10]:
                logger.info("  - %s (ID: %s)", wf.get("name"), wf.get("id"))
            if len(workflows) > 10:
                logger.info("  ... and %d more", len(workflows) - 10)
            return 0

        logger.info("Starting workflow extraction...")
        discovery = WorkflowDiscovery(api, max_workers=args.max_workers)
        extraction = discovery.discover_organization_workflows(args.organization_id)

        logger.info("Generating output files...")
        output_gen = WorkflowOutputGenerator(data_model_csv=args.data_model_csv)
        output_path = output_gen.generate_all_outputs(extraction, args.output_dir)

        print("\n" + "=" * 60)
        print("EXTRACTION COMPLETE")
        print("=" * 60)
        print(f"Organization: {extraction.organization_name}")
        print(f"Workflows extracted: {len(extraction.workflows)}")

        if extraction.statistics:
            print(f"Total actions: {extraction.statistics.get('total_actions', 0)}")
            print(f"Total steps: {extraction.statistics.get('total_steps', 0)}")
            print(f"Total triggers: {extraction.statistics.get('total_triggers', 0)}")

        if extraction.errors:
            print(f"\nErrors encountered: {len(extraction.errors)}")
            for error in extraction.errors[:5]:
                print(f"  - {error}")

        print(f"\nOutput files saved to: {output_path}")
        print("=" * 60)

        return 0

    except KeyboardInterrupt:
        logger.info("Extraction interrupted by user")
        return 130
    except ValueError as exc:
        logger.error("%s", exc)
        return 1
    except Exception as exc:  # pylint: disable=broad-except
        logger.error("Extraction failed: %s", exc, exc_info=True)
        return 1
