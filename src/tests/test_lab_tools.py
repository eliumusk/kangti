"""Adapter helpers keep strict arguments and result discovery; no legacy facade."""
from pathlib import Path
import tempfile
import unittest
from lab.tools.registry import ToolRegistry
from lab.tools.science import _arguments, _find_result


class ToolTests(unittest.TestCase):
    def test_registry_rejects_duplicate_and_unknown_tool(self):
        registry = ToolRegistry()
        tool = type('Tool', (), {'name': 'example', 'description': 'test'})()
        registry.register(tool)
        with self.assertRaises(ValueError):
            registry.register(tool)
        with self.assertRaises(KeyError):
            registry.get('missing')

    def test_science_arguments_reject_unknown_fields_and_ambiguous_design(self):
        with self.assertRaises(ValueError):
            _arguments('design', {'sequence': 'ACDE', 'input': 'batch.json'})
        with self.assertRaises(ValueError):
            _arguments('sample', {'positions': 'all', 'unknown': 1})
        self.assertEqual(_arguments('predict', {'sequence': ['ACDE', 'ACDF']}),
                         ['--sequence', 'ACDE', '--sequence', 'ACDF'])

    def test_resumable_result_uses_latest_finished_attempt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i in [1, 2]:
                (root / f'attempt-{i:02d}').mkdir()
                (root / f'attempt-{i:02d}/result.json').write_text('{}')
            self.assertEqual(_find_result(root), root / 'attempt-02/result.json')
