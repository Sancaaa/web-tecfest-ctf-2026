"""TECART — tambahan kecil untuk tema.

Tugas plugin ini:

  1. Menyediakan `current_year` dan `scoreboard_frozen` di semua template.
     Footer memakai yang pertama untuk baris hak cipta; spanduk freeze
     memakai yang kedua.
  2. Menyemai halaman statis (Rules, About, Contact, Privacy Policy) ke
     tabel `pages` saat pertama kali dijalankan.
  3. Menyediakan model dan API Leaderboard untuk mini game Mancing Mania
     (`/api/v1/fishing/leaderboard` dan `/api/v1/fishing/score`).
"""

import datetime
import logging
import time

from flask import Blueprint, jsonify, request
from CTFd.cache import clear_pages
from CTFd.models import Pages, db
from CTFd.plugins import register_plugin_assets_directory
from CTFd.utils.config import get_config
from CTFd.utils.config.pages import get_page
from CTFd.utils.user import authed, get_current_user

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

    register_plugin_assets_directory(app, base_path="/plugins/tecart_extras/assets/")
