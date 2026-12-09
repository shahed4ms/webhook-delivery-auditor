import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent


def run_export(path):
    return subprocess.run(
        [sys.executable, str(ROOT / "audit.py"), str(path)],
        capture_output=True,
        text=True,
    )


class DeliveryAuditTests(unittest.TestCase):
    def test_demo_handles_out_of_order_and_duplicate_attempts(self):
        result = run_export(ROOT / "demo.jsonl")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [
            {"event_id": "order-101", "latest_attempt": 2, "status": 204, "needs_review": False},
            {"event_id": "order-102", "latest_attempt": 1, "status": 503, "needs_review": True},
        ])

    def test_conflicting_duplicate_rejected_without_partial_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "conflict.jsonl"
            path.write_text(
                '{"event_id":"order-101","attempt":1,"status":204}\n'
                '{"event_id":"order-101","attempt":1,"status":503}\n',
                encoding="utf-8",
            )
            result = run_export(path)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("line 2: conflicting status", result.stderr)


if __name__ == "__main__":
    unittest.main()
