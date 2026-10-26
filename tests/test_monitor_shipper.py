import importlib.util
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("monitor_shipper", Path(__file__).resolve().parents[1] / "deploy" / "monitoring" / "shipper.py")
shipper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shipper)


class ShipperTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.log = self.root / "http.jsonl"
        self.db = shipper.open_state(self.root / "state.sqlite")
        self.raw = dict(timestamp=1792836000.123, challenge_id=9, ip="203.0.113.1", kind="http", method="GET", path="/admin?token=SECRET", status=404, duration_seconds=0.5, cookie="SECRET", authorization="SECRET", body="SECRET")

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def write(self, raw=None, mode="a"):
        with self.log.open(mode, encoding="utf-8") as f:
            f.write(json.dumps(raw or self.raw) + "\n")

    def count(self):
        return self.db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]

    def collect(self):
        shipper.collect(self.db, str(self.root / "*.jsonl*"))

    def test_checkpoint_restart_rotation_and_whitelist(self):
        self.write()
        self.collect()
        self.db.close()
        self.db = shipper.open_state(self.root / "state.sqlite")
        self.collect()
        self.assertEqual(self.count(), 1)
        event = json.loads(self.db.execute("SELECT event FROM outbox").fetchone()[0])
        self.assertEqual(event["path"], "/admin")
        self.assertEqual(event["duration_ms"], 500)
        self.assertNotIn("SECRET", json.dumps(event))
        self.log.rename(self.root / "http.jsonl.1")
        self.write()
        self.collect()
        self.assertEqual(self.count(), 2)

    def test_partial_and_invalid_lines_do_not_lose_next_event(self):
        self.log.write_text('{"unfinished":', encoding="utf-8")
        self.collect()
        self.assertEqual(self.count(), 0)
        with self.log.open("a", encoding="utf-8") as f:
            f.write("broken}\n")
        self.write()
        self.collect()
        self.assertEqual(self.count(), 1)

    def test_failed_delivery_preserves_event_id_and_success_acknowledges(self):
        self.write()
        self.collect()
        original = self.db.execute("SELECT event FROM outbox").fetchone()[0]
        with patch.object(shipper.urllib.request, "build_opener") as build:
            build.return_value.open.side_effect = urllib.error.HTTPError("https://collector", 503, "Unavailable", {}, None)
            self.assertFalse(shipper.deliver(self.db, "https://collector", "server-a", "x" * 64))
        self.assertEqual(self.count(), 1)
        self.assertEqual(self.db.execute("SELECT event FROM outbox").fetchone()[0], original)
        with patch.object(shipper.urllib.request, "build_opener") as build:
            response = build.return_value.open.return_value.__enter__.return_value
            response.status = 200
            response.read.return_value = b'{"success": true}'
            self.assertTrue(shipper.deliver(self.db, "https://collector", "server-a", "x" * 64))
        self.assertEqual(self.count(), 0)

    def test_queue_limit_leaves_unread_source_for_later(self):
        self.write()
        self.write()
        shipper.collect(self.db, str(self.log), max_pending=1)
        self.assertEqual(self.count(), 1)
        self.db.execute("DELETE FROM outbox")
        self.db.commit()
        self.collect()
        self.assertEqual(self.count(), 1)


if __name__ == "__main__":
    unittest.main()
