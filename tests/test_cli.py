"""Verify branch-sync-log-summary through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('window reset',
          {'seconds': 60,
           'events': [{'at': 0, 'type': 'download'},
                      {'at': 1, 'type': 'download'},
                      {'at': 2, 'type': 'download'},
                      {'at': 3, 'type': 'download'},
                      {'at': 4, 'type': 'download'},
                      {'at': 5, 'type': 'download'},
                      {'at': 6, 'type': 'download'},
                      {'at': 7, 'type': 'download'},
                      {'at': 8, 'type': 'download'},
                      {'at': 9, 'type': 'download'},
                      {'at': 10, 'type': 'index'},
                      {'at': 11, 'type': 'index'},
                      {'at': 12, 'type': 'index'},
                      {'at': 13, 'type': 'index'},
                      {'at': 14, 'type': 'fail'},
                      {'at': 60, 'type': 'index'}]},
          [{'start': 0, 'end': 60, 'total': 15, 'types': {'download': 10, 'fail': 1, 'index': 4}},
           {'start': 60, 'end': 120, 'total': 1, 'types': {'index': 1}}],
          None),
         ('empty', {'seconds': 60, 'events': []}, [], None),
         ('unordered',
          {'seconds': 60,
           'events': [{'at': 60, 'type': 'index'},
                      {'at': 14, 'type': 'fail'},
                      {'at': 13, 'type': 'index'},
                      {'at': 12, 'type': 'index'},
                      {'at': 11, 'type': 'index'},
                      {'at': 10, 'type': 'index'},
                      {'at': 9, 'type': 'download'},
                      {'at': 8, 'type': 'download'},
                      {'at': 7, 'type': 'download'},
                      {'at': 6, 'type': 'download'},
                      {'at': 5, 'type': 'download'},
                      {'at': 4, 'type': 'download'},
                      {'at': 3, 'type': 'download'},
                      {'at': 2, 'type': 'download'},
                      {'at': 1, 'type': 'download'},
                      {'at': 0, 'type': 'download'}]},
          None,
          'ordered')]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["branch-sync-log-summary", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
