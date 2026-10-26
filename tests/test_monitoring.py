"""Integration checks against the actual CTFd image; no external DB required.

Run using the Docker command in docs/MONITORING.md.
"""
import datetime as dt
import io
import json
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

os.environ["TECART_MONITOR_SERVERS"] = json.dumps({"server-a": "a" * 64, "server-b": "b" * 64})

from CTFd import create_app
from CTFd.cache import cache
from CTFd.models import Challenges, Flags, Solves, Submissions, Teams, UserTokens, Users, db
from CTFd.plugins.tecart_capture import TecartCapture, TecartChallenge, load
from CTFd.plugins.tecart_capture.monitoring import ChallengeActivity, IPObservation, MonitorServer, candidates_for
from CTFd.utils import set_config


class MonitoringTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app("CTFd.config.TestingConfig")
        cls.app.config["UPLOAD_FOLDER"] = tempfile.mkdtemp(prefix="tecart-monitor-tests-")
        with cls.app.app_context():
            load(cls.app)

    def setUp(self):
        self.context = self.app.app_context()
        self.context.push()
        # SQLite cannot order CTFd's cyclic users/teams foreign keys for DROP.
        db.session.execute("PRAGMA foreign_keys=OFF")
        db.session.commit()
        db.drop_all()
        db.create_all()
        db.session.execute("PRAGMA foreign_keys=ON")
        db.session.commit()
        cache.clear()
        for key, value in {"setup": True, "ctf_name": "Monitoring test", "user_mode": "teams", "challenge_visibility": "private", "account_visibility": "public", "score_visibility": "public", "registration_visibility": "public", "verify_emails": False, "start": None, "end": None, "max_tries": 0}.items():
            set_config(key, value)
        self.admin = Users(name="admin", email="admin@example.test", password="test-password", type="admin")
        self.team = Teams(name="Team Alpha")
        self.team2 = Teams(name="Team Beta")
        db.session.add_all([self.admin, self.team, self.team2])
        db.session.flush()
        self.user = Users(name="alice", email="alice@example.test", password="test-password", team_id=self.team.id)
        self.peer = Users(name="bob", email="bob@example.test", password="test-password", team_id=self.team.id)
        self.other = Users(name="carol", email="carol@example.test", password="test-password", team_id=self.team2.id)
        self.challenge = TecartChallenge(name="Web demo", category="Web", type="tecart", value=100, state="visible", description="Demo", logic="any")
        self.standard = Challenges(name="Standard", category="Misc", type="standard", value=100, state="visible", description="Demo", logic="any")
        db.session.add_all([self.user, self.peer, self.other, self.challenge, self.standard])
        db.session.flush()
        db.session.add_all([Flags(challenge_id=self.challenge.id, type="static", content="tecart{right}"), Flags(challenge_id=self.standard.id, type="static", content="tecart{standard}")])
        self.token = "ctfd_" + "c" * 64
        db.session.add(UserTokens(user_id=self.user.id, value=self.token, expiration=dt.datetime.utcnow() + dt.timedelta(days=1)))
        db.session.commit()
        # Requests may close/expire the ORM session. Keep fixture IDs as values.
        for name in ("admin", "team", "team2", "user", "peer", "other", "challenge", "standard"):
            obj = getattr(self, name)
            setattr(self, name, SimpleNamespace(id=obj.id, name=obj.name))
        self.admin_client = self.client(self.admin)
        self.user_client = self.client(self.user)

    def tearDown(self):
        db.session.remove()
        self.context.pop()

    def client(self, user=None):
        client = self.app.test_client()
        if user:
            with client.session_transaction() as session:
                session["id"] = user.id
                session["nonce"] = "test-nonce"
        return client

    def submit(self, client=None, challenge=None, flag="tecart{wrong}", multipart=None):
        client = client or self.user_client
        payload = {"challenge_id": (challenge or self.challenge).id, "submission": flag}
        include_proof = multipart if multipart is not None else challenge is None or challenge.id == self.challenge.id
        ip = "192.168.1.20" if multipart is True else "203.0.113.10"
        if include_proof:
            payload.update(nonce="test-nonce", ai_source="https://chatgpt.com/share/test", solver_file=(io.BytesIO(b"print('solver')\n"), "solve.py"))
            return client.post("/api/v1/challenges/attempt", data=payload, headers={"CSRF-Token": "test-nonce", "X-Forwarded-For": "1.2.3.4"}, environ_overrides={"REMOTE_ADDR": ip})
        return client.post("/api/v1/challenges/attempt", json=payload, headers={"CSRF-Token": "test-nonce"}, environ_overrides={"REMOTE_ADDR": "203.0.113.10"})

    def event(self, id="event-1", **changes):
        event = dict(event_id=id, timestamp=dt.datetime.now(dt.timezone.utc).isoformat(), challenge_id=self.challenge.id, ip="203.0.113.10", kind="http", method="GET", path="/admin?token=secret", status=404, user_agent="curl", duration_ms=12, bytes_received=100, bytes_sent=50)
        event.update(changes)
        return event

    def ingest(self, events, server="server-a", key=None, **extra):
        return self.app.test_client().post("/tecart-monitor/ingest", json=dict(events=events, **extra), headers={"X-Tecart-Server": server, "X-Tecart-Key": key if key is not None else ("a" if server == "server-a" else "b") * 64})

    def test_submission_metadata_identity_attachment_csv_and_views(self):
        response = self.submit(multipart=True)
        self.assertEqual(response.status_code, 200, response.get_data(as_text=True))
        capture = TecartCapture.query.one()
        submission = Submissions.query.one()
        self.assertEqual(capture.submission_id, submission.id)
        self.assertEqual(capture.user_id, self.user.id)
        self.assertEqual(capture.team_id, self.team.id)
        self.assertEqual(submission.ip, "192.168.1.20")
        self.assertEqual(capture.ip, "192.168.1.20")
        self.assertEqual(IPObservation.query.one().ip, "192.168.1.20")
        capture_id = capture.id
        page = self.admin_client.get("/admin/tecart/captures?q=Team+Alpha")
        self.assertEqual(page.status_code, 200)
        for value in ("alice", "Team Alpha", "192.168.1.20", "tecart{wrong}", "solve.py", "https://chatgpt.com/share/test"):
            self.assertIn(value, page.get_data(as_text=True))
        csv = self.admin_client.get("/admin/tecart/captures.csv?outcome=incorrect").get_data(as_text=True)
        self.assertIn('"user_name"', csv)
        self.assertIn('"192.168.1.20"', csv)
        from CTFd.plugins.tecart_capture import _download_url
        with self.app.test_request_context():
            download = _download_url(TecartCapture.query.get(capture_id))
        self.assertEqual(self.admin_client.get(download).data, b"print('solver')\n")
        self.assertEqual(self.app.test_client().get(download).status_code, 403)
        self.assertEqual(self.client(self.other).get(download).status_code, 403)
        self.assertEqual(self.user_client.get(download).status_code, 200)
        self.assertIn(self.client(self.other).get("/admin/tecart/captures").status_code, (302, 403))

    def test_standard_submissions_are_visible_without_capture(self):
        response = self.submit(challenge=self.standard)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(TecartCapture.query.count(), 0)
        self.assertIn("Standard", self.admin_client.get("/admin/tecart/captures").get_data(as_text=True))

    def test_native_correct_submissions_handles_legacy_team_solve_without_user(self):
        # db/seed.sql contains team solves whose user_id is NULL. Core used to
        # build admin.users_detail(user_id=None), raising a BuildError (500).
        legacy = Solves(challenge_id=self.standard.id, team_id=self.team.id,
                        user_id=None, provided="TecFest26{legacy-team-flag}", ip="198.51.100.10")
        db.session.add(legacy)
        db.session.commit()
        for path in ("/admin/submissions/correct", "/admin/submissions"):
            response = self.admin_client.get(path)
            self.assertEqual(response.status_code, 200)
            html = response.get_data(as_text=True)
            for text in ("TecFest26{legacy-team-flag}", "Team Alpha", "198.51.100.10", "Tidak tercatat (data lama)"):
                self.assertIn(text, html)
            self.assertNotIn("/admin/users/None", html)
        self.assertIsNone(Solves.query.one().user_id)

    def test_native_submissions_show_identity_ip_flags_evidence_and_keep_core_controls(self):
        self.submit(flag="tecart{wrong}")
        self.submit(flag="tecart{right}")
        for outcome, expected, excluded, action_id in (
            ("correct", "tecart{right}", "tecart{wrong}", "incorrect-flags-button"),
            ("incorrect", "tecart{wrong}", "tecart{right}", "correct-flags-button"),
        ):
            response = self.admin_client.get("/admin/submissions/" + outcome)
            self.assertEqual(response.status_code, 200)
            html = response.get_data(as_text=True)
            for text in (expected, "alice", "Team Alpha", "203.0.113.10", "IP submit", "solve.py", "https://chatgpt.com/share/test"):
                self.assertIn(text, html)
            self.assertNotIn(excluded, html)
            for control in (action_id, "submission-delete-button", "show-full-flags-button"):
                self.assertIn('id="' + control + '"', html)
            self.assertIn("data-submission-id=", html)
            self.assertIn('class="flag"', html)

    def test_native_submissions_search_pagination_and_full_flag(self):
        self.submit(flag="tecart{find-me}")
        self.submit(client=self.client(self.other), flag="tecart{other-team}")
        html = self.admin_client.get("/admin/submissions/incorrect?field=provided&q=find-me&full=true").get_data(as_text=True)
        self.assertIn("tecart{find-me}", html)
        self.assertNotIn("tecart{other-team}", html)
        self.assertIn('id="show-short-flags-button"', html)
        for _ in range(51):
            db.session.execute(Submissions.__table__.insert().values(challenge_id=self.standard.id,
                user_id=self.user.id, team_id=self.team.id, type="incorrect", provided="page-flag", ip="198.51.100.20"))
        db.session.commit()
        html = self.admin_client.get("/admin/submissions/incorrect?field=ip&q=198.51.100.20&full=true").get_data(as_text=True)
        self.assertNotIn("tecart{find-me}", html)
        self.assertIn("198.51.100.20", html)
        self.assertIn("page=2", html)
        self.assertIn("q=198.51.100.20", html)
        # Native search remains compatible with the evidence columns.
        response = self.admin_client.get("/admin/submissions/incorrect?field=provided&q=page-flag&page=2")
        self.assertEqual(response.status_code, 200)
        self.assertIn("page-flag", response.get_data(as_text=True))

    def test_native_submissions_handles_null_flag_and_date(self):
        self.submit(challenge=self.standard)
        row_id = Submissions.query.one().id
        db.session.execute(Submissions.__table__.update().where(Submissions.id == row_id).values(provided=None, date=None))
        db.session.commit()
        for suffix in ("", "?full=true"):
            response = self.admin_client.get("/admin/submissions/incorrect" + suffix)
            self.assertEqual(response.status_code, 200)
            self.assertIn("Tidak tercatat", response.get_data(as_text=True))
        self.assertEqual(self.admin_client.get("/admin/tecart/captures").status_code, 200)

    def test_native_submissions_in_individual_mode_and_without_evidence_table(self):
        set_config("user_mode", "users")
        self.submit(challenge=self.standard)
        # Optional capture storage must not take down the core submissions page.
        TecartCapture.__table__.drop(db.engine)
        with self.assertLogs(self.app.logger, level="ERROR"):
            response = self.admin_client.get("/admin/submissions/incorrect")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        for text in ("alice", "tecart{wrong}", "203.0.113.10"):
            self.assertIn(text, html)

    def test_final_web_requires_ai_link_and_nonempty_solver_before_awarding_points(self):
        response = self.submit(flag="tecart{right}", multipart=False)
        self.assertEqual(response.json["data"]["status"], "incorrect")
        self.assertIn("wajib diisi", response.json["data"]["message"])
        self.assertEqual(Submissions.query.filter_by(type="correct").count(), 0)
        for ai, file_content, message in (
            ("   ", b"solver", "AI Source"),
            ("https://chatgpt.com/share/test", None, "File Solver/Script"),
            ("https://chatgpt.com/share/test", b"", "0 bytes"),
        ):
            payload = {
                "challenge_id": self.challenge.id, "submission": "tecart{right}",
                "ai_source": ai, "nonce": "test-nonce",
            }
            if file_content is not None:
                payload["solver_file"] = (io.BytesIO(file_content), "solve.py")
            response = self.user_client.post("/api/v1/challenges/attempt", data=payload,
                headers={"CSRF-Token": "test-nonce"}, environ_overrides={"REMOTE_ADDR": "203.0.113.10"})
            self.assertEqual(response.status_code, 200, response.get_data(as_text=True))
            self.assertEqual(response.json["data"]["status"], "incorrect")
            self.assertIn(message, response.json["data"]["message"])
        self.assertEqual(Submissions.query.filter_by(type="correct").count(), 0)
        self.assertEqual(IPObservation.query.filter_by(action="submission").count(), 4)
        page = self.admin_client.get("/admin/tecart/captures?state=incomplete").get_data(as_text=True)
        self.assertIn("tecart{right}", page)
        self.assertIn("Team Alpha", page)
        self.assertEqual(self.submit(flag="tecart{right}").json["data"]["status"], "correct")
        self.assertEqual(Submissions.query.filter_by(type="correct").count(), 1)

    def test_valid_api_token_submission_records_identity_and_standard_flag(self):
        response = self.app.test_client().post("/api/v1/challenges/attempt", json={
            "challenge_id": self.standard.id, "submission": "tecart{standard}",
        }, headers={"Authorization": "Token " + self.token},
            environ_overrides={"REMOTE_ADDR": "203.0.113.25"})
        self.assertEqual(response.json["data"]["status"], "correct")
        submission = Submissions.query.one()
        event = IPObservation.query.one()
        self.assertEqual((event.user_id, event.team_id, event.ip, event.submission_id),
                         (self.user.id, self.team.id, "203.0.113.25", submission.id))

    def test_platform_activity_links_exact_user_team_challenge_and_flag(self):
        detail = self.user_client.get("/api/v1/challenges/%s?token=PRIVATE_QUERY" % self.challenge.id,
                                      environ_overrides={"REMOTE_ADDR": "203.0.113.10"})
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(self.submit().status_code, 200)
        events = IPObservation.query.order_by(IPObservation.id).all()
        self.assertEqual([e.action for e in events], ["challenge_view", "submission"])
        self.assertEqual(events[0].challenge_id, self.challenge.id)
        self.assertEqual(events[1].submission_id, Submissions.query.one().id)
        self.assertEqual(events[1].team_id, self.team.id)
        page = self.admin_client.get("/admin/tecart/platform?user_id=%s" % self.user.id)
        self.assertEqual(page.status_code, 200)
        html = page.get_data(as_text=True)
        for text in ("alice", "Team Alpha", "Web demo", "tecart{wrong}", "203.0.113.10"):
            self.assertIn(text, html)
        self.assertNotIn("PRIVATE_QUERY", html)
        self.assertNotIn("tecart{wrong}", self.admin_client.get("/admin/tecart/platform?team_id=%s" % self.team2.id).get_data(as_text=True))

    def test_login_and_download_activity_capture_only_authenticated_participants(self):
        client = self.app.test_client()
        with client.session_transaction() as session:
            session["nonce"] = "test-nonce"
        response = client.post("/login", data={"name": "alice", "password": "test-password", "nonce": "test-nonce"},
                               environ_overrides={"REMOTE_ADDR": "203.0.113.20"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(IPObservation.query.one().action, "login")
        self.assertEqual(IPObservation.query.one().user_id, self.user.id)
        self.submit(multipart=True)
        from CTFd.plugins.tecart_capture import _download_url
        with self.app.test_request_context():
            download = _download_url(TecartCapture.query.one())
        # Solver downloads use the plugin route rather than CTFd /files/.
        self.assertEqual(self.user_client.get(download).status_code, 200)
        self.assertEqual(IPObservation.query.order_by(IPObservation.id.desc()).first().action, "download")

    def test_monitoring_is_admin_only_and_has_no_account_control_routes(self):
        for path in ("/admin/submissions", "/admin/submissions/correct", "/admin/submissions/incorrect", "/admin/tecart/captures", "/admin/tecart/captures.csv", "/admin/tecart/platform", "/admin/tecart/activity"):
            for client in (self.user_client, self.app.test_client()):
                self.assertIn(client.get(path).status_code, (302, 403))
        paths = {r.rule for r in self.app.url_map.iter_rules()}
        self.assertNotIn("/admin/tecart/accounts/<int:user_id>/action", paths)
        self.assertNotIn("/admin/tecart/accounts", paths)
        self.assertEqual(self.submit(flag="tecart{right}").json["data"]["status"], "correct")
        self.assertFalse(Users.query.get(self.user.id).banned)

    def test_already_solved_attempt_does_not_reuse_a_previous_submission(self):
        self.assertEqual(self.submit(flag="tecart{right}").json["data"]["status"], "correct")
        self.assertEqual(self.submit().json["data"]["status"], "already_solved")
        self.assertEqual(Submissions.query.count(), 1)
        self.assertEqual(TecartCapture.query.count(), 1)
        events = IPObservation.query.order_by(IPObservation.id).all()
        self.assertIsNotNone(events[0].submission_id)
        self.assertIsNone(events[1].submission_id)

    def test_filters_csv_escaping_and_pagination_keep_ip(self):
        self.submit(flag="=1+1")
        self.submit(client=self.client(self.other), flag="tecart{other}")
        response = self.admin_client.get("/admin/tecart/captures.csv?team_id=%s" % self.team.id)
        self.assertIn("'=1+1", response.get_data(as_text=True))
        self.assertNotIn("tecart{other}", response.get_data(as_text=True))
        for index in range(50):
            db.session.add(IPObservation(user_id=self.user.id, team_id=self.team.id, ip="203.0.113.10", action="login"))
        db.session.commit()
        html = self.admin_client.get("/admin/tecart/platform?ip=203.0.113.10").get_data(as_text=True)
        self.assertIn("page=2", html)
        self.assertIn("ip=203.0.113.10", html)
        self.assertEqual(self.admin_client.get("/admin/tecart/platform?since=invalid").status_code, 400)
        self.assertEqual(self.admin_client.get("/admin/tecart/activity?until=invalid").status_code, 400)

    def test_sensor_auth_validation_retry_deduplication_and_heartbeat(self):
        self.assertEqual(self.ingest([], key="bad").status_code, 401)
        self.assertEqual(self.ingest([self.event(challenge_id=99999)]).status_code, 400)
        self.assertEqual(self.ingest([self.event(duration_ms=float("nan"))]).status_code, 400)
        self.assertEqual(self.ingest([self.event(timestamp="2026-01-01T10:00:00")]).status_code, 400)
        self.assertEqual(self.ingest([self.event(), self.event()]).status_code, 200)
        self.assertEqual(self.ingest([self.event()]).status_code, 200)
        self.assertEqual(ChallengeActivity.query.count(), 1)
        self.assertEqual(ChallengeActivity.query.one().path, "/admin")
        self.assertEqual(self.ingest([self.event()], server="server-b").status_code, 200)
        self.assertEqual(ChallengeActivity.query.count(), 2)
        self.assertEqual(self.ingest([], pending=123).status_code, 200)
        self.assertEqual(MonitorServer.query.get("server-a").pending, 123)

    def test_ip_matching_lists_all_candidates_and_excludes_old_observations(self):
        now = dt.datetime.utcnow()
        db.session.add_all([
            IPObservation(user_id=self.user.id, team_id=self.team.id, ip="203.0.113.10", action="login", date=now),
            IPObservation(user_id=self.other.id, team_id=self.team2.id, ip="203.0.113.10", action="login", date=now),
            IPObservation(user_id=self.peer.id, team_id=self.team.id, ip="203.0.113.10", action="login", date=now-dt.timedelta(hours=2)),
        ])
        db.session.commit()
        self.ingest([self.event(), self.event(id="unknown", ip="203.0.113.99")])
        events = ChallengeActivity.query.order_by(ChallengeActivity.id).all()
        matched = candidates_for(events)
        self.assertEqual({m["user"].id for m in matched[events[0].id]}, {self.user.id, self.other.id})
        self.assertEqual(matched[events[1].id], [])
        page = self.admin_client.get("/admin/tecart/activity")
        self.assertEqual(page.status_code, 200, page.get_data(as_text=True))
        self.assertIn("Team Beta", page.get_data(as_text=True))
        self.assertEqual(self.admin_client.get("/admin/tecart/platform").status_code, 200)

    def test_monitoring_failure_does_not_change_submission_outcome(self):
        original_add = db.session.add
        def fail_observation(obj, *args, **kwargs):
            if isinstance(obj, IPObservation):
                raise RuntimeError("simulated monitoring failure")
            return original_add(obj, *args, **kwargs)
        with patch.object(db.session, "add", side_effect=fail_observation):
            response = self.submit(flag="tecart{right}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Submissions.query.one().type, "correct")

    def test_retention_requires_ctf_end_and_preserves_submissions(self):
        self.submit()
        self.ingest([self.event()])
        runner = self.app.test_cli_runner()
        self.assertEqual(runner.invoke(args=["tecart-monitor-cleanup"]).exit_code, 0)
        self.assertEqual(ChallengeActivity.query.count(), 1)
        set_config("end", int((dt.datetime.utcnow()-dt.timedelta(days=31)).timestamp()))
        result = runner.invoke(args=["tecart-monitor-cleanup"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(ChallengeActivity.query.count(), 0)
        self.assertEqual(IPObservation.query.count(), 0)
        self.assertEqual(Submissions.query.count(), 1)



if __name__ == "__main__":
    unittest.main()
