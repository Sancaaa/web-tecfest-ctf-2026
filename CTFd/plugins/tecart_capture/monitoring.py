"""Small, admin-only submission review and challenge access-log collector."""

import datetime as dt
import hmac
import ipaddress
import json
import math
import os
import re
from pathlib import Path

import click
from flask import Blueprint, abort, current_app, jsonify, render_template, request, url_for
from flask.cli import with_appcontext
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from CTFd.models import Challenges, Submissions, Teams, Users, db
from CTFd.plugins import bypass_csrf_protection, override_template, register_admin_plugin_menu_bar
from CTFd.utils import get_config
from CTFd.utils.decorators import admins_only
from CTFd.utils.user import get_current_user

bp = Blueprint("tecart_monitor", __name__, template_folder="templates")
PAGE_SIZE = 50
MAX_BATCH = 200
MAX_BODY = 512 * 1024


class IPObservation(db.Model):
    __tablename__ = "tecart_ip_observations"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id", ondelete="SET NULL"))
    ip = db.Column(db.String(46), nullable=False)
    action = db.Column(db.String(24), nullable=False)
    path = db.Column(db.String(1024))
    status = db.Column(db.Integer)
    challenge_id = db.Column(db.Integer, db.ForeignKey("challenges.id", ondelete="SET NULL"))
    submission_id = db.Column(db.Integer, db.ForeignKey("submissions.id", ondelete="SET NULL"))
    date = db.Column(db.DateTime, nullable=False, default=dt.datetime.utcnow)
    __table_args__ = (db.Index("ix_tecart_ip_time", "ip", "date"),)


class ChallengeActivity(db.Model):
    __tablename__ = "tecart_challenge_activity"
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.String(64), nullable=False)
    server_id = db.Column(db.String(64), nullable=False)
    challenge_id = db.Column(db.Integer, db.ForeignKey("challenges.id", ondelete="CASCADE"), nullable=False, index=True)
    date = db.Column(db.DateTime, nullable=False, index=True)
    ip = db.Column(db.String(46), nullable=False, index=True)
    kind = db.Column(db.String(8), nullable=False)
    method = db.Column(db.String(16))
    path = db.Column(db.String(1024))
    status = db.Column(db.Integer)
    user_agent = db.Column(db.String(512))
    duration_ms = db.Column(db.Float, nullable=False, default=0)
    bytes_received = db.Column(db.BigInteger, nullable=False, default=0)
    bytes_sent = db.Column(db.BigInteger, nullable=False, default=0)
    __table_args__ = (db.UniqueConstraint("server_id", "event_id", name="uq_tecart_server_event"),)


class MonitorServer(db.Model):
    __tablename__ = "tecart_monitor_servers"
    server_id = db.Column(db.String(64), primary_key=True)
    last_seen = db.Column(db.DateTime, nullable=False)
    pending = db.Column(db.Integer, nullable=False, default=0)


def client_ip():
    """Use the socket peer, or REMOTE_ADDR rewritten by explicitly configured ProxyFix.

    Unlike CTFd's legacy get_ip(), never independently trust X-Forwarded-For
    just because a request happens to originate from a private network.
    """
    try:
        return str(ipaddress.ip_address(request.remote_addr))
    except (ValueError, TypeError):
        return None


def page_number():
    return max(1, request.args.get("page", 1, type=int))


def page_links(pagination):
    args = request.args.to_dict()
    args.pop("page", None)
    return {
        "prev": url_for(request.endpoint, page=pagination.prev_num, **args) if pagination.has_prev else None,
        "next": url_for(request.endpoint, page=pagination.next_num, **args) if pagination.has_next else None,
    }


def submission_evidence(submissions):
    """Add optional evidence to the native admin listing, one query per page."""
    ids = [sub.id for sub in submissions]
    if not ids:
        return {}
    from . import TecartCapture, _download_url

    try:
        captures = TecartCapture.query.filter(TecartCapture.submission_id.in_(ids)).order_by(TecartCapture.id).all()
        return {
            capture.submission_id: {
                "capture": capture,
                "download_url": _download_url(capture) if capture.file_path else None,
            }
            for capture in captures
        }
    except SQLAlchemyError:
        # Evidence is optional; its storage must not take down native submissions.
        db.session.rollback()
        current_app.logger.exception("[tecart_monitor] bukti tambahan submission tidak tersedia")
        return {}


def observe_ip(response):
    action = None
    path = request.path.rstrip("/")
    if path == "/login" and request.method == "POST" and response.status_code in (302, 303):
        action = "login"
    elif path == "/api/v1/challenges/attempt" and request.method == "POST":
        action = "submission"
    elif re.fullmatch(r"/api/v1/challenges/\d+", path) and request.method == "GET":
        action = "challenge_view"
    elif (path.startswith("/files/") or path.startswith("/plugins/tecart_capture/solver/")) and request.method == "GET":
        action = "download"
    if not action:
        return response
    try:
        user = get_current_user()
        ip = client_ip()
        if user and user.type != "admin" and ip:
            # Link only a row actually inserted by this request. Rejected or
            # already-solved attempts must not point at an earlier flag.
            submission_ids = list(request.environ.get("tecart_submissions", {}).values())
            submission = Submissions.query.get(submission_ids[-1]) if submission_ids else None
            challenge_match = re.fullmatch(r"/api/v1/challenges/(\d+)", path)
            challenge_id = int(challenge_match.group(1)) if challenge_match and response.status_code < 400 else None
            db.session.add(IPObservation(
                user_id=user.id, team_id=user.team_id, ip=ip, action=action,
                # Solver URLs contain a signed token; store only their route.
                path=("/plugins/tecart_capture/solver/" + str(request.view_args["capture_id"]))
                     if path.startswith("/plugins/tecart_capture/solver/") else request.path[:1024],
                status=response.status_code,
                challenge_id=submission.challenge_id if submission else challenge_id,
                submission_id=submission.id if submission else None,
            ))
            db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception("[tecart_monitor] gagal mencatat IP")
    return response


@bp.route("/admin/tecart/platform")
@admins_only
def platform():
    query = db.session.query(IPObservation, Users, Teams, Challenges, Submissions).enable_eagerloads(False).join(
        Users, IPObservation.user_id == Users.id
    ).outerjoin(Teams, IPObservation.team_id == Teams.id).outerjoin(
        Challenges, IPObservation.challenge_id == Challenges.id
    ).outerjoin(Submissions, IPObservation.submission_id == Submissions.id)
    for key in ("ip", "action"):
        if request.args.get(key):
            query = query.filter(getattr(IPObservation, key) == request.args[key])
    for key in ("user_id", "team_id", "challenge_id"):
        value = request.args.get(key, type=int)
        if value is not None:
            query = query.filter(getattr(IPObservation, key) == value)
    needle = request.args.get("q", "").strip()
    if needle:
        like = "%" + needle + "%"
        query = query.filter(or_(Users.name.ilike(like), Teams.name.ilike(like),
                                 IPObservation.ip.ilike(like), Challenges.name.ilike(like),
                                 Submissions.provided.ilike(like)))
    query = filter_time(query, IPObservation.date)
    pagination = query.order_by(IPObservation.date.desc(), IPObservation.id.desc()).paginate(page=page_number(), per_page=PAGE_SIZE, error_out=False)
    return render_template("admin/tecart_platform.html", pagination=pagination, links=page_links(pagination))


def parse_timestamp(value):
    if isinstance(value, bool):
        raise ValueError("timestamp tidak valid")
    if isinstance(value, (int, float)):
        return dt.datetime.utcfromtimestamp(value)
    parsed = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp harus menyertakan zona waktu")
    return parsed.astimezone(dt.timezone.utc).replace(tzinfo=None)


def filter_time(query, column):
    for key in ("since", "until"):
        if request.args.get(key):
            try:
                date = parse_timestamp(request.args[key])
            except (ValueError, TypeError, OverflowError, OSError):
                abort(400, description="Waktu harus ISO 8601 beserta zona waktu, contoh 2026-10-26T10:00:00Z.")
            query = query.filter(column >= date if key == "since" else column <= date)
    return query


class RetryableEventError(ValueError):
    """Metadata that may become valid without editing the event."""


def normalize_event(raw):
    """Whitelist fields; bodies, query strings, cookies and tokens aren't stored."""
    if not isinstance(raw, dict):
        raise ValueError("event harus berupa objek")
    event_id = raw.get("event_id", "")
    if not isinstance(event_id, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", event_id):
        raise ValueError("event_id tidak valid")
    date = parse_timestamp(raw.get("timestamp"))
    if date > dt.datetime.utcnow() + dt.timedelta(minutes=5):
        raise RetryableEventError("timestamp lebih dari 5 menit di masa depan")
    ip = str(ipaddress.ip_address(raw.get("ip", "")))
    challenge_id = raw.get("challenge_id")
    if isinstance(challenge_id, bool) or not isinstance(challenge_id, int) or challenge_id <= 0:
        raise ValueError("challenge_id tidak valid")
    kind = raw.get("kind")
    if kind not in ("http", "tcp"):
        raise ValueError("kind harus http atau tcp")
    numbers = {}
    for name in ("bytes_received", "bytes_sent"):
        value = raw.get(name, 0)
        if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 2**63 - 1:
            raise ValueError(name + " tidak valid")
        numbers[name] = value
    duration = raw.get("duration_ms", 0)
    if isinstance(duration, bool) or not isinstance(duration, (float, int)) or not math.isfinite(duration) or not 0 <= duration <= 365 * 86400000:
        raise ValueError("duration_ms tidak valid")
    status = raw.get("status")
    if status is not None and (isinstance(status, bool) or not isinstance(status, int) or not 100 <= status <= 599):
        raise ValueError("status tidak valid")
    return dict(event_id=event_id, date=date, ip=ip, challenge_id=challenge_id, kind=kind,
                method=str(raw.get("method", ""))[:16] if kind == "http" else None,
                path=str(raw.get("path", "")).split("?", 1)[0].split("#", 1)[0][:1024] if kind == "http" else None,
                user_agent=str(raw.get("user_agent", ""))[:512] if kind == "http" else None,
                status=status, duration_ms=duration, **numbers)


@bp.route("/tecart-monitor/ingest", methods=["POST"])
@bypass_csrf_protection
def ingest():
    # Machine endpoint: separate server credential, no participant/admin token.
    server_id = request.headers.get("X-Tecart-Server", "")
    secret = current_app.config["TECART_MONITOR_SERVERS"].get(server_id)
    supplied = request.headers.get("X-Tecart-Key", "")
    if not secret or not hmac.compare_digest(secret.encode(), supplied.encode()):
        return jsonify(success=False, error="Kredensial server tidak valid"), 401
    if request.content_length is None or request.content_length > MAX_BODY:
        return jsonify(success=False, error="Ukuran batch tidak valid"), 413
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not isinstance(body.get("events"), list) or len(body["events"]) > MAX_BATCH:
        return jsonify(success=False, error="Batch harus berisi maksimum 200 event"), 400
    try:
        pending = body.get("pending", 0)
        if isinstance(pending, bool) or not isinstance(pending, int) or not 0 <= pending <= 2**31 - 1:
            raise ValueError("pending tidak valid")
    except ValueError as exc:
        return jsonify(success=False, error=str(exc)), 400
    try:
        events = [normalize_event(raw) for raw in body["events"]]
        challenge_ids = {e["challenge_id"] for e in events}
        known = {r.id for r in Challenges.query.filter(Challenges.id.in_(challenge_ids)).all()} if challenge_ids else set()
        if known != challenge_ids:
            raise ValueError("challenge_id tidak ditemukan di CTFd")
    except (ValueError, TypeError, OverflowError, OSError) as exc:
        # No event has been inserted. Shippers can safely isolate a rejected
        # event; older shippers keep their existing whole-batch retry behavior.
        return jsonify(success=False, error=str(exc)[:256], error_code="invalid_events",
                       retryable=isinstance(exc, RetryableEventError)), 400
    received = 0
    for event in events:
        # Savepoint makes retries (even concurrent ones) idempotent without
        # rolling back other events in this batch.
        try:
            with db.session.begin_nested():
                db.session.add(ChallengeActivity(server_id=server_id, **event))
                db.session.flush()
            received += 1
        except IntegrityError:
            if not ChallengeActivity.query.filter_by(server_id=server_id, event_id=event["event_id"]).first():
                raise
    server = MonitorServer.query.get(server_id)
    if server is None:
        server = MonitorServer(server_id=server_id)
        db.session.add(server)
    server.last_seen = dt.datetime.utcnow()
    server.pending = pending
    db.session.commit()
    return jsonify(success=True, inserted=received)


def candidates_for(events):
    if not events:
        return {}
    ips = {e.ip for e in events}
    start = min(e.date for e in events) - dt.timedelta(minutes=15)
    end = max(e.date for e in events) + dt.timedelta(minutes=15)
    observations = db.session.query(IPObservation, Users, Teams).join(Users, IPObservation.user_id == Users.id).outerjoin(Teams, IPObservation.team_id == Teams.id).filter(IPObservation.ip.in_(ips), IPObservation.date.between(start, end)).all()
    candidates = {}
    for event in events:
        matches = {}
        for observation, user, team in observations:
            distance = abs((observation.date - event.date).total_seconds())
            key = (user.id, observation.team_id)
            if observation.ip == event.ip and distance <= 900 and (key not in matches or distance < matches[key]["distance"]):
                matches[key] = dict(user=user, team=team, date=observation.date, distance=distance)
        candidates[event.id] = sorted(matches.values(), key=lambda m: m["distance"])
    return candidates


@bp.route("/admin/tecart/activity")
@admins_only
def activity():
    query = ChallengeActivity.query
    for key in ("server_id", "ip", "kind"):
        if request.args.get(key):
            query = query.filter(getattr(ChallengeActivity, key) == request.args[key])
    challenge_id = request.args.get("challenge_id", type=int)
    if challenge_id:
        query = query.filter_by(challenge_id=challenge_id)
    query = filter_time(query, ChallengeActivity.date)
    pagination = query.order_by(ChallengeActivity.date.desc(), ChallengeActivity.id.desc()).paginate(page=page_number(), per_page=PAGE_SIZE, error_out=False)
    servers = {s.server_id: s for s in MonitorServer.query.all()}
    return render_template("admin/tecart_activity.html", pagination=pagination, links=page_links(pagination), candidates=candidates_for(pagination.items), challenges={c.id: c.name for c in Challenges.query.all()}, server_ids=sorted(set(servers) | set(current_app.config["TECART_MONITOR_SERVERS"])), servers=servers, now=dt.datetime.utcnow())


@click.command("tecart-monitor-cleanup")
@with_appcontext
def cleanup():
    """Delete monitoring logs 30 days after the configured CTF end time."""
    end = get_config("end")
    if not end or dt.datetime.utcnow() < dt.datetime.utcfromtimestamp(int(end)) + dt.timedelta(days=30):
        click.echo("Belum melewati 30 hari setelah akhir lomba; tidak ada log dihapus.")
        return
    count = 0
    for model in (ChallengeActivity, IPObservation, MonitorServer):
        count += model.query.delete(synchronize_session=False)
    db.session.commit()
    click.echo("%s baris log monitoring dihapus. Submission dan attachment tetap tersimpan." % count)


def load(app):
    raw = os.environ.get("TECART_MONITOR_SERVERS") or "{}"
    servers = json.loads(raw)
    if not isinstance(servers, dict) or any(not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", key) or not isinstance(value, str) or len(value) < 32 for key, value in servers.items()):
        raise ValueError("TECART_MONITOR_SERVERS harus berupa objek JSON server_id: secret dengan secret minimal 32 karakter")
    app.config["TECART_MONITOR_SERVERS"] = servers
    app.register_blueprint(bp)
    with app.app_context():
        source = Path(__file__).with_name("templates") / "admin" / "tecart_submissions.html"
        override_template("admin/submissions.html", source.read_text(encoding="utf-8"))
    app.jinja_env.globals["tecart_submission_evidence"] = submission_evidence
    app.after_request(observe_ip)
    app.cli.add_command(cleanup)
    register_admin_plugin_menu_bar("Monitoring", "/admin/submissions")
