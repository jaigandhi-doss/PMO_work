"""Extract workflows from a DOSS organization."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from ..workflow_extraction import (
    DossAPIConfig,
    WorkflowAPI,
    WorkflowDiscovery,
    WorkflowOutputGenerator,
    get_auth_token,
)


def setup_logging(verbose: bool = False) -> None:
    """Configure logging for workflow extraction."""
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


def register(subparsers: argparse._SubParsersAction) -> None:
    """Register the extract-workflows command."""
    parser = subparsers.add_parser(
        "extract-workflows",
        help="Extract workflows from a DOSS organization",
        description="Extract, parse, and analyze workflows via GraphQL API",
    )

    parser.add_argument(
        "organization_id",
        help="The organization ID to extract workflows from",
    )

    parser.add_argument(
        "--data-model-csv",
        help="Path to data model CSV for enrichment",
    )

    parser.add_argument(
        "--output-dir",
        default="./workflow_extractions",
        help="Directory for output files (default: ./workflow_extractions)",
    )

    parser.add_argument(
        "--max-workers",
        type=int,
        default=5,
        help="Maximum parallel workers for API requests (default: 5)",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Test connection without full extraction",
    )

    parser.set_defaults(handler=handler)


def handler(args: argparse.Namespace) -> int:
    """Execute the workflow extraction command."""
    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    try:
        # Get authentication token
        auth_token = get_auth_token()

        # Create API client
        logger.info("Connecting to DOSS API...")
        config = DossAPIConfig(
            auth_token=auth_token,
            api_url="https://api-admin.doss.com/graphql",
            organization_id=args.organization_id,
        )
        api = WorkflowAPI(config)

        # Test connection
        logger.info("Testing connection for organization: %s", args.organization_id)
        org_data = api.get_organization(args.organization_id)

        if not org_data or "organization" not in org_data:
            logger.error("Failed to connect to organization. Check your auth token and org ID.")
            return 1

        org_name = org_data["organization"].get("name", "Unknown")
        logger.info("Connected to organization: %s", org_name)

        # Dry run mode
        if args.dry_run:
            logger.info("Dry run complete. Connection successful.")
            workflows = api.list_workflows(args.organization_id)
            logger.info("Found %d workflows:", len(workflows))
            for wf in workflows[:10]:
                logger.info("  - %s (ID: %s)", wf.get("name"), wf.get("id"))
            if len(workflows) > 10:
                logger.info("  ... and %d more", len(workflows) - 10)
            return 0

        # Full extraction
        logger.info("Starting workflow extraction...")
        discovery = WorkflowDiscovery(api, max_workers=args.max_workers)
        extraction = discovery.discover_organization_workflows(args.organization_id)

        # Generate outputs
        logger.info("Generating output files...")
        output_gen = WorkflowOutputGenerator(data_model_csv=args.data_model_csv)
        output_path = output_gen.generate_all_outputs(extraction, args.output_dir)

        # Print summary
        print("\n" + "=" * 60)
        print("WORKFLOW EXTRACTION COMPLETE")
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
    except Exception as exc:
        logger.error("Extraction failed: %s", exc, exc_info=True)
        return 1
