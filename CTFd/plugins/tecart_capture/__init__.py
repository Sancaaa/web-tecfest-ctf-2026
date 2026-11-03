"""
TECART Capture — challenge type "tecart".

Tipe challenge ini adalah `standard` dengan dua tambahan wajib dari panitia,
diambil tepat saat peserta menekan Submit:

  1. AI SOURCE (LINK)  — teks bebas, satu kolom, boleh URL.
  2. SOLVER / SCRIPT   — unggahan berkas, satu berkas.

Ketentuan panitia: **wajib diisi (strict validation)**. Peserta tidak dapat
melakukan submit jika AI Source (link) atau File Solver/Script (atau screenshot bukti)
kosong. Pemeriksaan dilakukan di frontend dan backend sebelum evaluasi flag:

  - peserta harus sudah login (kalau tidak, tidak ada identitas pemilik);
  - `challenge_id` harus menunjuk challenge yang benar-benar ada;
  - `ai_source` wajib diisi (tidak boleh kosong atau whitespace);
  - `solver_file` wajib dilampirkan, memiliki nama berkas, ukuran > 0 byte, dan <= 64 MB.

Pemeriksaan dilakukan di `attempt()` sebelum evaluasi flag. Jika salah satu
kosong, submission ditolak (`status: incorrect`) dan poin tidak diberikan.

Penyimpanan
-----------
`Submissions` tidak punya kolom JSON, dan `Solves` adalah joined-table
inheritance sehingga tidak bisa ditambahi kolom. Karena itu tiap submit
ditulis ke tabel sendiri, `tecart_captures`, yang menunjuk ke
`submissions.id`. Satu baris per submit (bukan per solve) supaya percobaan
yang salah ikut terekam — panitia bisa melihat proses peserta, bukan hanya
hasil akhirnya.

Catatan versi: kode ini ditulis untuk CTFd 3.8.8 (Flask 2.1, Werkzeug 2.2,
SQLAlchemy 1.4). Di SQLAlchemy 2.0 joined-table inheritance menuntut
`__mapper_args__["polymorphic_abstract"]`, jadi kalau `__init__.py` CTFd
kelak memakai resolver `tecart_abstract` itu tanda upstream sudah naik versi.
"""

import datetime
import io
import os
import re
import shutil
import uuid

from flask import (
    Blueprint,
    Response,
    abort,
    current_app,
    has_request_context,
    render_template,
    request,
    send_file,
    url_for,
)
from sqlalchemy import event
from sqlalchemy.exc import SQLAlchemyError

from CTFd.exceptions.challenges import ChallengeSolveException
from CTFd.models import Challenges, Submissions, Teams, Users, db
from CTFd.plugins import register_plugin_assets_directory
from CTFd.plugins.challenges import (
    CHALLENGE_CLASSES,
    BaseChallenge,
    CTFdStandardChallenge,
)
from CTFd.utils import get_config
from CTFd.utils.decorators import admins_only
from CTFd.utils.security.signing import serialize
from CTFd.utils.user import get_current_user

# --------------------------------------------------------------------------
# Batas teknis (bukan validasi isi)
# --------------------------------------------------------------------------

# Berkas solver disimpan di disk, jadi ukurannya dibatasi supaya satu peserta
# tidak menghabiskan volume unggahan. 64 MB cukup longgar untuk arsip solver,
# dump memori, atau PCAP.
MAX_UPLOAD_BYTES = 64 * 1024 * 1024

# Dipotong, bukan ditolak — supaya submit tidak pernah gagal karena panjang.
MAX_AI_SOURCE_CHARS = 4096

# Batas nama berkas, juga dipotong.
MAX_FILENAME_CHARS = 160

PLUGIN_NAME = "tecart_capture"
CAPTURE_TYPE = "tecart"

# Nama-nama yang dipakai di formulir. Ditaruh di satu tempat supaya template,
# JavaScript, dan Python tidak bisa berbeda pendapat.
FIELD_AI_SOURCE = "ai_source"
FIELD_SOLVER_FILE = "solver_file"

# Pemisah aman: tidak muncul di nama berkas, tidak berarti apa-apa di
# Content-Disposition, dan aman di URL.
HEADER_SEP = "\n---8<---\n"


# --------------------------------------------------------------------------
# Model
# --------------------------------------------------------------------------


class TecartChallenge(Challenges):
    """Subclass `Challenges` kosong.

    Keberadaannya wajib: CTFd memilih kelas melalui
    `cls.challenge_model.query.filter_by(id=...)` dan `.first()` mengembalikan
    instance kelas itu. Kalau tipe ini memakai model `Challenges` polos,
    CTFd akan melempar `ValidationError: {id: ['Unknown field.']}` karena
    objeknya bertipe `tecart` sedangkan modelnya bertipe `standard`.

    Tanpa kolom tambahan, jadi tanpa migrasi.
    """

    __tablename__ = "tecart_challenges"
    __mapper_args__ = {"polymorphic_identity": CAPTURE_TYPE}
    id = db.Column(
        db.Integer, db.ForeignKey("challenges.id", ondelete="CASCADE"), primary_key=True
    )

    # SQLAlchemy 1.x mewariskan `polymorphic_identity` ke seluruh subclass.
    # CTFd memanggil `Submissions.get_child()` yang menghitung subclass secara
    # rekursif, jadi kalau `Challenges` punya anak dari tipe lain, dia ikut
    # masuk daftar dan `db.session.query(Challenges).first()` melempar
    # `FlushError: New instance ... conflicts with persistent instance`.
    #
    # Resolver khusus ini memutus pewarisan tersebut: setiap subclass harus
    # menyebut identitasnya sendiri secara eksplisit.
    @classmethod
    def tecart_abstract(cls):
        raise TypeError(
            "polymorphic_identity harus diisi eksplisit pada %s" % cls.__name__
        )

    tecart_abstract.__name__ = "polymorphic_identity"


class TecartCapture(db.Model):
    """Satu baris per submit challenge bertipe `tecart`."""

    __tablename__ = "tecart_captures"

    id = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(
        db.Integer, db.ForeignKey("submissions.id", ondelete="CASCADE"), index=True
    )
    challenge_id = db.Column(
        db.Integer, db.ForeignKey("challenges.id", ondelete="CASCADE"), index=True
    )
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"))
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id", ondelete="CASCADE"))
    ai_source = db.Column(db.Text)
    file_name = db.Column(db.Text)
    file_path = db.Column(db.Text)
    file_size = db.Column(db.Integer, default=0)
    ip = db.Column(db.String(46))
    date = db.Column(db.DateTime, default=datetime.datetime.utcnow)

    @property
    def has_file(self):
        return bool(self.file_path)

    @property
    def has_ai_source(self):
        return bool(self.ai_source and self.ai_source.strip())

    @property
    def is_complete(self):
        return self.has_file and self.has_ai_source


# --------------------------------------------------------------------------
# Penyimpanan berkas
# --------------------------------------------------------------------------


def _run_dir():
    """Direktori induk seluruh berkas solver.

    Sengaja memakai `UPLOAD_FOLDER` (di docker-compose: `/var/uploads`, yang
    sudah di-chown ke UID 1001 oleh service `permissions`) supaya berkas ikut
    terbawa kalau panitia membackup atau memindahkan volume itu.
    """
    base = current_app.config.get("UPLOAD_FOLDER") or os.path.join(
        current_app.root_path, "uploads"
    )
    root = os.path.join(base, PLUGIN_NAME)
    os.makedirs(root, exist_ok=True)
    return root


def _safe_segment(value, fallback):
    """Bersihkan satu komponen path.

    Tidak memakai `werkzeug.utils.secure_filename`: fungsinya membuang
    karakter non-ASCII sehingga nama berkas berbahasa Indonesia berubah jadi
    kosong. Di sini hanya pemisah path dan karakter kontrol yang dibuang,
    jadi nama asli tetap terbaca panitia.
    """
    value = os.path.basename((value or "").replace("\\", "/"))
    value = re.sub(r"[\x00-\x1f\x7f<>:\"|?*]", "", value)
    value = value.strip(" .")
    if len(value) > MAX_FILENAME_CHARS:
        stem, ext = os.path.splitext(value)
        value = stem[: MAX_FILENAME_CHARS - len(ext)] + ext
    return value or fallback


def store_solver_file(raw, submission_id, challenge_id, user_id, team_id):
    """Simpan satu berkas solver.

    Mengembalikan `(path_relatif, nama, ukuran, error)`. `error` berisi kode
    mesin, bukan pesan siap tampil — dipakai untuk log dan penanda panitia.
    """
    if raw is None or not getattr(raw, "filename", ""):
        return None, None, 0, "no_file"

    raw.stream.seek(0, os.SEEK_END)
    size = raw.stream.tell()
    raw.stream.seek(0)
    if size == 0:
        return None, None, 0, "empty_file"
    if size > MAX_UPLOAD_BYTES:
        return None, None, size, "too_large"

    run_id = uuid.uuid4().hex[:16]
    subdir = os.path.join(
        str(challenge_id),
        "s%04d" % (submission_id % 10000),
        "u%s-t%s-%s" % (user_id, team_id or 0, run_id),
    )
    filename = _safe_segment(raw.filename, "solver")
    target_dir = os.path.join(_run_dir(), subdir)
    os.makedirs(target_dir, exist_ok=True)

    absolute = os.path.join(target_dir, filename)
    # Nama berkas bisa bentrok di dalam satu run, jadi yang sudah ada diberi
    # akhiran alih-alih ditimpa.
    counter = 1
    stem, ext = os.path.splitext(filename)
    while os.path.exists(absolute):
        filename = "%s_%d%s" % (stem, counter, ext)
        absolute = os.path.join(target_dir, filename)
        counter += 1

    try:
        # copyfileobj ala CTFd, tapi tanpa `secure_filename` supaya nama
        # berkas tetap asli.
        with open(absolute, "wb") as destination:
            while True:
                chunk = raw.stream.read(16 * 1024)
                if not chunk:
                    break
                destination.write(chunk)
    except OSError:
        return None, None, size, "write_failed"

    relative = os.path.relpath(absolute, _run_dir()).replace(os.sep, "/")
    return relative, filename, size, None


# --------------------------------------------------------------------------
# Pencatatan
# --------------------------------------------------------------------------


def _request_data():
    """Gabungan yang aman dari JSON dan form.

    CTFd mengirim JSON untuk submit biasa, tapi admin preview dan beberapa
    jalur lain mengirim form. `request.get_json(silent=True)` mengembalikan
    None kalau body bukan JSON, jadi tidak ada 415 di jalur form.
    """
    data = request.get_json(silent=True)
    if isinstance(data, dict):
        return data
    return request.form


@event.listens_for(Submissions, "before_insert", propagate=True)
def _submission_ip(mapper, connection, submission):
    if has_request_context():
        from .monitoring import client_ip
        submission.ip = client_ip()


@event.listens_for(Submissions, "after_insert", propagate=True)
def _remember_submission(mapper, connection, submission):
    if has_request_context():
        inserted = request.environ.setdefault("tecart_submissions", {})
        inserted[(submission.user_id, submission.challenge_id)] = submission.id


def _record(challenge, submission_id):
    """Tulis satu baris `tecart_captures`. Tidak pernah melempar.

    Kalau ini gagal, submit tetap dianggap berhasil: poin sudah tersimpan dan
    jejak flag percobaan sudah masuk tabel `submissions`. Yang hilang hanya
    laporan tambahan, dan itu tercatat di log agar panitia tahu.
    """
    try:
        from .monitoring import client_ip
        user = get_current_user()
        if user is None:
            return None

        data = _request_data()
        raw_ai = data.get(FIELD_AI_SOURCE)
        ai_source = str(raw_ai)[:MAX_AI_SOURCE_CHARS] if raw_ai else None

        team = getattr(user, "team", None)
        raw_file = request.files.get(FIELD_SOLVER_FILE)
        rel_path, name, size, error = store_solver_file(
            raw_file,
            submission_id,
            challenge.id,
            user.id,
            team.id if team else None,
        )

        if error == "too_large":
            name = _safe_segment(raw_file.filename, "solver")
            current_app.logger.warning(
                "[tecart_capture] berkas solver terlalu besar (%.1f MB) "
                "user=%s challenge=%s",
                size / (1024.0 * 1024.0),
                user.id,
                challenge.id,
            )
        elif error and error not in ("no_file",):
            current_app.logger.warning(
                "[tecart_capture] berkas solver tidak tersimpan (%s) "
                "user=%s challenge=%s",
                error,
                user.id,
                challenge.id,
            )

        capture = TecartCapture(
            submission_id=submission_id,
            challenge_id=challenge.id,
            user_id=user.id,
            team_id=team.id if team else None,
            ai_source=ai_source,
            file_name=name,
            file_path=rel_path,
            file_size=size if rel_path else 0,
            ip=client_ip(),
        )
        db.session.add(capture)
        db.session.commit()
        return capture
    except Exception:  # noqa: BLE001 - pencatatan tidak boleh menggagalkan submit
        db.session.rollback()
        current_app.logger.exception(
            "[tecart_capture] gagal mencatat capture challenge=%s submission=%s",
            getattr(challenge, "id", "?"),
            submission_id,
        )
        return None


def _request_submission(user, challenge_id):
    """Use the actual row inserted by this request, including concurrent submits."""
    submission_id = request.environ.get("tecart_submissions", {}).get((user.id, challenge_id))
    return Submissions.query.get(submission_id) if submission_id is not None else None


# --------------------------------------------------------------------------
# Kelas tipe challenge
# --------------------------------------------------------------------------


class TecartCaptureChallenge(CTFdStandardChallenge):
    """`standard`, ditambah pencatatan AI Source + Solver/Script."""

    id = CAPTURE_TYPE
    name = "TECART (AI Source + Solver)"

    templates = {
        "create": "/plugins/%s/assets/create.html" % PLUGIN_NAME,
        "update": "/plugins/%s/assets/update.html" % PLUGIN_NAME,
        "view": "/plugins/%s/assets/view.html" % PLUGIN_NAME,
    }
    scripts = {
        "create": "/plugins/%s/assets/js/create.js" % PLUGIN_NAME,
        "update": "/plugins/%s/assets/js/update.js" % PLUGIN_NAME,
        "view": "/plugins/%s/assets/js/view.js" % PLUGIN_NAME,
    }
    route = "/plugins/%s/assets/" % PLUGIN_NAME
    # `template_folder="templates"` wajib: halaman panitia
    # (`admin/tecart_captures.html`) tinggal di folder itu dan Flask hanya
    # mencarinya kalau blueprint menyebutnya.
    blueprint = Blueprint(
        "tecart_capture",
        __name__,
        template_folder="templates",
        static_folder="assets",
    )
    challenge_model = TecartChallenge

    # -- Siklus hidup challenge -------------------------------------------

    @classmethod
    def create(cls, request):
        challenge = super().create(request)
        # Tanpa membersihkan identity map, `challenge_model` bisa di-resolve
        # dari salinan basi dan CTFd melempar
        # `ValidationError: {id: ['Unknown field.']}`.
        db.session.expire_all()
        return challenge

    @classmethod
    def update(cls, challenge, request):
        result = super().update(challenge, request)
        db.session.expire_all()
        return result

    @classmethod
    def delete(cls, challenge):
        # Baris capture ikut terhapus lewat FK CASCADE, tapi berkas di disk
        # tidak — bersihkan supaya volume tidak menumpuk.
        try:
            directory = os.path.join(_run_dir(), str(challenge.id))
            if os.path.isdir(directory):
                shutil.rmtree(directory, ignore_errors=True)
        except OSError:
            pass
        TecartCapture.query.filter_by(challenge_id=challenge.id).delete()
        return super().delete(challenge)

    # -- Submit ------------------------------------------------------------

    @classmethod
    def attempt(cls, challenge, request):
        """Validasi wajib AI Source dan Solver/Script sebelum flag diperiksa."""
        data = _request_data()
        raw_ai = (data.get(FIELD_AI_SOURCE) or "").strip()
        raw_file = request.files.get(FIELD_SOLVER_FILE)

        missing = []
        if not raw_ai:
            missing.append("AI Source (link)")
        if not raw_file or not getattr(raw_file, "filename", "").strip():
            missing.append("File Solver/Script (atau screenshot)")

        if missing:
            msg = " dan ".join(missing) + " wajib diisi!"
            return False, msg

        # Periksa file tidak kosong (0 bytes) atau melebihi batas ukuran
        try:
            raw_file.stream.seek(0, os.SEEK_END)
            size = raw_file.stream.tell()
            raw_file.stream.seek(0)
            if size == 0:
                return False, "File Solver/Script tidak boleh kosong (0 bytes)!"
            if size > MAX_UPLOAD_BYTES:
                return False, "Ukuran file Solver melebihi batas 64 MB!"
        except Exception:
            pass

        return super().attempt(challenge, request)

    @classmethod
    def solve(cls, user, team, challenge, request):
        """Poin dulu, catatan kemudian.

        `super().solve()` bisa melempar `ChallengeSolveException`; kalau itu
        terjadi tidak ada baris `Solves`, jadi tidak ada yang perlu dicatat.
        """
        data = _request_data()
        raw_ai = (data.get(FIELD_AI_SOURCE) or "").strip()
        raw_file = request.files.get(FIELD_SOLVER_FILE)
        if not raw_ai:
            raise ChallengeSolveException("AI Source (link) wajib diisi!")
        if not raw_file or not getattr(raw_file, "filename", "").strip():
            raise ChallengeSolveException("File Solver/Script (atau screenshot) wajib dilampirkan!")

        super().solve(user, team, challenge, request)
        submission = _request_submission(user, challenge.id)
        if submission is not None:
            _record(challenge, submission.id)

    @classmethod
    def fail(cls, user, team, challenge, request):
        super().fail(user, team, challenge, request)
        submission = _request_submission(user, challenge.id)
        if submission is not None:
            _record(challenge, submission.id)


# --------------------------------------------------------------------------
# Halaman panitia
# --------------------------------------------------------------------------


def _download_url(capture):
    """Preserve existing download URLs; access still requires an authorized login."""
    token = serialize({"capture": capture.id})
    return url_for("tecart_capture.download", capture_id=capture.id, token=token)


def _filtered_captures(args):
    """All persisted submissions, enriched with optional TECART attachments."""
    query = db.session.query(Submissions, TecartCapture, Users, Teams, Challenges).enable_eagerloads(False).outerjoin(
        TecartCapture, TecartCapture.submission_id == Submissions.id
    ).outerjoin(Users, Users.id == Submissions.user_id).outerjoin(
        Teams, Teams.id == Submissions.team_id
    ).outerjoin(Challenges, Challenges.id == Submissions.challenge_id)

    challenge_id = args.get("challenge_id")
    if challenge_id not in (None, "", "all"):
        try:
            query = query.filter(Submissions.challenge_id == int(challenge_id))
        except (TypeError, ValueError):
            pass

    state = args.get("state")
    if state == "complete":
        query = query.filter(
            TecartCapture.file_path.isnot(None),
            TecartCapture.ai_source.isnot(None),
            db.func.trim(TecartCapture.ai_source) != "",
        )
    elif state == "incomplete":
        query = query.filter(
            db.or_(
                TecartCapture.file_path.is_(None),
                TecartCapture.ai_source.is_(None),
                db.func.trim(TecartCapture.ai_source) == "",
            )
        )

    needle = (args.get("q") or "").strip()
    if needle:
        like = "%" + needle + "%"
        query = query.filter(
            db.or_(
                TecartCapture.ai_source.ilike(like),
                TecartCapture.file_name.ilike(like),
                Users.name.ilike(like),
                Teams.name.ilike(like),
                Submissions.provided.ilike(like),
                db.func.coalesce(TecartCapture.ip, Submissions.ip).ilike(like),
            )
        )

    outcome = args.get("outcome")
    if outcome in ("correct", "incorrect", "partial"):
        query = query.filter(Submissions.type == outcome)
    for key in ("user_id", "team_id"):
        value = args.get(key)
        if value and str(value).isdigit():
            query = query.filter(getattr(Submissions, key) == int(value))
    if args.get("ip"):
        query = query.filter(db.func.coalesce(TecartCapture.ip, Submissions.ip) == args["ip"])
    return query.order_by(Submissions.date.desc(), Submissions.id.desc())


def captures_view():
    from .monitoring import PAGE_SIZE, page_links, page_number
    pagination = _filtered_captures(request.args).paginate(page=page_number(), per_page=PAGE_SIZE, error_out=False)
    rows = []
    for submission, capture, user, team, challenge in pagination.items:
        rows.append(
            {
                "capture": capture,
                "submission": submission,
                "user": user,
                "team": team,
                "challenge": challenge,
                "ip": (capture.ip if capture else None) or submission.ip,
                "download_url": _download_url(capture) if capture and capture.file_path else None,
            }
        )

    challenges = (
        db.session.query(Challenges.id, Challenges.name, Challenges.category)
        .order_by(Challenges.category, Challenges.id)
        .all()
    )

    return render_template(
        "admin/tecart_captures.html",
        rows=rows,
        challenges=challenges,
        challenge_filter=request.args.get("challenge_id", "all"),
        state_filter=request.args.get("state", "all"),
        query=request.args.get("q", ""),
        pagination=pagination,
        links=page_links(pagination),
    )


def captures_csv_view():
    """Ekspor CSV untuk pemeriksaan manual di luar CTFd."""
    import csv

    records = _filtered_captures(request.args)

    buffer = io.StringIO()
    writer = csv.writer(buffer, quoting=csv.QUOTE_ALL)

    def write_row(values):
        # Quoting CSV fields doesn't prevent spreadsheet formula execution.
        writer.writerow(["'" + value if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r", "\n")) else value for value in values])

    write_row(
        [
            "id",
            "date_utc",
            "challenge_id",
            "challenge_name",
            "user_id",
            "user_name",
            "team_id",
            "team_name",
            "ip",
            "outcome",
            "provided_flag",
            "ai_source",
            "file_name",
            "file_size",
            "file_url",
        ]
    )
    for submission, capture, user, team, challenge in records:
        write_row(
            [
                submission.id,
                submission.date.isoformat() if submission.date else "",
                submission.challenge_id,
                challenge.name if challenge else "",
                submission.user_id,
                user.name if user else "",
                submission.team_id or "",
                team.name if team else "",
                (capture.ip if capture else None) or submission.ip or "",
                submission.type,
                submission.provided,
                (capture.ai_source or "") if capture else "",
                (capture.file_name or "") if capture else "",
                (capture.file_size or 0) if capture else 0,
                _download_url(capture) if capture and capture.file_path else "",
            ]
        )

    stamp = datetime.datetime.utcnow().strftime("%Y%m%d-%H%M%S")
    return Response(
        buffer.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": (
                "attachment; filename=tecart-captures-%s.csv" % stamp
            )
        },
    )


def download_view(capture_id, token):
    """Unduh satu berkas solver.

    Panitia memakai tautan bertanda tangan dari panel; peserta yang sudah
    login boleh mengunduh berkasnya sendiri (atau berkas timnya). Berkas
    peserta lain tertutup.
    """
    capture = TecartCapture.query.get_or_404(capture_id)
    if not capture.file_path:
        abort(404)

    unlocked = False
    bearer = get_current_user()
    if bearer is not None:
        if bearer.type == "admin":
            unlocked = True
        elif get_config("user_mode") == "teams":
            unlocked = bearer.team_id is not None and bearer.team_id == capture.team_id
        else:
            unlocked = bearer.id == capture.user_id

    if not unlocked:
        abort(403)

    absolute = os.path.join(_run_dir(), capture.file_path.replace("/", os.sep))
    if not os.path.isfile(absolute):
        abort(404)

    response = send_file(
        absolute,
        as_attachment=True,
        download_name=capture.file_name or "solver",
        max_age=0,
    )
    # `max_age=0` saja masih menghasilkan `Cache-Control: no-cache` yang
    # membolehkan penyimpanan; `private, no-store` menutupnya.
    response.headers["Cache-Control"] = "private, no-store"
    return response


# --------------------------------------------------------------------------
# Template override
# --------------------------------------------------------------------------

_CAPTURE_BLOCK = """
{%- set _files = files or [] -%}
{%- set _plain = [] -%}
{%- for _f in _files -%}
  {%- if 'ai_source=' not in _f -%}
    {%- if _plain.append(_f) %}{% endif -%}
  {%- endif -%}
{%- endfor -%}
{%- if _plain -%}
  <div class="challenge-files challenge-modal__files">
    {%- for file in _plain -%}
      {%- set segments = file.split('/') -%}
      {%- set token = file.split('?') | last -%}
      {%- if token -%}
        {%- set filename = segments | last | replace("?" + token, "") -%}
      {%- else -%}
        {%- set filename = segments | last -%}
      {%- endif %}
      <a class="challenge-file" href="{{ file }}" title="{{ filename }}">
        <i class="fas fa-file-download" aria-hidden="true"></i>
        <span>{{ filename }}</span>
      </a>
    {%- endfor %}
  </div>
{%- endif %}
"""

_LABEL_AI_SOURCE = "\n\nAI SOURCE (LINK)\n"
_LABEL_SOLVER = "\n\nSOLVER / SCRIPT\n"


def _current_challenge_type():
    """Tipe challenge yang sedang dirender.

    Filter Jinja hanya menerima satu nilai dari template, jadi tipe challenge
    diambil dari konteks render. Dipakai sebagai cadangan kalau template
    memanggil filter tanpa argumen.
    """
    try:
        from flask import has_request_context

        if has_request_context():
            view_args = request.view_args or {}
            challenge_id = view_args.get("challenge_id")
            if challenge_id is not None:
                found = Challenges.query.filter_by(id=int(challenge_id)).first()
                if found is not None:
                    return found.type
    except Exception:  # noqa: BLE001
        pass
    return None


def _inject_capture_fields(source, challenge=None):
    """Sisipkan dua kolom panitia ke dalam HTML modal challenge.

    Hanya berlaku untuk tipe `tecart`; tipe lain dikembalikan apa adanya
    supaya challenge `standard` tidak ikut berubah.

    Kenapa menempelkan HTML, bukan menimpa berkas tema: `challenges.html`
    (daftar kartu) memuat `challenge.html` milik tema di dalam `<template>`
    dan menyimpannya sebagai string untuk modal. Kalau tipe challenge punya
    `view.html` sendiri, kartu di papan akan berisi markup yang salah.
    Jadi tema tetap menjadi satu-satunya sumber markup modal, dan plugin
    hanya menambahkan dua kolomnya di sini.

    Penanda yang dipakai: id `challenge-submit` (tombol Submit) dan id
    `challenge-input` (kolom flag). Keduanya ada di `challenge.html` tema
    dan di theme core, jadi sisipan ini bekerja di keduanya.
    """
    if not source:
        return source

    from markupsafe import Markup

    # Idempoten: jangan sampai dobel kalau view dirender dua kali.
    if "tecart-capture-fields" in source:
        return Markup(source)

    challenge_type = getattr(challenge, "type", None) or _current_challenge_type()
    if challenge_type != CAPTURE_TYPE:
        return Markup(source)

    label_ai = '<label class="tecart-capture__label" for="tecart-ai-source">%s</label>' % _LABEL_AI_SOURCE
    label_file = '<label class="tecart-capture__label" for="tecart-solver-file">%s</label>' % _LABEL_SOLVER

    fields = (
        '<div class="tecart-capture-fields" id="tecart-capture-fields">'
        + label_ai
        + '<input class="tecart-capture__text" id="tecart-ai-source" type="text" '
        'name="ai_source" maxlength="4096" autocomplete="off" '
        'placeholder="https://... (link percakapan AI kamu)">'
        + '<p class="tecart-capture__hint">'
        "Jika tidak menggunakan AI, lampirkan link referensi / yang relevan"
        "</p>"
        + label_file
        + '<input class="tecart-capture__file" id="tecart-solver-file" type="file" '
        'name="solver_file">'
        + '<p class="tecart-capture__hint">'
        "Jika tidak menggunakan solver/script, Lampirkan Screenshot saat mendapatkan Flag!"
        "</p>"
        + "</div>"
    )

    anchor = 'id="challenge-submit"'
    position = source.find(anchor)
    if position == -1:
        # Tema tanpa tombol Submit: taruh sebelum kolom flag supaya tetap
        # terbaca berurutan.
        position = source.find('id="challenge-input"')
        if position == -1:
            return source
        tag_start = source.rfind("<", 0, position)
        return source[:tag_start] + fields + source[tag_start:]

    element_start = source.rfind("<", 0, position)
    return source[:element_start] + fields + source[element_start:]


def _refresh_edit_views(app):
    """Perbarui `type_data` yang dipakai preview admin.

    `ChallengeList.get` mengirim `type_data` yang membaca direktori template
    Flask dari tabel `app.jinja_env.loader`, bukan dari disk. Karena berkas
    admin plugin baru muncul setelah CTFd start, entri basi itu membuat
    preview hanya menampilkan `view.html` yang salah saat proses pertama.
    """
    try:
        with app.app_context():
            for template_name, attribute in (
                ("plugins/tecart_capture/assets/create.html", "create"),
                ("plugins/tecart_capture/assets/update.html", "update"),
                ("plugins/tecart_capture/assets/view.html", "view"),
                ("challenges/tecart.html", "view"),
            ):
                if template_name in app.jinja_env.loader:
                    continue
                try:
                    app.jinja_env.loader.mapping[template_name] = (
                        "plugins/%s/assets/%s.html"
                        % (PLUGIN_NAME, attribute)
                    )
                except Exception:  # noqa: BLE001
                    app.logger.debug(
                        "[tecart_capture] entri loader %s dilewati", template_name
                    )
    except Exception:  # noqa: BLE001
        app.logger.debug("[tecart_capture] penyegaran entri loader dilewati")


def load(app):
    from .monitoring import load as load_monitoring
    load_monitoring(app)
    # Tabel dibuat di sini, bukan lewat `upgrade()`. Di SQLite `upgrade()`
    # keluar lebih awal (`CTFd/plugins/migrations.py`) dan hanya memanggil
    # `db.create_all()` — sementara `db.create_all()` dipanggil SEBELUM
    # `init_plugins()`, jadi tabel plugin tidak akan pernah dibuat. Jalan ini
    # membuatnya di sini juga; `create_all` aman dipanggil berulang.
    with app.app_context():
        try:
            db.create_all()
        except SQLAlchemyError:
            app.logger.exception("[tecart_capture] gagal membuat tabel")

    # Rute.
    app.add_url_rule(
        "/admin/tecart/captures",
        endpoint="tecart_admin_captures",
        view_func=admins_only(captures_view),
    )
    app.add_url_rule(
        "/admin/tecart/captures.csv",
        endpoint="tecart_admin_captures_csv",
        view_func=admins_only(captures_csv_view),
    )

    # Rute unduhan harus ditambahkan ke blueprint SEBELUM blueprint-nya
    # didaftarkan — `register_blueprint` menyalin aturan yang ada saat itu,
    # jadi aturan yang ditambahkan sesudahnya tidak pernah sampai ke Flask
    # dan `url_for("tecart_capture.download")` menaikkan KeyError.
    TecartCaptureChallenge.blueprint.add_url_rule(
        "/solver/<int:capture_id>/<token>",
        endpoint="download",
        view_func=download_view,
    )
    app.register_blueprint(
        TecartCaptureChallenge.blueprint, url_prefix="/plugins/%s" % PLUGIN_NAME
    )

    # Kolom AI Source + Solver disisipkan ke markup modal yang sudah dirender.
    app.jinja_env.filters["tecart_capture_fields"] = _inject_capture_fields

    CHALLENGE_CLASSES[CAPTURE_TYPE] = TecartCaptureChallenge
    register_plugin_assets_directory(app, base_path="/plugins/%s/assets/" % PLUGIN_NAME)

    _refresh_edit_views(app)
    app.logger.info("[tecart_capture] tipe challenge '%s' terdaftar", CAPTURE_TYPE)
