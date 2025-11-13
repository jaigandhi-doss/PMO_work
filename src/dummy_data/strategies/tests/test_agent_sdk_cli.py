import stat
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

from dummy_data.strategies.agent_sdk import cli as agent_cli


REFERENCE_HEADER = (
    "On Table Workspace (Table Name),On Table Workspace (Table ID),Is Child Of (Table Name),"
    "Is Child Of (Table ID),Table Name,Table ID,Field Name,Field ID,Field Type,Field Required?,"
    "Field Looks Up to Table (Name),Field Looks Up to Table (ID),Field Looks Up to Field (Name),Field Looks Up to Field (ID)\n"
)


def _write_reference(path: Path) -> None:
    path.write_text(REFERENCE_HEADER + ",,,,Orders,t_orders,Name,f_name,TEXT,TRUE,,,\n", encoding="utf-8")


class AgentSdkCliTestCase(unittest.TestCase):
    def test_manifest_creation_without_launch(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            base = Path(tmp_dir)
            extracted = base / "org"
            extracted.mkdir()
            _write_reference(extracted / "Sample_tables_and_fields.csv")
            (extracted / "data_templates").mkdir()

            args = Namespace(
                extracted_dir=extracted,
                theme="Adventure Outfitters",
                rows=3,
                reference_csv=None,
                migration_dir=None,
                output_dir=None,
                model="claude-3-5-sonnet-latest",
                max_steps=10,
                agent_cli=None,
                launch=False,
                creation_order=None,
            )

            exit_code = agent_cli.run_from_args(args)
            self.assertEqual(exit_code, 0)

            dummy_dir = extracted / "dummy_data"
            self.assertTrue(dummy_dir.exists())
            runs = list((dummy_dir / "agent_runs").glob("session_*/agent_manifest.json"))
            self.assertEqual(len(runs), 1)
            manifest = runs[0].read_text(encoding="utf-8")
            self.assertIn("Adventure Outfitters", manifest)

    def test_launch_with_custom_cli(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            base = Path(tmp_dir)
            extracted = base / "org"
            extracted.mkdir()
            _write_reference(extracted / "Sample_tables_and_fields.csv")
            (extracted / "data_templates").mkdir()

            fake_cli = base / "fake_claude_agent.sh"
            fake_cli.write_text(
                "#!/bin/sh\n"
                "if [ ! -f \"$1\" ]; then\n"
                "  echo 'manifest not found' >&2\n"
                "  exit 2\n"
                "fi\n"
                "exit 0\n",
                encoding="utf-8",
            )
            fake_cli.chmod(fake_cli.stat().st_mode | stat.S_IEXEC)

            args = Namespace(
                extracted_dir=extracted,
                theme="Adventure Outfitters",
                rows=3,
                reference_csv=None,
                migration_dir=None,
                output_dir=None,
                model="claude-3-5-sonnet-latest",
                max_steps=10,
                agent_cli=str(fake_cli),
                launch=True,
                creation_order=None,
            )

            exit_code = agent_cli.run_from_args(args)
            self.assertEqual(exit_code, 0)


if __name__ == "__main__":
    unittest.main()
