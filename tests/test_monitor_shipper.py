import importlib.util
import http.client
import io
import json
import os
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
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.log = self.root / "http.jsonl"
        self.state = self.root / "state"
        self.raw = dict(timestamp=1792836000.123, challenge_id=9, ip="203.0.113.1", kind="http", method="GET", path="/admin?token=SECRET", status=404, duration_seconds=0.5, cookie="SECRET", authorization="SECRET", body="SECRET")
        self.sent = []
        self.build = patch.object(shipper.urllib.request, "build_opener").start()
        self.addCleanup(patch.stopall)
        self.build.return_value.open.side_effect = self.transport

    def transport(self, request, timeout):
        self.sent.append(json.loads(request.data)["events"])
        response = io.BytesIO(b"")
        response.status = 200
        return response

    def write(self, raw=None):
        with self.log.open("a", encoding="utf-8") as f:
            f.write(json.dumps(raw if raw is not None else self.raw) + "\n")

    def ship(self):
        shipper.ship(str(self.root / "*.jsonl*"), self.state, "https://collector", "server-a", "x" * 64)

    @staticmethod
    def error(code):
        return urllib.error.HTTPError("https://collector", code, "Rejected", {}, io.BytesIO(b""))

    def test_checkpoint_restart_and_whitelist(self):
        self.write()
        self.ship()
        self.ship()
        self.assertEqual([len(batch) for batch in self.sent], [1, 0])
        event = self.sent[0][0]
        self.assertEqual(event["path"], "/admin")
        self.assertEqual(event["duration_ms"], 500)
        self.assertNotIn("SECRET", json.dumps(event))
        self.assertEqual(int(next(self.state.glob("*.offset")).read_text()), self.log.stat().st_size)
        request = self.build.return_value.open.call_args.args[0]
        self.assertEqual(request.get_header("X-tecart-key"), "x" * 64)

    def test_partial_invalid_and_non_object_lines_do_not_block_following_events(self):
        self.log.write_bytes(b'{"unfinished":')
        self.ship()
        self.assertFalse(list(self.state.glob("*.offset")))
        with self.log.open("ab") as f:
            f.write(b'broken SECRET}\nnull\n[]\n42\n"SECRET"\n')
        self.write(dict(self.raw, duration_seconds="SECRET"))
        self.write()
        with self.assertLogs(shipper.LOG, level="WARNING") as logs:
            self.ship()
        self.assertEqual(len(self.sent[-1]), 1)
        self.assertNotIn("SECRET", "".join(logs.output))
        self.ship()
        self.assertEqual(self.sent[-1], [])

    def test_failure_retries_same_event_ids_without_advancing_offset(self):
        self.write()
        original = []
        def offline(request, timeout):
            original.extend(json.loads(request.data)["events"])
            raise urllib.error.URLError("offline")
        self.build.return_value.open.side_effect = offline
        self.ship()
        self.assertFalse(list(self.state.glob("*.offset")))
        self.build.return_value.open.side_effect = self.transport
        self.ship()
        self.assertEqual(self.sent[-1], original)

    def test_crash_after_delivery_replays_identical_ids(self):
        self.write()
        with patch.object(Path, "replace", side_effect=OSError("simulated crash")):
            with self.assertRaises(OSError):
                self.ship()
        self.ship()
        self.assertEqual(self.sent[0], self.sent[1])
        self.ship()
        self.assertEqual(self.sent[-1], [])

    def test_rename_rotation_reads_old_tail_and_new_file_with_distinct_ids(self):
        self.write()
        self.ship()
        self.write(dict(self.raw, path="/old-tail"))
        self.log.rename(self.root / "http.jsonl.1")
        self.write(dict(self.raw, path="/new"))
        self.ship()
        events = [e for batch in self.sent for e in batch]
        self.assertEqual({e["path"] for e in events}, {"/admin", "/old-tail", "/new"})
        self.assertEqual(len({e["event_id"] for e in events}), 3)
        self.ship()
        self.assertEqual(self.sent[-1], [])
        self.assertEqual(len(list(self.state.glob("*.offset"))), 2)

    def test_batches_have_at_most_200_lines(self):
        for _ in range(401):
            self.write()
        self.ship()
        self.assertEqual([len(batch) for batch in self.sent], [200, 200, 1])
        self.assertEqual(len({e["event_id"] for batch in self.sent for e in batch}), 401)

    def test_http_400_skips_batch_and_all_other_errors_keep_offset(self):
        self.write()
        errors = [self.error(code) for code in (301, 401, 403, 404, 413, 429, 500, 503)]
        errors += [urllib.error.URLError("offline"), TimeoutError(), http.client.IncompleteRead(b"partial", 100)]
        for error in errors:
            with self.subTest(error=str(error)):
                self.build.return_value.open.side_effect = error
                self.ship()
                self.assertFalse(list(self.state.glob("*.offset")))
        self.build.return_value.open.side_effect = self.error(400)
        self.ship()
        self.assertEqual(int(next(self.state.glob("*.offset")).read_text()), self.log.stat().st_size)
        self.build.return_value.open.side_effect = self.transport
        self.ship()
        self.assertEqual(self.sent[-1], [])

    def test_any_2xx_acknowledges_without_a_response_body(self):
        for status in (200, 201, 202, 204):
            with self.subTest(status=status):
                self.write()
                response = io.BytesIO(b"")
                response.status = status
                self.build.return_value.open.side_effect = None
                self.build.return_value.open.return_value = response
                self.ship()
                self.assertEqual(int(next(self.state.glob("*.offset")).read_text()), self.log.stat().st_size)
        self.assertIsNone(shipper.NoRedirect().redirect_request(None, None, 302, "", {}, "https://elsewhere"))

    def test_once_cli_and_https_requirement(self):
        self.write()
        env = dict(TECART_MONITOR_URL="http://collector/ingest", TECART_MONITOR_SERVER="server-a",
                   TECART_MONITOR_KEY="x" * 64, TECART_MONITOR_LOG_GLOB=str(self.log), TECART_MONITOR_STATE=str(self.state))
        with patch.dict(os.environ, env, clear=True), patch("sys.argv", ["shipper.py", "--once"]), patch.object(shipper.time, "sleep") as sleep:
            with self.assertRaises(SystemExit), patch("sys.stderr", io.StringIO()):
                shipper.main()
            os.environ["TECART_MONITOR_ALLOW_HTTP"] = "true"
            shipper.main()
            sleep.assert_not_called()
        self.assertEqual(len(self.sent[0]), 1)


if __name__ == "__main__":
    unittest.main()
