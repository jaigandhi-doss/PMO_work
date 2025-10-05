import tempfile
import unittest
from pathlib import Path

from dummy_data_generator.data_store import DataStore
from dummy_data_generator.graph import load_dependency_graph
from dummy_data_generator.sequencer import GenerationSequencer


REFERENCE_CSV_HEADER = (
    "On Table Workspace (Table Name),On Table Workspace (Table ID),Is Child Of (Table Name),"
    "Is Child Of (Table ID),Table Name,Table ID,Field Name,Field ID,Field Type,Field Required?,"
    "Field Looks Up to Table (Name),Field Looks Up to Table (ID),Field Looks Up to Field (Name),Field Looks Up to Field (ID)\n"
)


def write_reference_csv(path: Path):
    rows = [
        ",,,,Orders,t_orders,Customer,f_customer,LOOKUP,TRUE,Customers,t_customers,Name,f_name\n",
        ",,,,Orders,t_orders,Order Number,f_order_number,TEXT,TRUE,,,\n",
        ",,,,Customers,t_customers,Name,f_name,TEXT,TRUE,,,\n",
        ",,,,Customers,t_customers,Status,f_status,ENUM,FALSE,,,\n",
    ]
    with path.open("w", encoding="utf-8") as handle:
        handle.write(REFERENCE_CSV_HEADER)
        for row in rows:
            handle.write(row)


class SequencerTestCase(unittest.TestCase):
    def test_sequencer_and_backflow(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            reference_csv = tmp_path / "tables_and_fields.csv"
            write_reference_csv(reference_csv)

            graph = load_dependency_graph(reference_csv)
            store = DataStore(graph)
            sequencer = GenerationSequencer(graph, store)

            first_task = sequencer.next_task()
            self.assertIsNotNone(first_task)
            self.assertEqual(first_task.table.table_name, "Orders")

            order_rows = [{"Customer": "Acme Corp", "Order Number": "SO-001"}]
            store.record_rows(first_task.table.table_id, order_rows)
            for field in first_task.lookup_fields:
                for row in order_rows:
                    store.ensure_lookup_value(field, row.get(field.name))

            placeholders = store.table_state("t_customers").placeholders()
            self.assertEqual(len(placeholders), 1)
            self.assertEqual(placeholders[0].values["Name"], "Acme Corp")

            sequencer.mark_complete(first_task.table.table_id)

            second_task = sequencer.next_task()
            self.assertIsNotNone(second_task)
            self.assertEqual(second_task.table.table_name, "Customers")
            self.assertEqual(second_task.placeholders[0]["Name"], "Acme Corp")

            customer_rows = [{"Name": "Acme Corp", "Status": "Active"}]
            store.record_rows(second_task.table.table_id, customer_rows)
            sequencer.mark_complete(second_task.table.table_id)

            state_rows = list(store.table_state("t_customers").iter_rows())
            self.assertEqual(len(state_rows), 1)
            self.assertFalse(state_rows[0].is_placeholder)
            self.assertEqual(state_rows[0].values["Name"], "Acme Corp")


if __name__ == "__main__":
    unittest.main()
