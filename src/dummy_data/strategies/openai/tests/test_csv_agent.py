import unittest

from dummy_data.strategies.openai.agent import AgentError
from dummy_data.strategies.openai.csv_agent import _extract_csv_block, _parse_csv_rows


class CsvAgentParsingTests(unittest.TestCase):
    def test_extract_csv_block_prefers_code_block(self):
        text = """
Some intro
```csv
header1,header2
a,b
```
"""
        self.assertEqual(_extract_csv_block(text), "header1,header2\na,b")

    def test_extract_csv_block_falls_back_to_plain_text(self):
        text = "header1,header2\na,b"
        self.assertEqual(_extract_csv_block(text), text)

    def test_parse_csv_rows_success(self):
        raw = """
```csv
Name,Value
TEXT,TEXT
Alpha,10
Beta,20
```
"""
        rows = _parse_csv_rows(raw, ["Name", "Value"], ["TEXT", "TEXT"], 2)
        self.assertEqual(rows, [{"Name": "Alpha", "Value": "10"}, {"Name": "Beta", "Value": "20"}])

    def test_parse_csv_rows_missing_header_raises(self):
        raw = """
```csv
Foo,Bar
TEXT,TEXT
1,2
```
"""
        with self.assertRaisesRegex(AgentError, "missing expected header"):
            _parse_csv_rows(raw, ["Name", "Value"], ["TEXT", "TEXT"], 1)

    def test_parse_csv_rows_type_hint_mismatch(self):
        raw = """
```csv
Name,Value
TEXT,INTEGER
Alpha,10
```
"""
        with self.assertRaisesRegex(AgentError, "Type hint row does not match"):
            _parse_csv_rows(raw, ["Name", "Value"], ["TEXT", "TEXT"], 1)


if __name__ == "__main__":
    unittest.main()
