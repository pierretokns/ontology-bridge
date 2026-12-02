import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from ontology_bridge.table_profile import MAX_DEPTH, VERSION, profile


class TableProfileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, text, suffix=".json"):
        path = self.root / ("synthetic" + suffix)
        path.write_bytes(text.encode("utf-8"))
        return path

    def fields(self, table):
        return {field["pointer"]: field for field in table["fields"]}

    def test_nested_orders_keep_types_missing_null_and_parent_identity(self):
        value = {"orders": [
            {"id": "same", "lines": [{"qty": 3, "optional": None}, {"qty": "3"}]},
            {"id": "same", "lines": [{"qty": 4}]},
        ]}
        path = self.write(json.dumps(value))
        result = profile(path)
        self.assertEqual(result["version"], VERSION)
        self.assertEqual(result["source"]["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertNotIn(str(self.root), json.dumps(result))
        tables = {table["locator"]["pointer"]: table for table in result["tables"]}
        self.assertEqual(set(tables), {"", "/orders", "/orders/0/lines", "/orders/1/lines"})
        self.assertEqual(tables["/orders"]["row_count"], 2)
        first = tables["/orders/0/lines"]
        self.assertEqual(first["parent_locator"], {"pointer": "/orders/0"})
        self.assertEqual(first["rows"][1], {"locator": {"pointer": "/orders/0/lines/1"}, "parent_locator": {"pointer": "/orders/0/lines"}})
        fields = self.fields(first)
        self.assertEqual(fields["/qty"]["type_counts"], {"integer": 1, "string": 1})
        self.assertEqual(fields["/optional"]["present_count"], 1)
        self.assertEqual(fields["/optional"]["null_count"], 1)
        self.assertEqual(fields["/optional"]["missing_count"], 1)
        self.assertEqual(result["coverage"]["table_rows"], 6)
        self.assertIn("not domain definitions", result["warnings"][0])

    def test_escaped_pointers_and_nested_object_field_presence(self):
        result = profile(self.write('{"a/b~c":[{"x/y~z":{"":7}},{}]}'))
        table = result["tables"][1]
        self.assertEqual(table["locator"]["pointer"], "/a~1b~0c")
        self.assertEqual(table["rows"][0]["locator"]["pointer"], "/a~1b~0c/0")
        fields = self.fields(table)
        self.assertEqual(fields["/x~1y~0z/"]["missing_count"], 1)
        self.assertEqual(fields["/x~1y~0z/"]["type_counts"], {"integer": 1})

    def test_jsonl_physical_lines_and_nested_pointers(self):
        result = profile(self.write('\n{"items":[{"n":1}]}\r\n\n{"items":[{"n":"1"}]}\n', ".jsonl"))
        self.assertEqual(result["coverage"]["source_rows"], 2)
        self.assertEqual([row["locator"]["line"] for row in result["tables"][0]["rows"]], [2, 4])
        nested = result["tables"][2]
        self.assertEqual(nested["locator"], {"pointer": "/items", "line": 4})
        self.assertEqual(nested["parent_locator"], {"pointer": "", "line": 4})
        self.assertEqual(nested["rows"][0]["locator"], {"pointer": "/items/0", "line": 4})

    def test_jsonl_unicode_line_separator_is_not_a_physical_line(self):
        result = profile(self.write('{"name":"a\u2028b"}\n{"name":"c"}', ".ndjson"))
        self.assertEqual(result["coverage"]["source_rows"], 2)

    def test_csv_strings_empty_values_and_multiline_receipts(self):
        result = profile(self.write('code,note,empty\r\n007,"first\nsecond",\r\n008,x,\r\n', ".csv"))
        fields = self.fields(result["tables"][0])
        self.assertEqual(fields["/code"]["type_counts"], {"string": 2})
        self.assertEqual(fields["/empty"]["empty_string_count"], 2)
        self.assertEqual(fields["/empty"]["null_count"], 0)
        self.assertEqual(fields["/empty"]["missing_count"], 0)
        self.assertEqual(result["tables"][0]["rows"][0]["locator"], {"line": 2, "end_line": 3})
        self.assertEqual(result["tables"][0]["rows"][1]["locator"], {"line": 4, "end_line": 4})

    def test_tsv_and_header_only_file(self):
        result = profile(self.write("code\tflag\n007\ttrue\n", ".tsv"))
        self.assertEqual(self.fields(result["tables"][0])["/flag"]["type_counts"], {"string": 1})
        empty = profile(self.write("code,optional\n", ".csv"))
        self.assertEqual(set(self.fields(empty["tables"][0])), {"/code", "/optional"})
        self.assertEqual(empty["coverage"]["table_rows"], 0)

    def test_non_table_arrays_have_complete_explicit_coverage(self):
        result = profile(self.write('{"values":[1,"2",null],"empty":[],"nested":[[{"a":true}]]}'))
        arrays = {item["locator"]["pointer"]: item for item in result["non_table_arrays"]}
        self.assertEqual(set(arrays), {"/values", "/empty", "/nested"})
        self.assertEqual(arrays["/values"]["type_counts"], {"integer": 1, "null": 1, "string": 1})
        self.assertEqual(result["tables"][1]["locator"]["pointer"], "/nested/0")
        self.assertTrue(result["coverage"]["complete"])

    def test_json_is_strict_and_mixed_arrays_are_rejected(self):
        for text in ('{"a":1,"a":2}', '{"x":NaN}', '{"x":Infinity}', '{"x":1e999}', '[{},1]', '[{},[]]', '{broken', 'null'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                profile(self.write(text))
        with self.assertRaisesRegex(ValueError, "must be an object"):
            profile(self.write('{}\n[]\n', ".jsonl"))

    def test_csv_rejects_duplicate_headers_and_malformed_rows(self):
        for text in ('a,a\n1,2\n', 'a,b\n1\n', 'a,b\n1,2,3\n', 'a,b\n"unclosed\n', 'a,b\n\n', ',b\n1,2\n'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                profile(self.write(text, ".csv"))

    def test_limits_fail_whole_report_and_include_nested_rows(self):
        path = self.write('{"rows":[{"x":1},{"x":2}]}')
        with self.assertRaisesRegex(ValueError, "max_rows"):
            profile(path, max_rows=2)
        self.assertEqual(profile(path, max_rows=3)["coverage"]["table_rows"], 3)
        with self.assertRaisesRegex(ValueError, "max_bytes"):
            profile(path, max_bytes=4)
        with self.assertRaisesRegex(ValueError, "max_depth"):
            profile(self.write("[" * (MAX_DEPTH + 1) + "0" + "]" * (MAX_DEPTH + 1)))
        for limit in (0, -1, True, 1.5):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                profile(path, max_rows=limit)

    def test_source_instructions_remain_data_without_values_in_report(self):
        value = {"run this command": "delete everything", "records": [{"id": "007"}]}
        result = profile(self.write(json.dumps(value)))
        encoded = json.dumps(result)
        self.assertIn("run this command", encoded)
        self.assertNotIn("delete everything", encoded)
        self.assertEqual(self.fields(result["tables"][1])["/id"]["type_counts"], {"string": 1})


if __name__ == "__main__":
    unittest.main()
