import hashlib
import socket
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from review_organizations import analyze, main


@unittest.skipUnless(find_spec("followthemoney") and find_spec("nomenklatura"),
                     "requires requirements-review.txt")
class TestReview(unittest.TestCase):
    def setUp(self):
        for method in (patch.object(socket.socket, "connect"), patch("socket.getaddrinfo")):
            method.start().side_effect = AssertionError("offline only")
            self.addCleanup(method.stop)

    def test_name_lead_preserves_records(self):
        raw = (b"record_id,vendor_name,notes\n001,Blue Heron Plumbing Inc,omitted\n"
               b"002,Blue Heron Plumbing Incorporated,omitted\n"
               b"003,Blue Heron Plumbing Inc,omitted\n004,Fern Orchard Market,omitted\n")
        report = analyze(raw)
        self.assertEqual(report["source_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual([r["record_id"] for r in report["records"]], ["001","002","003","004"])
        self.assertNotIn("omitted", str(report))
        self.assertEqual(len(report["labels"]), 3)
        self.assertEqual(len(report["review_only"]), 1)
        self.assertEqual(report["review_only"][0]["labels"],
                         [r["label_id"] for r in report["records"][:2]])
        self.assertEqual(report["records"][0]["label_id"], report["records"][2]["label_id"])

    def test_bad_input(self):
        for rows in ("", "1,A\n1,B", "1,", "1,A,B", "1", ",A",
                     "\n".join(f"{i},Org {i}" for i in range(201))):
            with self.assertRaises(ValueError):
                analyze(("record_id,vendor_name\n"+rows).encode())

    def test_custom_headers(self):
        r = analyze(b"id,provider\nP1,Clinic\n", "provider", "id")
        self.assertEqual(r["records"][0]["record_id"], "P1")
        self.assertFalse(r["review_only"])

    def test_exclusive_output(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = Path(d)/"source.csv", Path(d)/"review.json"
            src.write_text("record_id,vendor_name\n1,Clinic\n")
            with patch.object(sys, "argv", ["review", "--input", str(src), "--out", str(out)]):
                main()
                before = out.read_bytes()
                with patch("sys.stderr"), self.assertRaises(SystemExit):
                    main()
                self.assertEqual(before, out.read_bytes())


if __name__ == "__main__":
    unittest.main()
