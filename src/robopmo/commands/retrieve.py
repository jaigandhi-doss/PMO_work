"""Organization data retrieval commands."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from csv_generator import CSVGenerator
from data_discovery import DataDiscovery
from doss_api import DossAPI
from enum_extractor import EnumExtractor

from .. import utils


def register(subparsers) -> None:
    # Original retrieve-org command (backward compatible)
    retrieve_parser = subparsers.add_parser(
        "retrieve-org",
        help="Extract an organization's schema, reference CSV, and starter visuals",
    )
    retrieve_parser.add_argument("org_id", help="Organization ID to extract")
    retrieve_parser.add_argument(
        "--output-dir",
        type=Path,
        help="Optional directory to create the extracted folder inside",
    )
    retrieve_parser.set_defaults(handler=_run_full_extract)

    # New git-tracked version
    git_parser = subparsers.add_parser(
        "retrieve-org-git",
        help="Extract organization to git-tracked repository (tables, actions, forms, workflows)",
    )
    git_parser.add_argument("org_id", help="Organization ID to extract")
    git_parser.add_argument(
        "--output-dir",
        type=Path,
        help="Directory to create the org folder inside (default: current directory)",
    )
    git_parser.add_argument(
        "--tables-only",
        action="store_true",
        help="Only sync table schemas",
    )
    git_parser.add_argument(
        "--actions-only",
        action="store_true",
        help="Only sync workflow actions",
    )
    git_parser.add_argument(
        "--forms-only",
        action="store_true",
        help="Only sync forms",
    )
    git_parser.add_argument(
        "--workflows-only",
        action="store_true",
        help="Only sync workflow metadata",
    )
    git_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed progress",
    )
    git_parser.add_argument(
        "--force",
        action="store_true",
        help="Create new repository even if org already extracted elsewhere",
    )
    git_parser.add_argument(
        "--skip-search",
        action="store_true",
        help="Skip searching for existing repositories (faster)",
    )
    git_parser.set_defaults(handler=_run_git_extract)

    schema_parser = subparsers.add_parser(
        "retrieve-org-schema",
        help="Fetch only schema assets for dummy-data workflows",
    )
    schema_parser.add_argument("org_id", help="Organization ID to extract")
    schema_parser.add_argument(
        "--output-dir",
        type=Path,
        help="Optional directory to create the extracted folder inside",
    )
    schema_parser.set_defaults(handler=_run_schema_only)


def _build_data_model(org_id: str):
    api_client = DossAPI()
    discovery = DataDiscovery(api_client)
    return discovery.build_complete_data_model(org_id)


def _prepare_destination(data_model, root: Path | None) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    org_name = data_model.organization_name or data_model.organization_id
    base_name = f"{utils.sanitize_filename(org_name)}_{timestamp}"
    parent = root or Path.cwd()
    destination = parent / base_name
    destination.mkdir(parents=True, exist_ok=False)
    return destination


def _write_common_assets(data_model, destination: Path) -> None:
    reference_csv = destination / "Tables_and_Fields_Reference.csv"
    utils.write_reference_csv(data_model, reference_csv)

    data_model_root = destination / "data_model"
    data_model_root.mkdir(parents=True, exist_ok=True)
    utils.write_complete_model_json(data_model, data_model_root / "complete_data_model.json")
    utils.dump_schemas(data_model, data_model_root / "schemas")

    enum_extractor = EnumExtractor(data_model)
    if enum_extractor.extract_from_data_model(data_model):
        utils.write_enum_analysis(enum_extractor, data_model_root / "enum_analysis")

    summary = CSVGenerator.generate_summary_report(data_model)
    (data_model_root / "summary_report.txt").write_text(summary, encoding="utf-8")


def _run_full_extract(args) -> int:
    data_model = _build_data_model(args.org_id)
    destination = _prepare_destination(data_model, args.output_dir)

    _write_common_assets(data_model, destination)
    utils.write_visualizations(data_model, destination / "visualizations")
    print(f"Extraction complete: {destination}")
    return 0


def _run_schema_only(args) -> int:
    data_model = _build_data_model(args.org_id)
    destination = _prepare_destination(data_model, args.output_dir)

    _write_common_assets(data_model, destination)
    print(f"Schema assets written to: {destination}")
    return 0


def _run_git_extract(args) -> int:
    """Extract organization to a git-tracked repository."""
    from ..git_org import OrgSync, SyncOptions, find_existing_org_repo, OrgConfig

    # Check if this org has already been extracted somewhere
    existing_repo = None
    if not args.skip_search and not args.force:
        print(f"Searching for existing repository for org {args.org_id}...")
        existing_repo = find_existing_org_repo(args.org_id)

    if existing_repo:
        try:
            config = OrgConfig.load(existing_repo)
            print(f"\nOrganization already extracted!")
            print(f"  Name: {config.org_name}")
            print(f"  Path: {existing_repo}")
            if config.last_sync:
                print(f"  Last synced: {config.last_sync}")
            print(f"\nTo update this repository, run:")
            print(f"  robopmo pull-org {existing_repo}")
            print(f"\nTo create a new extraction anyway, use --force")
            if not getattr(args, 'force', False):
                return 1
            print("\n--force specified, creating new repository...")
        except Exception:
            pass  # If we can't load config, proceed with new extraction

    # Determine which types to sync
    any_specific = args.tables_only or args.actions_only or args.forms_only or args.workflows_only

    if any_specific:
        options = SyncOptions(
            tables=args.tables_only,
            actions=args.actions_only,
            forms=args.forms_only,
            workflows=args.workflows_only,
            verbose=args.verbose,
        )
    else:
        options = SyncOptions(verbose=args.verbose)

    try:
        # Create new repository
        sync, repo_root = OrgSync.create_new(
            org_id=args.org_id,
            output_dir=args.output_dir,
        )

        print(f"\nCreated repository: {repo_root}")
        print("=" * 60)

        # Run sync
        result = sync.sync(options)

        # Generate visualizations and README
        print("\nGenerating visualizations...")
        sync.generate_visualizations()

        print("Generating README.md...")
        sync.generate_readme()

        # Initial commit
        from ..git_org.repo import GitRepo
        git = GitRepo(repo_root)
        git.add()
        git.commit("Initial extraction from DOSS")

        # Print summary
        print("\n" + "=" * 60)
        print("EXTRACTION COMPLETE")
        print("=" * 60)
        print(result.summary())

        if result.errors:
            print("\nErrors:")
            for error in result.errors[:20]:
                print(f"  - {error}")
            if len(result.errors) > 20:
                print(f"  ... and {len(result.errors) - 20} more")

        print(f"\nRepository: {repo_root}")
        print("\nDirectory structure:")
        print("  doss-admin/              - Synced data from DOSS (carefully tracked)")
        print("  local/                   - Your scripts, notes, migrations (gitignored)")
        print("  visualizations/          - HTML/PNG diagrams (tracked for GitHub)")
        print("  Tables_and_Fields_Reference.csv  - Schema reference (tracked)")
        print("\nNext steps:")
        print(f"  cd {repo_root.name}")
        print("  robopmo pull-org    # To sync updates from DOSS")

        return 0

    except FileExistsError as e:
        print(f"Error: {e}", file=__import__("sys").stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=__import__("sys").stderr)
        import traceback
        traceback.print_exc()
        return 1
