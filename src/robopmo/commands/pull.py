"""Pull updates from DOSS to a git-tracked organization repository."""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path


def register(subparsers) -> None:
    """Register the pull-org command."""
    parser = subparsers.add_parser(
        "pull-org",
        help="Sync updates from DOSS to a git-tracked organization repository",
    )
    parser.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=None,
        help="Path to org repository (default: current directory)",
    )
    parser.add_argument(
        "--tables-only",
        action="store_true",
        help="Only sync table schemas",
    )
    parser.add_argument(
        "--actions-only",
        action="store_true",
        help="Only sync workflow actions",
    )
    parser.add_argument(
        "--forms-only",
        action="store_true",
        help="Only sync forms",
    )
    parser.add_argument(
        "--workflows-only",
        action="store_true",
        help="Only sync workflow metadata",
    )
    parser.add_argument(
        "--no-commit",
        action="store_true",
        help="Don't auto-commit changes",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed progress",
    )
    parser.set_defaults(handler=_run_pull)


def _run_pull(args) -> int:
    """Execute the pull-org command."""
    from ..git_org import OrgSync, SyncOptions
    from ..git_org.config import find_repo_root, OrgConfig
    from ..git_org.repo import GitRepo

    # Find repository root
    start_path = args.path or Path.cwd()
    repo_root = find_repo_root(start_path)

    if repo_root is None:
        print(
            f"Error: Not a robopmo organization repository: {start_path}\n"
            "Run 'robopmo retrieve-org-git <org_id>' to create one.",
            file=sys.stderr,
        )
        return 1

    # Load config
    try:
        config = OrgConfig.load(repo_root)
    except FileNotFoundError:
        print(f"Error: Invalid repository - no config found at {repo_root}", file=sys.stderr)
        return 1

    print(f"Pulling updates for: {config.org_name} ({config.org_id})")
    print(f"Repository: {repo_root}")
    if config.last_sync:
        print(f"Last sync: {config.last_sync}")
    print("=" * 60)

    # Check for uncommitted changes in doss-admin/
    git = GitRepo(repo_root)
    doss_status = git.status("doss-admin")

    if doss_status.has_changes:
        print("\nUncommitted changes detected in doss-admin/")
        if not args.no_commit:
            print("Auto-committing local changes before sync...")
            git.add("doss-admin")
            committed = git.commit("Local changes before sync")
            if committed:
                print("  Committed local changes")
        else:
            print("Warning: Running with --no-commit, local changes may be overwritten")

    # Build sync options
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

    # Run sync
    try:
        sync = OrgSync(repo_root)
        result = sync.sync(options)

        # Regenerate visualizations and README
        print("\nRegenerating visualizations...")
        sync.generate_visualizations()

        print("Regenerating README.md...")
        sync.generate_readme()

        # Commit changes
        if not args.no_commit:
            git.add("doss-admin")
            git.add(".robopmo")
            git.add("Tables_and_Fields_Reference.csv")
            git.add("enum_fields.csv")
            git.add("visualizations")
            git.add("README.md")
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
            committed = git.commit(f"Sync from DOSS: {timestamp}")

            if committed:
                print("\nChanges committed")
            else:
                print("\nNo changes to commit")

        # Print summary
        print("\n" + "=" * 60)
        print("SYNC COMPLETE")
        print("=" * 60)
        print(result.summary())

        if result.errors:
            print("\nErrors:")
            for error in result.errors[:10]:
                print(f"  - {error}")
            if len(result.errors) > 10:
                print(f"  ... and {len(result.errors) - 10} more")

        # Show git diff summary if there were changes
        changed = git.get_changed_files()
        if changed:
            print(f"\nChanged files: {len(changed)}")
            if args.verbose:
                for f in changed[:20]:
                    print(f"  {f}")
                if len(changed) > 20:
                    print(f"  ... and {len(changed) - 20} more")

        return 0

    except Exception as e:
        print(f"Error during sync: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1
