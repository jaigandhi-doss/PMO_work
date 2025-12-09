"""Main orchestrator for organization sync operations."""

from __future__ import annotations

import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from doss_api import DossAPI

from .config import OrgConfig
from .repo import GitRepo, create_gitignore
from .tables import TableSync
from .actions import ActionSync
from .forms import FormSync
from .workflows import WorkflowSync


@dataclass
class SyncOptions:
    """Options for sync operation."""

    tables: bool = True
    actions: bool = True
    forms: bool = True
    workflows: bool = True
    concurrency: int = 3
    verbose: bool = False


@dataclass
class SyncResult:
    """Results from a sync operation."""

    tables_synced: int = 0
    tables_deleted: int = 0
    actions_synced: int = 0
    actions_deleted: int = 0
    actions_broken: int = 0
    forms_synced: int = 0
    forms_deleted: int = 0
    workflows_synced: int = 0
    workflows_deleted: int = 0
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "tables": {"synced": self.tables_synced, "deleted": self.tables_deleted},
            "actions": {"synced": self.actions_synced, "deleted": self.actions_deleted, "broken": self.actions_broken},
            "forms": {"synced": self.forms_synced, "deleted": self.forms_deleted},
            "workflows": {"synced": self.workflows_synced, "deleted": self.workflows_deleted},
            "errors": self.errors,
        }

    def summary(self) -> str:
        """Generate human-readable summary."""
        lines = []
        if self.tables_synced or self.tables_deleted:
            lines.append(f"Tables: {self.tables_synced} synced, {self.tables_deleted} deleted")
        if self.actions_synced or self.actions_deleted or self.actions_broken:
            broken_str = f", {self.actions_broken} broken" if self.actions_broken else ""
            lines.append(f"Actions: {self.actions_synced} synced, {self.actions_deleted} deleted{broken_str}")
        if self.forms_synced or self.forms_deleted:
            lines.append(f"Forms: {self.forms_synced} synced, {self.forms_deleted} deleted")
        if self.workflows_synced or self.workflows_deleted:
            lines.append(f"Workflows: {self.workflows_synced} synced, {self.workflows_deleted} deleted")
        if self.errors:
            lines.append(f"Errors: {len(self.errors)}")
        return "\n".join(lines) if lines else "No changes"


class OrgSync:
    """Orchestrates organization sync operations."""

    DOSS_DIR_NAME = "doss-admin"

    def __init__(self, repo_root: Path, api: DossAPI | None = None):
        self.root = repo_root
        self.api = api or DossAPI()
        self.doss_dir = repo_root / self.DOSS_DIR_NAME

    @classmethod
    def create_new(
        cls,
        org_id: str,
        output_dir: Path | None = None,
        api: DossAPI | None = None,
    ) -> tuple["OrgSync", Path]:
        """Create a new git-tracked organization repository.

        Args:
            org_id: The organization ID to sync
            output_dir: Parent directory to create repo in (default: cwd)
            api: Optional DossAPI instance

        Returns:
            Tuple of (OrgSync instance, repo_root path)
        """
        api = api or DossAPI()

        # Fetch org info to get name and full response
        org_response = api.fetch_organization_info(org_id)
        org_data = org_response.get("data", {}).get("organization", {})
        org_name = org_data.get("name", org_id)

        # Create directory
        parent = output_dir or Path.cwd()
        repo_root = parent / sanitize_dirname(org_name)

        if repo_root.exists():
            raise FileExistsError(
                f"Directory already exists: {repo_root}\n"
                "Use 'pull-org' to update an existing repository."
            )

        repo_root.mkdir(parents=True)

        # Initialize git
        git = GitRepo(repo_root)
        git.init()

        # Create .gitignore
        create_gitignore(repo_root)

        # Create directory structure
        doss_dir = repo_root / cls.DOSS_DIR_NAME
        doss_dir.mkdir()
        (repo_root / "local").mkdir()
        (repo_root / "local" / "scripts").mkdir()
        (repo_root / "local" / "notes").mkdir()
        (repo_root / "local" / "migrations").mkdir()
        (repo_root / "visualizations").mkdir()  # Tracked, for GitHub

        # Save org.json with the full getOrganization response
        from .index import write_json_file
        write_json_file(doss_dir / "org.json", org_data)

        # Create and save config
        config = OrgConfig(org_id=org_id, org_name=org_name)
        config.save(repo_root)

        return cls(repo_root, api), repo_root

    def load_config(self) -> OrgConfig:
        """Load the organization config."""
        return OrgConfig.load(self.root)

    def sync(self, options: SyncOptions | None = None) -> SyncResult:
        """Perform a full sync of the organization.

        Args:
            options: Sync options (defaults to syncing everything)

        Returns:
            SyncResult with counts of synced/deleted items
        """
        options = options or SyncOptions()
        config = self.load_config()
        result = SyncResult()

        print(f"Syncing organization: {config.org_name} ({config.org_id})")

        # Sync tables
        if options.tables:
            print("\nSyncing tables...")
            table_sync = TableSync(self.doss_dir / "tables", self.api, config.org_id)
            table_result = table_sync.sync(verbose=options.verbose)
            result.tables_synced = table_result["synced"]
            result.tables_deleted = table_result["deleted"]
            result.errors.extend(table_result.get("errors", []))
            print(f"  Tables: {result.tables_synced} synced, {result.tables_deleted} deleted")

        # Sync actions
        if options.actions:
            print("\nSyncing actions...")
            action_sync = ActionSync(
                self.doss_dir / "actions",
                self.api,
                config.org_id,
                concurrency=options.concurrency,
            )
            action_result = action_sync.sync(verbose=options.verbose)
            result.actions_synced = action_result["synced"]
            result.actions_deleted = action_result["deleted"]
            result.actions_broken = action_result.get("broken", 0)
            result.errors.extend(action_result.get("errors", []))
            broken_str = f", {result.actions_broken} broken" if result.actions_broken else ""
            print(f"  Actions: {result.actions_synced} synced, {result.actions_deleted} deleted{broken_str}")

        # Sync forms
        if options.forms:
            print("\nSyncing forms...")
            form_sync = FormSync(
                self.doss_dir / "forms",
                self.api,
                config.org_id,
                concurrency=options.concurrency,
            )
            form_result = form_sync.sync(verbose=options.verbose)
            result.forms_synced = form_result["synced"]
            result.forms_deleted = form_result["deleted"]
            result.errors.extend(form_result.get("errors", []))
            print(f"  Forms: {result.forms_synced} synced, {result.forms_deleted} deleted")

        # Sync workflows
        if options.workflows:
            print("\nSyncing workflows...")
            workflow_sync = WorkflowSync(self.doss_dir / "workflows", self.api, config.org_id)
            workflow_result = workflow_sync.sync(verbose=options.verbose)
            result.workflows_synced = workflow_result["synced"]
            result.workflows_deleted = workflow_result["deleted"]
            result.errors.extend(workflow_result.get("errors", []))
            print(f"  Workflows: {result.workflows_synced} synced, {result.workflows_deleted} deleted")

        # Generate reference files
        if options.tables:
            print("\nGenerating reference files...")
            self._generate_reference_files(config.org_id)

        # Update config with sync stats
        config.update_sync_time()
        config.last_sync_stats = result.to_dict()
        config.save(self.root)

        return result

    def _generate_reference_files(self, org_id: str) -> None:
        """Generate reference CSV and enum analysis files.

        These are placed at the repo root level - tracked by git for GitHub
        but we don't care about diff history (regenerated on each sync).

        Uses locally synced files instead of making new API calls.
        """
        from csv_generator import CSVGenerator
        from enum_extractor import EnumExtractor

        from .local_data_model import build_data_model_from_local

        # Build data model from locally synced files (no API calls needed)
        data_model = build_data_model_from_local(self.doss_dir, org_id)

        # Generate reference CSV at root level (tracked, pushed to GH)
        csv_path = self.root / "Tables_and_Fields_Reference.csv"
        CSVGenerator.generate_complete_csv(data_model, str(csv_path))

        # Generate enum analysis at root level
        enum_extractor = EnumExtractor(data_model)
        if enum_extractor.extract_from_data_model(data_model):
            enum_extractor.export_to_csv(str(self.root / "enum_fields.csv"))

    def generate_visualizations(self) -> None:
        """Generate visualization files to visualizations/ directory.

        These are tracked by git for GitHub but we don't care about
        diff history - they're regenerated on each sync.

        Uses locally synced files instead of making new API calls.
        """
        from html_generator import generate_interactive_html

        from .local_data_model import build_data_model_from_local

        config = self.load_config()
        # Build data model from locally synced files (no API calls needed)
        data_model = build_data_model_from_local(self.doss_dir, config.org_id)

        viz_dir = self.root / "visualizations"
        viz_dir.mkdir(parents=True, exist_ok=True)

        # Generate HTML
        html_content = generate_interactive_html(data_model)
        (viz_dir / "table_relationships.html").write_text(html_content, encoding="utf-8")

        # Generate DOT and PNG
        dot_content = self._generate_dot(data_model)
        (viz_dir / "table_relationships.dot").write_text(dot_content, encoding="utf-8")

        try:
            import subprocess
            subprocess.run(
                ["dot", "-Tpng", str(viz_dir / "table_relationships.dot"),
                 "-o", str(viz_dir / "table_relationships.png")],
                capture_output=True, check=True,
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass  # Graphviz not available

    def _generate_dot(self, data_model) -> str:
        """Generate DOT graph content."""
        lines = ["digraph DataModel {", "  rankdir=LR;", "  node [shape=box];", ""]

        for table in data_model.tables.values():
            color = "lightblue" if not table.is_child_table else "peachpuff"
            label = f"{table.name}\\n({len(table.columns)} fields)"
            lines.append(f'  "{table.id}" [label="{label}", fillcolor={color}, style=filled];')

        lines.append("")

        for rel in data_model.get_lookup_relationships():
            lines.append(
                f'  "{rel.source_table_id}" -> "{rel.target_table_id}" '
                f'[label="{rel.source_column_name}", color=blue];'
            )

        for rel in data_model.get_parent_child_relationships():
            lines.append(
                f'  "{rel.source_table_id}" -> "{rel.target_table_id}" '
                f'[label="child of", color=red, style=dashed];'
            )

        lines.append("}")
        return "\n".join(lines)

    def generate_readme(self) -> None:
        """Generate README.md with org info, stats, and visualization."""
        config = self.load_config()

        # Collect statistics from index files
        stats = self._collect_stats()

        # Generate README content
        readme_content = self._build_readme_content(config, stats)

        # Write README
        readme_path = self.root / "README.md"
        readme_path.write_text(readme_content, encoding="utf-8")

    def _collect_stats(self) -> dict[str, Any]:
        """Collect statistics from index files."""
        import json

        stats = {
            "tables": 0,
            "child_tables": 0,
            "actions": 0,
            "workflows": 0,
            "forms_v1": 0,
            "forms_v2": 0,
        }

        # Count tables
        tables_index = self.doss_dir / "tables" / "_index.json"
        if tables_index.exists():
            with open(tables_index) as f:
                index = json.load(f)
                stats["tables"] = len(index)
                stats["child_tables"] = sum(1 for v in index.values() if v.get("is_child"))

        # Count actions
        actions_index = self.doss_dir / "actions" / "_index.json"
        if actions_index.exists():
            with open(actions_index) as f:
                index = json.load(f)
                stats["actions"] = len(index)
                stats["workflows"] = len(set(v.get("workflow_id") for v in index.values()))

        # Count forms
        forms_index = self.doss_dir / "forms" / "_index.json"
        if forms_index.exists():
            with open(forms_index) as f:
                index = json.load(f)
                for v in index.values():
                    if v.get("version") == "v1":
                        stats["forms_v1"] += 1
                    else:
                        stats["forms_v2"] += 1

        return stats

    def _build_readme_content(self, config: OrgConfig, stats: dict[str, Any]) -> str:
        """Build README.md content."""
        # Format last sync time nicely
        last_sync_display = "Never"
        if config.last_sync:
            try:
                dt = datetime.fromisoformat(config.last_sync)
                last_sync_display = dt.strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                last_sync_display = config.last_sync

        total_forms = stats["forms_v1"] + stats["forms_v2"]
        top_level_tables = stats["tables"] - stats["child_tables"]

        readme = f"""# {config.org_name}

> DOSS Organization extracted with [ROBOPMO](https://github.com/your-org/robopmo)

## Overview

| Property | Value |
|----------|-------|
| **Organization ID** | `{config.org_id}` |
| **Last Synced** | {last_sync_display} |

## Structure

| Component | Count |
|-----------|-------|
| Tables | {stats["tables"]} ({top_level_tables} top-level, {stats["child_tables"]} child) |
| Workflows | {stats["workflows"]} |
| Actions | {stats["actions"]} |
| Forms | {total_forms} ({stats["forms_v1"]} v1, {stats["forms_v2"]} v2) |

## Data Model Visualization

![Table Relationships](visualizations/table_relationships.png)

### Interactive Version

For the full interactive visualization with draggable nodes:

**Option 1: View locally**
```bash
open visualizations/table_relationships.html
```

**Option 2: View on GitHub**
<!-- Replace YOUR_USERNAME/YOUR_REPO with your actual GitHub repository -->
[View Interactive Diagram](https://htmlpreview.github.io/?https://github.com/YOUR_USERNAME/YOUR_REPO/blob/main/visualizations/table_relationships.html)

## Directory Structure

```
{config.org_name}/
├── doss-admin/          # Synced data from DOSS (version controlled)
│   ├── org.json         # Organization metadata
│   ├── tables/          # Table schemas
│   ├── actions/         # Workflow actions
│   ├── forms/           # Forms (v1 and v2)
│   └── workflows/       # Workflow metadata
├── local/               # Your work (gitignored)
├── visualizations/      # Diagrams
└── *.csv                # Reference files
```

## Syncing Updates

To pull the latest changes from DOSS:

```bash
robopmo pull-org
```

This will:
1. Auto-commit any local changes to `doss-admin/`
2. Fetch fresh data from DOSS
3. Regenerate visualizations and reference files
4. Commit the sync with a timestamp

---

*Generated by ROBOPMO on {datetime.now().strftime("%Y-%m-%d")}*
"""
        return readme


def sanitize_dirname(name: str) -> str:
    """Sanitize a string for use as a directory name."""
    replacements = {
        "/": "-", "\\": "-", ":": "-", "*": "", "?": "",
        '"': "", "<": "", ">": "", "|": "",
    }
    for old, new in replacements.items():
        name = name.replace(old, new)
    return name.strip()
