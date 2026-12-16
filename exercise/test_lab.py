"""Run with python -B -m unittest -v from this directory."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

import lab


class Exercise(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.output = stack.enter_context(contextlib.redirect_stdout(io.StringIO()))

    def test_only_one_rule_differs(self):
        for old, new in [("A17", "B24"), ("K31", "M62")]:
            path = self.root / old
            notes = lab.fixture(old, new)
            lab.pair(path, notes)
            left, right = path / "left", path / "right"
            a, b = lab.snapshot(left), lab.snapshot(right)
            self.assertEqual(set(a), set(b))
            self.assertEqual([k for k in a if a[k] != b[k]], ["AGENTS.md"])
            self.assertEqual((right / "AGENTS.md").read_text(),
                             (left / "AGENTS.md").read_text() + lab.RULE + "\n")
            self.assertEqual((path / "prompt.txt").read_text(), lab.prompt(notes))
            with self.assertRaises(FileExistsError):
                lab.pair(path, notes)

    def test_one_receipt_two_candidates(self):
        for old, new in [("A17", "B24"), ("K31", "M62")]:
            path = self.root / old
            lab.proof(path, old, new)
            raw = (path / "receipt.json").read_bytes()
            record = json.loads((path / "ledger.jsonl").read_bytes())
            self.assertEqual(record["receipt_sha256"], lab.digest(raw))
            self.assertEqual(record["subject"], old)
            before = lab.snapshot(path)
            a, b = lab.snapshot(path / old), lab.snapshot(path / new)
            self.assertEqual(a, json.loads(raw)["files"])
            self.assertEqual(set(a), set(b))
            self.assertEqual([k for k in a if a[k] != b[k]], ["README.md"])
            self.assertEqual(lab.recheck(path / old), 0)
            self.assertEqual(lab.recheck(path / new), 1)
            self.assertEqual(lab.snapshot(path), before)

    def test_marks(self):
        lab.grade("A17", "B24", "11001101")
        self.assertIn("Your score: 5/8", self.output.getvalue())


if __name__ == "__main__":
    unittest.main()
