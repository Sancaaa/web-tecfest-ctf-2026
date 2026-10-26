"""TECART — tambahan kecil untuk tema.

Tugas plugin ini:

  1. Menyediakan `current_year` dan `scoreboard_frozen` di semua template.
     Footer memakai yang pertama untuk baris hak cipta; spanduk freeze
     memakai yang kedua.
  2. Menyemai halaman statis (Rules, About, Contact, Privacy Policy) ke
     tabel `pages` saat pertama kali dijalankan.
  3. Menyediakan model dan API Leaderboard untuk mini game Mancing Mania
     (`/api/v1/fishing/leaderboard` dan `/api/v1/fishing/score`).
  4. Menyediakan API klaim Easter Egg "Penguasa Challenge"
     (`/api/v1/tecart/easter/penguasa`): flag baru dibuka server bila semua
     challenge yang terlihat sudah solved (x/x), maksimal 2x per akun
     (satu per wave) dan tidak bisa diulang.
"""

import datetime
import hashlib
import logging
import time

from flask import Blueprint, jsonify, request
from sqlalchemy import and_
from sqlalchemy.exc import IntegrityError
from CTFd.cache import clear_pages
from CTFd.models import Challenges, Pages, Solves, db
from CTFd.plugins import register_plugin_assets_directory
from CTFd.plugins.challenges import get_chal_class
from CTFd.utils.challenges import get_solve_ids_for_user_id
from CTFd.utils.config import get_config, is_teams_mode
from CTFd.utils.config.pages import get_page
from CTFd.utils.dates import ctf_ended, ctf_started
from CTFd.utils.user import authed, get_current_user, is_admin

from .pages_content import DEFAULT_PAGES, INDEX_FALLBACK_CONTENT

logger = logging.getLogger(__name__)


class FishingScore(db.Model):
    """Tabel pencatat skor mini game Mancing Mania (Route XXI)."""

    __tablename__ = "fishing_scores"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    guest_id = db.Column(db.String(64), nullable=True, index=True)
    name = db.Column(db.String(64), nullable=False)
    score = db.Column(db.Integer, default=0, nullable=False)
    fish_count = db.Column(db.Integer, default=0, nullable=False)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.datetime.utcnow,
        onupdate=datetime.datetime.utcnow,
    )


DEFAULT_ANGLERS = [
    {"name": "Willy (Master Angler)", "score": 1250, "fish_count": 18},
    {"name": "Linus (Penjaga Danau)", "score": 980, "fish_count": 14},
    {"name": "Elliott (Pondok Pantai)", "score": 820, "fish_count": 11},
    {"name": "Demetrius (Peneliti Air)", "score": 690, "fish_count": 9},
    {"name": "Abigail (Petualang)", "score": 540, "fish_count": 8},
    {"name": "Sebastian (Malam Dermaga)", "score": 450, "fish_count": 6},
    {"name": "Haley (Pantai Pasir)", "score": 360, "fish_count": 5},
    {"name": "Pam (Dermaga Bus)", "score": 270, "fish_count": 4},
    {"name": "Sam (Pancing Kayu)", "score": 180, "fish_count": 3},
    {"name": "Lewis (Walikota Pelican)", "score": 100, "fish_count": 2},
]

fishing_bp = Blueprint("fishing", __name__, url_prefix="/api/v1/fishing")


@fishing_bp.route("/leaderboard", methods=["GET"])
def get_fishing_leaderboard():
    try:
        guest_id = request.args.get("guest_id", "").strip()
        current_user_id = None
        if authed():
            user = get_current_user()
            if user:
                current_user_id = user.id

        records = (
            FishingScore.query.order_by(
                FishingScore.score.desc(), FishingScore.updated_at.asc()
            )
            .limit(50)
            .all()
        )

        entries = []
        for r in records:
            is_self = False
            if current_user_id is not None and r.user_id == current_user_id:
                is_self = True
            elif not current_user_id and guest_id and r.guest_id == guest_id:
                is_self = True

            entries.append(
                {
                    "name": r.name,
                    "score": r.score,
                    "fish_count": r.fish_count,
                    "is_self": is_self,
                    "is_npc": False,
                }
            )

        # Gabungkan dengan default anglers jika belum ada di daftar
        for npc in DEFAULT_ANGLERS:
            if not any(e["name"] == npc["name"] for e in entries):
                entries.append(
                    {
                        "name": npc["name"],
                        "score": npc["score"],
                        "fish_count": npc["fish_count"],
                        "is_self": False,
                        "is_npc": True,
                    }
                )

        entries.sort(key=lambda x: (x["score"], x["fish_count"]), reverse=True)

        top_10 = []
        user_rank = None

        for idx, item in enumerate(entries, start=1):
            row = {
                "pos": idx,
                "name": item["name"],
                "score": item["score"],
                "fish_count": item["fish_count"],
                "is_self": item["is_self"],
            }
            if idx <= 10:
                top_10.append(row)
            if item["is_self"]:
                user_rank = {
                    "pos": idx,
                    "score": item["score"],
                    "fish_count": item["fish_count"],
                    "in_top_10": idx <= 10,
                }

        return jsonify(
            {
                "success": True,
                "data": top_10,
                "user": user_rank,
            }
        )
    except Exception:
        logger.exception("TECART: gagal mengambil leaderboard mancing")
        fallback = [
            dict(item, pos=i + 1, is_self=False)
            for i, item in enumerate(DEFAULT_ANGLERS[:10])
        ]
        return jsonify({"success": True, "data": fallback, "user": None})


@fishing_bp.route("/score", methods=["POST"])
def submit_fishing_score():
    try:
        data = request.get_json(silent=True) or {}
        score = int(data.get("score", 0))
        fish_count = int(data.get("fish_count", 0))
        guest_id = str(data.get("guest_id", "")).strip()[:64]
        guest_name = str(data.get("guest_name", "")).strip()[:64]

        if score < 0 or fish_count < 0:
            return jsonify({"success": False, "error": "Nilai skor tidak valid"}), 400
        score = min(score, 1000000)
        fish_count = min(fish_count, 100000)

        if authed():
            user = get_current_user()
            if user:
                record = FishingScore.query.filter_by(user_id=user.id).first()
                if record:
                    record.name = user.name
                    record.score = max(record.score, score)
                    record.fish_count = max(record.fish_count, fish_count)
                else:
                    record = FishingScore(
                        user_id=user.id,
                        name=user.name,
                        score=score,
                        fish_count=fish_count,
                    )
                    db.session.add(record)
        elif guest_id:
            record = FishingScore.query.filter_by(guest_id=guest_id).first()
            name = guest_name or "Nelayan Route XXI"
            if record:
                if guest_name:
                    record.name = name
                record.score = max(record.score, score)
                record.fish_count = max(record.fish_count, fish_count)
            else:
                record = FishingScore(
                    guest_id=guest_id,
                    name=name,
                    score=score,
                    fish_count=fish_count,
                )
                db.session.add(record)

        db.session.commit()
        return jsonify({"success": True})
    except Exception:
        db.session.rollback()
        logger.exception("TECART: gagal menyimpan skor mancing")
        return jsonify({"success": False, "error": "Internal error"}), 500


# --- Easter egg "Penguasa Challenge" ---------------------------------------
# Flag hanya dikirim server bila SEMUA challenge yang terlihat oleh peserta
# sudah solved (x/x). Kompetisi berjalan dalam 2 wave (challenge baru dibuka di
# wave 2), jadi satu akun paling banyak bisa mengklaim 2x: sekali untuk tiap
# himpunan challenge (wave) yang berbeda. Klaim tidak bisa diulang.
PENGUASA_KEY = "penguasa"
PENGUASA_FLAG = "Tecfest26{P3nGu45A_FL4G_T3cF3st}"
PENGUASA_MAX_CLAIMS = 2


class EasterClaim(db.Model):
    """Catatan klaim flag easter egg yang hanya boleh diambil terbatas kali."""

    __tablename__ = "tecart_easter_claims"
    __table_args__ = (
        db.UniqueConstraint(
            "account_id", "egg_key", "signature", name="uq_tecart_easter_claim"
        ),
    )
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, nullable=False, index=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    egg_key = db.Column(db.String(32), nullable=False)
    signature = db.Column(db.String(64), nullable=False)
    solved_count = db.Column(db.Integer, default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)


easter_bp = Blueprint("tecart_easter", __name__, url_prefix="/api/v1/tecart/easter")


def _penguasa_progress(user):
    """Hitung progres peserta sama persis seperti daftar `/api/v1/challenges`.

    Mengembalikan (daftar id challenge yang tampil, apakah semuanya solved).
    Challenge yang prasyaratnya belum terpenuhi disembunyikan, kecuali bila
    memakai `anonymize` (tampil sebagai kartu "???" yang pasti belum solved).
    """
    if user.account_id is not None:
        solved = get_solve_ids_for_user_id(user.id)
    else:
        rows = (
            Solves.query.with_entities(Solves.challenge_id)
            .filter(Solves.user_id == user.id)
            .all()
        )
        solved = {cid for (cid,) in rows}
    all_ids = {c.id for c in Challenges.query.with_entities(Challenges.id).all()}
    visible = Challenges.query.filter(
        and_(Challenges.state != "hidden", Challenges.state != "locked")
    ).all()

    ids = []
    placeholder = False
    for chal in visible:
        if chal.requirements:
            prereqs = set(chal.requirements.get("prerequisites", [])).intersection(
                all_ids
            )
            if not solved >= prereqs:
                if chal.requirements.get("anonymize"):
                    placeholder = True
                continue
        try:
            get_chal_class(chal.type)
        except KeyError:
            continue
        ids.append(chal.id)

    complete = bool(ids) and not placeholder and set(ids) <= solved
    return sorted(ids), complete


def _no_store(payload, status=200):
    resp = jsonify(payload)
    resp.status_code = status
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _signature_for_ids(user, ids):
    if not ids:
        return ""
    if is_teams_mode() and user.team_id is not None:
        max_id = (
            db.session.query(db.func.max(Solves.id))
            .filter(Solves.team_id == user.team_id, Solves.challenge_id.in_(ids))
            .scalar()
            or 0
        )
    else:
        max_id = (
            db.session.query(db.func.max(Solves.id))
            .filter(Solves.user_id == user.id, Solves.challenge_id.in_(ids))
            .scalar()
            or 0
        )
    raw = "%s#%s" % (",".join(str(i) for i in ids), max_id)
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()


@easter_bp.route("/penguasa", methods=["GET"])
def status_penguasa_flag():
    """Cek status apakah semua challenge saat ini sudah solved dan apakah sudah diklaim."""
    try:
        user = get_current_user() if authed() else None
        if user is None:
            return _no_store({"success": True, "complete": False, "already_claimed": False})

        ids, complete = _penguasa_progress(user)
        account_id = user.account_id if user.account_id is not None else user.id
        signature = _signature_for_ids(user, ids) if ids else ""

        if not complete and signature:
            # Kondisi reset: bila ada challenge yang belum solved pada himpunan ini,
            # klaim untuk signature himpunan yang sama di-reset agar saat nanti semua
            # challenge selesai kembali (x/x), kucing bisa di-tap lagi.
            stale = EasterClaim.query.filter_by(
                account_id=account_id, egg_key=PENGUASA_KEY, signature=signature
            ).all()
            if stale:
                for row in stale:
                    db.session.delete(row)
                db.session.commit()

        existing = EasterClaim.query.filter_by(
            account_id=account_id, egg_key=PENGUASA_KEY
        ).all()
        already_claimed = bool(
            complete and signature and any(c.signature == signature for c in existing)
        )
        return _no_store(
            {
                "success": True,
                "complete": complete,
                "already_claimed": already_claimed,
                "signature": signature if complete else "",
                "claim_count": len(existing),
                "total_visible": len(ids),
            }
        )
    except Exception:
        db.session.rollback()
        logger.exception("TECART: gagal memeriksa status easter egg penguasa")
        return _no_store({"success": False, "error": "Internal error"}, 500)


@easter_bp.route("/penguasa", methods=["POST"])
def claim_penguasa_flag():
    try:
        user = get_current_user() if authed() else None
        if user is None:
            return _no_store({"success": False, "error": "Login diperlukan"}, 403)
        if not is_admin() and (not ctf_started() or ctf_ended()):
            return _no_store({"success": True, "granted": False, "reason": "closed"})
        if is_teams_mode() and user.team_id is None and not is_admin():
            return _no_store({"success": True, "granted": False, "reason": "no_team"})

        ids, complete = _penguasa_progress(user)
        account_id = user.account_id if user.account_id is not None else user.id
        signature = _signature_for_ids(user, ids) if ids else ""

        if not complete:
            if signature:
                stale = EasterClaim.query.filter_by(
                    account_id=account_id, egg_key=PENGUASA_KEY, signature=signature
                ).all()
                if stale:
                    for row in stale:
                        db.session.delete(row)
                    db.session.commit()
            return _no_store(
                {"success": True, "granted": False, "reason": "incomplete"}
            )

        existing = EasterClaim.query.filter_by(
            account_id=account_id, egg_key=PENGUASA_KEY
        ).all()
        if any(c.signature == signature for c in existing):
            return _no_store(
                {"success": True, "granted": False, "reason": "already_claimed"}
            )

        db.session.add(
            EasterClaim(
                account_id=account_id,
                user_id=user.id,
                egg_key=PENGUASA_KEY,
                signature=signature,
                solved_count=len(ids),
            )
        )
        try:
            db.session.commit()
        except IntegrityError:
            # Permintaan ganda berbarengan: klaim yang kedua ditolak.
            db.session.rollback()
            return _no_store(
                {"success": True, "granted": False, "reason": "already_claimed"}
            )

        return _no_store(
            {
                "success": True,
                "granted": True,
                "flag": PENGUASA_FLAG,
                "claim_number": len(existing) + 1,
                "signature": signature,
            }
        )
    except Exception:
        db.session.rollback()
        logger.exception("TECART: gagal memproses klaim easter egg penguasa")
        return _no_store({"success": False, "error": "Internal error"}, 500)


def _is_scoreboard_frozen():
    try:
        freeze = get_config("freeze")
        if not freeze:
            return False
        return time.time() >= int(freeze)
    except Exception:
        logger.exception("TECART: gagal menghitung status freeze")
        return False


def _seed_pages(app):
    try:
        with app.app_context():
            created = []

            for page in DEFAULT_PAGES:
                if get_page(page["route"]) is None:
                    db.session.add(
                        Pages(
                            title=page["title"],
                            route=page["route"],
                            content=page["content"],
                            draft=False,
                            hidden=page.get("hidden", True),
                            auth_required=False,
                            format="markdown",
                        )
                    )
                    created.append(page["route"])

            index_page = Pages.query.filter_by(route="index").first()
            if index_page is not None and "A cool CTF platform" in (
                index_page.content or ""
            ):
                index_page.content = INDEX_FALLBACK_CONTENT
                index_page.format = "markdown"
                created.append("index (konten diganti)")

            if created:
                db.session.commit()
                clear_pages()
                logger.info("TECART: halaman disemai — %s", ", ".join(created))
    except Exception:
        logger.exception("TECART: gagal menyemai halaman statis")


def load(app):
    @app.context_processor
    def inject_globals():
        return {
            "current_year": datetime.datetime.now().year,
            "scoreboard_frozen": _is_scoreboard_frozen(),
        }

    _seed_pages(app)

    with app.app_context():
        try:
            db.create_all()
        except Exception:
            logger.exception("TECART: gagal db.create_all() untuk fishing")

    app.register_blueprint(fishing_bp)
    app.register_blueprint(easter_bp)

    register_plugin_assets_directory(app, base_path="/plugins/tecart_extras/assets/")
