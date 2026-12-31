"""Confirm optional name review has no effect on screening."""
import json
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(find_spec("followthemoney") and find_spec("nomenklatura"),
                     "requires requirements-review.txt")
class ReviewCli(unittest.TestCase):
    def test_screening_unchanged(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            cmd = [sys.executable, str(ROOT/"engine/screen_public_data.py"),
                   "--input", str(ROOT/"examples/sample_a_municipal_procurement.csv"),
                   "--subject", "Example", "--outdir", d]
            def run(*flags):
                subprocess.run([*cmd, *flags], check=True, capture_output=True)
                summary = json.loads((folder/"example_summary.json").read_text())
                summary.pop("generated_at")
                return summary

            review = folder/"example_organization_review.json"
            original = run()
            self.assertFalse(review.exists())
            self.assertEqual(original, run("--review-organizations"))
            data = json.loads(review.read_text())
            self.assertEqual(len(data["records"]), original["counts"]["total_rows"])
            self.assertEqual(len(data["labels"]), original["counts"]["distinct_entities"])
