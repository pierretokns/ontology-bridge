import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('bridge', ROOT / 'scripts/bridge.py')
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.model = json.loads((ROOT / 'examples/library.json').read_text())

    def test_example_and_determinism(self):
        bridge.validate(self.model)
        first = bridge.export(self.model)
        self.model['entities'].reverse()
        self.assertEqual(first, bridge.export(self.model))
        self.assertIn('bridge:cardinality "many-to-one"', first)
        self.assertIn('rdfs:domain <https://example.org/library/Copy>', first)
        self.assertIn('bridge:note', first)

    def test_duplicate_and_dangling_identity(self):
        self.model['entities'].append(copy.deepcopy(self.model['entities'][0]))
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            bridge.validate(self.model)
        self.setUp()
        self.model['relations'][0]['to'] = 'Unknown'
        with self.assertRaisesRegex(ValueError, 'target'):
            bridge.validate(self.model)

    def test_review_is_explicit(self):
        del self.model['entities'][0]['reviewed_by']
        with self.assertRaisesRegex(ValueError, 'reviewed_by'):
            bridge.validate(self.model)
        self.model['entities'][0]['status'] = 'proposed'
        bridge.validate(self.model)
        with self.assertRaisesRegex(ValueError, 'proposed'):
            bridge.export(self.model)
        self.assertIn('bridge:status "proposed"', bridge.export(self.model, True))

    def test_invalid_cardinality(self):
        self.model['relations'][0]['cardinality'] = 'usually-one'
        with self.assertRaisesRegex(ValueError, 'cardinality'):
            bridge.validate(self.model)

    def test_unknown_fields_rejected(self):
        self.model['entities'][0]['sameAs'] = 'Copy'
        with self.assertRaisesRegex(ValueError, 'unknown fields'):
            bridge.validate(self.model)

    def test_iri_injection_rejected(self):
        for value in ['https://example.org/> <urn:injected> ', 'file:///tmp/data', 'https://user:pass@example.org/', 'https://example.org/\n']:
            with self.subTest(value=value):
                self.model['namespace'] = value
                with self.assertRaises(ValueError):
                    bridge.validate(self.model)

    def test_literal_escaping(self):
        self.model['entities'][0]['label'] = 'A "quote"\nslash\\tab\t雪'
        output = bridge.export(self.model)
        self.assertIn('A \\"quote\\"\\nslash\\\\tab\\t雪', output)

    def test_cli_validation(self):
        result = subprocess.run([sys.executable, str(ROOT / 'scripts/bridge.py'), 'validate', str(ROOT / 'examples/library.json')], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('2 entities, 1 relations', result.stdout)

if __name__ == '__main__':
    unittest.main()
