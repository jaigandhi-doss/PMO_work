import json
import tempfile
from pathlib import Path

from migration_automation.migrator import MigratorConfig, prepare_migrator_manifest
from migration_automation.organizer import OrganizerConfig, run_organizer


def create_basic_extracted_dir(root: Path) -> Path:
    org_dir = root / "Org"
    org_dir.mkdir()
    (org_dir / "Source_Data").mkdir()
    (org_dir / "migration" / "templates").mkdir(parents=True)

    source_csv = org_dir / "Source_Data" / "Contacts.csv"
    source_csv.write_text("Name\nAlice\n", encoding="utf-8")

    template_csv = org_dir / "migration" / "templates" / "Contacts.csv"
    template_csv.write_text("Name\n", encoding="utf-8")

    reference_csv = org_dir / "tables_and_fields_reference.csv"
    reference_csv.write_text("Table Name,Field Name\nContacts,Name\n", encoding="utf-8")
    return org_dir


def test_run_organizer_creates_manifest_and_subproject_structure():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        org_dir = create_basic_extracted_dir(root)

        config = OrganizerConfig(extracted_dir=org_dir)
        run_dir = run_organizer(config)

        manifest = json.loads((run_dir / "session_manifest.json").read_text(encoding="utf-8"))
        assert manifest["session_type"] == "migration_organizer"

        subprojects_root = org_dir / "migration" / "automation" / "subprojects"
        assert any(subprojects_root.iterdir())


def test_prepare_migrator_manifest_contains_paths():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        org_dir = create_basic_extracted_dir(root)

        run_organizer(OrganizerConfig(extracted_dir=org_dir))

        subproject_id = next((org_dir / "migration" / "automation" / "subprojects").iterdir()).name
        result = prepare_migrator_manifest(
            MigratorConfig(extracted_dir=org_dir, subproject_id=subproject_id)
        )

        manifest = json.loads(result["manifest_path"].read_text(encoding="utf-8"))
        assert manifest["session_type"] == "migration_migrator"
        paths = manifest["paths"]
        assert Path(paths["reference_csv"]).exists()
