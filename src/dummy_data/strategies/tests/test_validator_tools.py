import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from dummy_data.core.graph import load_dependency_graph
from dummy_data.strategies.manual.cli import (
    _build_feedback_map,
    _tables_to_retry,
)
from dummy_data.tools import ValidatorResult, ValidatorWarning, run_validator


REFERENCE_CSV_HEADER = (
    "On Table Workspace (Table Name),On Table Workspace (Table ID),Is Child Of (Table Name),"
    "Is Child Of (Table ID),Table Name,Table ID,Field Name,Field ID,Field Type,Field Required?,"
    "Field Looks Up to Table (Name),Field Looks Up to Table (ID),Field Looks Up to Field (Name),Field Looks Up to Field (ID)\n"
)


def _write_reference_csv(path: Path) -> None:
    rows = [
        ",,,,Orders,t_orders,Customer,f_customer,LOOKUP,TRUE,Customers,t_customers,Name,f_name\n",
        ",,,,Orders,t_orders,Order Number,f_order_number,TEXT,TRUE,,,\n",
        ",,,,Customers,t_customers,Name,f_name,TEXT,TRUE,,,\n",
    ]
    with path.open("w", encoding="utf-8") as handle:
        handle.write(REFERENCE_CSV_HEADER)
        for row in rows:
            handle.write(row)


class ValidatorToolTestCase(unittest.TestCase):
    def test_run_validator_collects_warnings(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            extracted_dir = Path(tmp_dir) / "extracted"
            output_dir = extracted_dir / "dummy_data"
            migration_dir = extracted_dir / "migration"

            migration_dir.mkdir(parents=True)
            output_dir.mkdir(parents=True)

            lookup_csv = extracted_dir / "org_tables.csv"
            lookup_csv.write_text("placeholder", encoding="utf-8")

            def fake_run(cmd, **kwargs):
                run_root = Path(cmd[-1])
                run_root.mkdir(parents=True, exist_ok=True)
                (run_root / "validation_warnings.csv").write_text(
                    "Table,Row,Column,Error Type,Message,Invalid Value,Valid Options (sample)\n"
                    "Orders,1,Customer,LOOKUP_NOT_FOUND,Lookup value 'Acme' not found in Customers.Name,Acme,\n",
                    encoding="utf-8",
                )
                (run_root / "upload_order_with_instructions.txt").write_text("order", encoding="utf-8")
                return subprocess.CompletedProcess(cmd, returncode=1, stdout="warn", stderr="")

            with mock.patch("dummy_data.tools.validator.subprocess.run", side_effect=fake_run):
                result = run_validator(extracted_dir, output_dir, python_executable=sys.executable)

            self.assertFalse(result.success)
            self.assertEqual(len(result.warnings), 1)
            self.assertTrue((output_dir / "validation_warnings.csv").exists())
            self.assertTrue((output_dir / "upload_order_with_instructions.txt").exists())


class ValidatorFeedbackTestCase(unittest.TestCase):
    def test_tables_to_retry_and_feedback(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            reference_csv = tmp_path / "tables_and_fields.csv"
            _write_reference_csv(reference_csv)

            graph = load_dependency_graph(reference_csv)

            warning = ValidatorWarning(
                table="Orders",
                row="1",
                column="Customer",
                error_type="LOOKUP_NOT_FOUND",
                message="Lookup value 'Acme' not found in Customers.Name",
                value="Acme",
                expected="",
            )
            result = ValidatorResult(
                success=False,
                stdout="",
                stderr="",
                warnings=[warning],
                warnings_path=None,
                upload_order_path=None,
            )

            table_lookup = {
                table.table_name.lower(): table_id for table_id, table in graph.tables.items()
            }
            tables = _tables_to_retry(result, table_lookup)

            self.assertIn("t_orders", tables)
            self.assertIn("t_customers", tables)

            feedback = _build_feedback_map(result, tables, graph)
            self.assertIn("t_orders", feedback)
            self.assertTrue(any("Acme" in line for line in feedback["t_orders"]))
            self.assertIn("t_customers", feedback)


if __name__ == "__main__":
    unittest.main()
