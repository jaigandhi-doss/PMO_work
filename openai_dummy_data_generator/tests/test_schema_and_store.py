import tempfile
import unittest
from pathlib import Path

from dummy_data_generator.schema_loader import ColumnSchema, TableSchema
from openai_dummy_data_generator.data_store import StructuredDataStore
from openai_dummy_data_generator.schema_builder import build_schema_for_batch

from dummy_data_generator.graph import load_dependency_graph


REFERENCE_CSV_HEADER = (
    "On Table Workspace (Table Name),On Table Workspace (Table ID),Is Child Of (Table Name),"
    "Is Child Of (Table ID),Table Name,Table ID,Field Name,Field ID,Field Type,Field Required?,"
    "Field Looks Up to Table (Name),Field Looks Up to Table (ID),Field Looks Up to Field (Name),Field Looks Up to Field (ID)\n"
)


def write_reference_csv(path: Path):
    rows = [
        ",,,,Customers,t_customers,Name,f_name,TEXT,TRUE,,,\n",
        ",,,,Customers,t_customers,Status,f_status,ENUM,FALSE,,,\n",
        ",,,,Orders,t_orders,Order Number,f_order_number,TEXT,TRUE,,,\n",
        ",,,,Orders,t_orders,Customer,f_customer,LOOKUP,TRUE,Customers,t_customers,Name,f_name\n",
    ]
    with path.open("w", encoding="utf-8") as handle:
        handle.write(REFERENCE_CSV_HEADER)
        for row in rows:
            handle.write(row)


class SchemaAndStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)
        reference_csv = self.temp_path / "tables_and_fields.csv"
        write_reference_csv(reference_csv)
        self.graph = load_dependency_graph(reference_csv)

        self.customers_schema = TableSchema(
            table_name="Customers",
            columns=[
                ColumnSchema("Name", "REQUIRED - TEXT", True),
                ColumnSchema("Status", "ENUM: {Active, Inactive}", False),
                ColumnSchema("TYPE_HINT_DELETE_BEFORE_UPLOAD", "TYPE HINT", False, is_marker=True),
            ],
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_schema_builders_use_const_for_existing_values(self):
        schema_name, schema = build_schema_for_batch(
            self.customers_schema,
            [{"Name": "Acme Corp", "Status": "Active"}],
        )

        rows_schema = schema["properties"]["rows"]
        self.assertEqual(rows_schema["minItems"], 1)
        row_schema = rows_schema["prefixItems"][0]
        self.assertEqual(row_schema["properties"]["Name"], {"type": "string", "const": "Acme Corp"})
        self.assertEqual(row_schema["properties"]["Status"], {"type": "string", "const": "Active"})
        self.assertEqual(
            row_schema["properties"]["TYPE_HINT_DELETE_BEFORE_UPLOAD"],
            {"type": "string", "const": ""},
        )

    def test_data_store_batches_respect_target_count(self):
        store = StructuredDataStore(self.graph)
        batches = store.prepare_generation_batches("t_customers", target_count=2, batch_size=1)
        self.assertEqual(len(batches), 2)
        self.assertTrue(all(len(batch.records) == 1 for batch in batches))

        # Simulate generation completion for first batch
        first_batch = batches[0]
        store.apply_generated_batch(
            "t_customers",
            first_batch.records,
            [{"Name": "Acme Corp", "Status": "Active"}],
            source="Customers",
        )

        remaining_batches = store.prepare_generation_batches("t_customers", target_count=2, batch_size=2)
        self.assertEqual(len(remaining_batches), 1)
        self.assertEqual(len(remaining_batches[0].records), 1)


if __name__ == "__main__":
    unittest.main()
