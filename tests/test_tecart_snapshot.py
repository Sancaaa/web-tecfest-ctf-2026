#!/usr/bin/env python3
"""
Test scoring "snapshot" pada tipe challenge TECART (plugin tecart_capture).

Test ini berjalan di CTFd sungguhan dengan database sementara yang dibuat
sendiri, jadi TIDAK menyentuh database lomba (`docker compose`) dan aman
dijalankan kapan saja, termasuk di Raspi saat instance warm-up/kompetisi
sedang hidup. Dari folder `WebTecFest/`:

    python tests/test_tecart_snapshot.py             # SQLite in-memory (cepat)
    python tests/test_tecart_snapshot.py --mariadb   # MariaDB 10.11 sementara

Mode `--mariadb` sama dengan database produksi (kompetisi memakai
mariadb:10.11), jadi pakai itu sebagai pemeriksaan terakhir sebelum deploy.
Skrip memanggil `docker run` pada image `ctfd/ctfd:3.8.8` dengan plugin dan
berkas ini di-mount. Di dalam container, berkas yang sama berjalan sebagai
test sungguhan (deteksi lewat env `TECART_SNAPSHOT_INSIDE=1`). Container dan
network sementara dihapus otomatis di akhir.
"""

import os
import subprocess
import sys
import time

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGE = "ctfd/ctfd:3.8.8"
MARIADB_IMAGE = "mariadb:10.11"
DB_NAME = "tecart-snaptest-db"
NET_NAME = "tecart-snaptest-net"
DB_PASSWORD = "snaptest"


def _docker(*args, **kwargs):
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    return subprocess.run(["docker", *args], env=env, **kwargs)


def _start_mariadb():
    """Jalankan MariaDB sementara dan tunggu siap. Mengembalikan URL dasar."""
    _docker("network", "create", NET_NAME, stdout=subprocess.DEVNULL)
    _docker(
        "run", "-d", "--rm", "--name", DB_NAME, "--network", NET_NAME,
        "-e", "MARIADB_ROOT_PASSWORD=" + DB_PASSWORD,
        MARIADB_IMAGE,
        "--character-set-server=utf8mb4", "--collation-server=utf8mb4_unicode_ci",
        stdout=subprocess.DEVNULL, check=True,
    )
    for _ in range(90):
        ping = _docker(
            "exec", DB_NAME, "mariadb", "-uroot", "-p" + DB_PASSWORD,
            "-e", "select 1", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if ping.returncode == 0:
            return "mysql+pymysql://root:%s@%s" % (DB_PASSWORD, DB_NAME)
        time.sleep(2)
    raise SystemExit("MariaDB sementara tidak kunjung siap")


def _stop_mariadb():
    _docker("rm", "-f", DB_NAME, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _docker("network", "rm", NET_NAME, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def launch_in_docker(use_mariadb=False):
    plugin = os.path.join(PROJECT_ROOT, "CTFd", "plugins", "tecart_capture")
    theme = os.path.join(PROJECT_ROOT, "CTFd", "themes", "tecart")
    me = os.path.abspath(__file__)
    cmd = [
        "run", "--rm",
        "-e", "TECART_SNAPSHOT_INSIDE=1",
        "-e", "PYTHONDONTWRITEBYTECODE=1",
        "-e", "PYTHONPATH=/opt/CTFd",
        "-v", plugin + ":/opt/CTFd/CTFd/plugins/tecart_capture:ro",
        # Tema ikut dipasang: modal dan profil dirender oleh templatenya.
        "-v", theme + ":/opt/CTFd/CTFd/themes/tecart:ro",
        "-v", me + ":/opt/tecart_test/test_tecart_snapshot.py:ro",
        "--entrypoint", "python",
        "-w", "/opt/CTFd",
    ]
    try:
        if use_mariadb:
            base = _start_mariadb()
            cmd += ["--network", NET_NAME, "-e", "TECART_TEST_DB_URL=" + base]
        cmd += [IMAGE, "/opt/tecart_test/test_tecart_snapshot.py"]
        return _docker(*cmd).returncode
    finally:
        if use_mariadb:
            _stop_mariadb()


if not os.environ.get("TECART_SNAPSHOT_INSIDE"):
    if __name__ == "__main__":
        sys.exit(launch_in_docker(use_mariadb="--mariadb" in sys.argv[1:]))
    raise SystemExit("Jalankan: python tests/test_tecart_snapshot.py [--mariadb]")


# ==========================================================================
# Di bawah ini hanya berjalan DI DALAM container CTFd.
# ==========================================================================

import io  # noqa: E402
import tempfile  # noqa: E402
import traceback  # noqa: E402

from flask.testing import FlaskClient  # noqa: E402
from werkzeug.datastructures import Headers  # noqa: E402

from CTFd import create_app  # noqa: E402
from CTFd.cache import cache  # noqa: E402
from CTFd.config import TestingConfig  # noqa: E402
from CTFd.models import Awards, Challenges, Solves, Submissions, Users, db  # noqa: E402


class Client(FlaskClient):
    """Menambahkan header CSRF otomatis untuk request JSON, seperti test CTFd."""

    def open(self, *args, **kwargs):
        if kwargs.get("json") is not None or kwargs.pop("csrf", False):
            with self.session_transaction() as sess:
                headers = kwargs.pop("headers", Headers())
                if isinstance(headers, dict):
                    headers = Headers(headers)
                headers.extend(Headers({"CSRF-Token": sess.get("nonce")}))
                kwargs["headers"] = headers
        return super().open(*args, **kwargs)


class Cfg(TestingConfig):
    SAFE_MODE = False
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    UPLOAD_FOLDER = tempfile.mkdtemp()
    LOG_FOLDER = tempfile.mkdtemp()
    APPLICATION_ROOT = "/"


def make_app(user_mode="users"):
    base = os.environ.get("TECART_TEST_DB_URL")
    if base:
        # Satu database per mode (users / teams), dibuat otomatis oleh CTFd.
        Cfg.SQLALCHEMY_DATABASE_URI = "%s/ctfd_%s?charset=utf8mb4" % (base, user_mode)
    app = create_app(Cfg)
    app.test_client_class = Client
    with app.app_context():
        with app.test_client() as c:
            c.get("/setup")
            with c.session_transaction() as s:
                nonce = s.get("nonce")
            c.post("/setup", data={
                "ctf_name": "T", "ctf_description": "T", "name": "admin",
                "email": "admin@example.com", "password": "password",
                "user_mode": user_mode, "nonce": nonce, "ctf_theme": "tecart",
            })
    return app


def reset_ratelimit(app):
    """CTFd membatasi /register, /login, dan attempt per IP lewat kunci `rl:*`.

    Hanya kunci itu yang dihapus: session juga tersimpan di cache, jadi
    `cache.clear()` akan me-logout semua client.
    """
    with app.app_context():
        store = cache.cache._cache
        for key in [k for k in store if str(k).startswith("rl")]:
            del store[key]


def register(app, name):
    reset_ratelimit(app)
    with app.app_context(), app.test_client() as c:
        c.get("/register")
        with c.session_transaction() as s:
            nonce = s.get("nonce")
        c.post("/register", data={
            "name": name, "email": name + "@example.com",
            "password": "password", "nonce": nonce,
        })


def login(app, name):
    reset_ratelimit(app)
    c = app.test_client()
    c.get("/login")
    with c.session_transaction() as s:
        nonce = s.get("nonce")
    c.post("/login", data={"name": name, "password": "password", "nonce": nonce})
    return c


def make_challenge(admin, name, **extra):
    body = {"name": name, "category": "Misc", "description": "d", "value": 100,
            "state": "visible", "type": "tecart"}
    body.update(extra)
    r = admin.post("/api/v1/challenges", json=body)
    assert r.status_code == 200 and r.get_json()["success"], r.get_json()
    cid = r.get_json()["data"]["id"]
    r = admin.post("/api/v1/flags", json={"challenge_id": cid, "content": "FLAG",
                                          "type": "static"})
    assert r.get_json()["success"], r.get_json()
    return cid


def submit(client, cid, flag="FLAG", ai="https://chat.example/1", with_file=True):
    data = {"challenge_id": str(cid), "submission": flag, "ai_source": ai}
    if with_file:
        data["solver_file"] = (io.BytesIO(b"print(1)"), "solve.py")
    reset_ratelimit(client.application)
    with client.session_transaction() as sess:
        data["nonce"] = sess.get("nonce")  # form multipart: nonce ada di body
    r = client.post("/api/v1/challenges/attempt", data=data,
                    content_type="multipart/form-data")
    body = r.get_json()
    assert body and "data" in body, (r.status_code, body)
    return body["data"]["status"]


def score(app, name):
    with app.app_context():
        return Users.query.filter_by(name=name).first().get_score(admin=True)


def listed_value(client, cid):
    r = client.get("/api/v1/challenges")
    for item in r.get_json()["data"]:
        if item["id"] == cid:
            return item["value"]
    raise AssertionError("challenge %s tidak ada di daftar" % cid)


def detail_value(client, cid):
    return client.get("/api/v1/challenges/%d" % cid).get_json()["data"]["value"]


# --------------------------------------------------------------------------
# Test
# --------------------------------------------------------------------------

TESTS = []


def test(fn):
    TESTS.append(fn)
    return fn


@test
def snapshot_dikunci_per_solver(app, admin):
    cid = make_challenge(admin, "snap")
    r = admin.patch("/api/v1/challenges/%d" % cid, json={
        "function": "snapshot", "initial": 500, "decay": 50, "minimum": 100})
    assert r.get_json()["success"], r.get_json()
    with app.app_context():
        c = Challenges.query.get(cid)
        assert c.function == "snapshot" and c.value == 0, (c.function, c.value)

    for i in range(1, 13):
        register(app, "snap%d" % i)
    expected = [500, 450, 400, 350, 300, 250, 200, 150, 100, 100, 100, 100]
    viewer = login(app, "snap1")
    assert listed_value(viewer, cid) == 500
    assert detail_value(viewer, cid) == 500

    for i, want in enumerate(expected, start=1):
        client = login(app, "snap%d" % i)
        assert submit(client, cid) == "correct", "solver %d" % i
        assert score(app, "snap%d" % i) == want, (i, score(app, "snap%d" % i), want)
        if i == 1:
            assert listed_value(viewer, cid) == 450  # tampilan: untuk solver berikutnya

    # inti permintaan: solver pertama tetap 500 walau banyak yang solve sesudahnya
    assert score(app, "snap1") == 500
    assert score(app, "snap2") == 450
    assert listed_value(viewer, cid) == 100  # tertahan di minimum
    assert detail_value(viewer, cid) == 100
    # solve dobel tidak menambah poin
    assert score(app, "snap1") == 500
    submit(login(app, "snap1"), cid)
    assert score(app, "snap1") == 500


@test
def static_tetap_100_untuk_semua(app, admin):
    cid = make_challenge(admin, "sanity", value=100)  # function bawaan: static
    for i in range(1, 4):
        register(app, "san%d" % i)
    for i in range(1, 4):
        assert submit(login(app, "san%d" % i), cid) == "correct"
        assert score(app, "san%d" % i) == 100
    assert listed_value(login(app, "san1"), cid) == 100
    with app.app_context():
        assert Awards.query.filter_by(category="snapshot", name="Solve: sanity").count() == 0


@test
def tidak_bisa_ganti_mode_setelah_ada_solve(app, admin):
    cid = make_challenge(admin, "lock")
    admin.patch("/api/v1/challenges/%d" % cid, json={
        "function": "snapshot", "initial": 500, "decay": 50, "minimum": 100})
    register(app, "lock1")
    assert submit(login(app, "lock1"), cid) == "correct"
    r = admin.patch("/api/v1/challenges/%d" % cid, json={"function": "static", "value": 100})
    assert not r.get_json()["success"], r.get_json()
    # mengubah parameter (tanpa ganti mode) tetap boleh dan tidak mengubah poin lama
    r = admin.patch("/api/v1/challenges/%d" % cid, json={"function": "snapshot", "decay": 25})
    assert r.get_json()["success"], r.get_json()
    assert score(app, "lock1") == 500


@test
def validasi_parameter(app, admin):
    cid = make_challenge(admin, "valid")
    r = admin.patch("/api/v1/challenges/%d" % cid, json={
        "function": "snapshot", "initial": 50, "decay": 10, "minimum": 100})
    assert not r.get_json()["success"], r.get_json()
    r = admin.patch("/api/v1/challenges/%d" % cid, json={
        "function": "snapshot", "initial": 500, "decay": -1, "minimum": 100})
    assert not r.get_json()["success"], r.get_json()
    with app.app_context():
        assert Challenges.query.get(cid).function == "static"


@test
def snapshot_dari_pembuatan_lewat_api(app, admin):
    cid = make_challenge(admin, "born", function="snapshot", initial=300,
                         decay=100, minimum=150)
    with app.app_context():
        c = Challenges.query.get(cid)
        assert (c.function, c.value, c.initial, c.decay, c.minimum) == (
            "snapshot", 0, 300, 100, 150)
    for i in range(1, 5):
        register(app, "born%d" % i)
    got = []
    for i in range(1, 5):
        assert submit(login(app, "born%d" % i), cid) == "correct"
        got.append(score(app, "born%d" % i))
    assert got == [300, 200, 150, 150], got


@test
def hapus_solve_menghapus_poin(app, admin):
    cid = make_challenge(admin, "del")
    admin.patch("/api/v1/challenges/%d" % cid, json={
        "function": "snapshot", "initial": 500, "decay": 50, "minimum": 100})
    register(app, "del1")
    register(app, "del2")
    assert submit(login(app, "del1"), cid) == "correct"
    assert submit(login(app, "del2"), cid) == "correct"
    assert (score(app, "del1"), score(app, "del2")) == (500, 450)
    with app.app_context():
        solve_id = Solves.query.join(Users, Solves.user_id == Users.id).filter(
            Users.name == "del1", Solves.challenge_id == cid).first().id
    assert admin.delete("/api/v1/submissions/%d" % solve_id, json={}).get_json()["success"]
    assert (score(app, "del1"), score(app, "del2")) == (0, 450)


@test
def admin_tandai_benar_mendapat_poin_snapshot(app, admin):
    cid = make_challenge(admin, "mark")
    admin.patch("/api/v1/challenges/%d" % cid, json={
        "function": "snapshot", "initial": 500, "decay": 50, "minimum": 100})
    register(app, "mark1")
    register(app, "mark2")
    assert submit(login(app, "mark1"), cid) == "correct"
    assert submit(login(app, "mark2"), cid, flag="SALAH") == "incorrect"
    with app.app_context():
        sub = Submissions.query.filter_by(challenge_id=cid, type="incorrect").first()
        sub_id = sub.id
    r = admin.patch("/api/v1/submissions/%d" % sub_id, json={"type": "correct"})
    assert r.get_json()["success"], r.get_json()
    assert score(app, "mark2") == 450
    # tandai kembali salah -> poin hilang
    with app.app_context():
        solve_id = Solves.query.filter_by(challenge_id=cid, user_id=Users.query.filter_by(
            name="mark2").first().id).first().id
    r = admin.patch("/api/v1/submissions/%d" % solve_id, json={"type": "incorrect"})
    assert r.get_json()["success"], r.get_json()
    assert score(app, "mark2") == 0


@test
def hapus_challenge_membersihkan_award(app, admin):
    cid = make_challenge(admin, "gone")
    admin.patch("/api/v1/challenges/%d" % cid, json={
        "function": "snapshot", "initial": 500, "decay": 50, "minimum": 100})
    register(app, "gone1")
    assert submit(login(app, "gone1"), cid) == "correct"
    assert score(app, "gone1") == 500
    assert admin.delete("/api/v1/challenges/%d" % cid, json={}).get_json()["success"]
    assert score(app, "gone1") == 0
    with app.app_context():
        assert Awards.query.filter_by(name="Solve: gone").count() == 0


@test
def form_admin_menampilkan_opsi_snapshot(app, admin):
    cid = make_challenge(admin, "form", function="snapshot", initial=500,
                         decay=50, minimum=100)
    html = admin.get("/admin/challenges/%d" % cid).get_data(as_text=True)
    assert 'value="snapshot" selected' in html, "opsi snapshot tidak terpilih di form"
    assert "Static" in html and "Linear" in html
    assert "/plugins/tecart_capture/assets/js/update.js" in html


@test
def form_new_mengirim_payload_seperti_js_admin(app, admin):
    """/admin/challenges/new: form di-serialize JSON, angka berupa string."""
    types = admin.get("/api/v1/challenges/types").get_json()["data"]
    create_html = types["tecart"]["create"]
    assert "tecart-function" in create_html and 'value="snapshot"' in create_html
    assert 'value="static"' in create_html

    base = {"name": "viaform", "category": "Misc", "description": "d",
            "state": "hidden", "type": "tecart"}
    # Snapshot (default form): Value tidak dikirim.
    r = admin.post("/api/v1/challenges", json=dict(
        base, function="snapshot", initial="500", decay="50", minimum="100"))
    assert r.get_json()["success"], r.get_json()
    cid = r.get_json()["data"]["id"]
    with app.app_context():
        c = Challenges.query.get(cid)
        assert (c.type, c.function, c.value, c.initial, c.decay, c.minimum) == (
            "tecart", "snapshot", 0, 500, 50, 100), (
            c.type, c.function, c.value, c.initial, c.decay, c.minimum)
    # Static: Value dikirim, Initial/Decay/Minimum tidak.
    r = admin.post("/api/v1/challenges", json=dict(
        base, name="viaform-static", function="static", value="100"))
    assert r.get_json()["success"], r.get_json()
    cid2 = r.get_json()["data"]["id"]
    with app.app_context():
        c = Challenges.query.get(cid2)
        assert (c.function, c.value) == ("static", 100), (c.function, c.value)


@test
def validasi_wajib_ai_source_dan_file_tetap_jalan(app, admin):
    cid = make_challenge(admin, "strict")
    register(app, "strict1")
    c = login(app, "strict1")
    assert submit(c, cid, ai="") == "incorrect"
    assert submit(c, cid, with_file=False) == "incorrect"
    assert score(app, "strict1") == 0


def view_points(client, cid):
    """Angka yang tampil di modal: isi HTML `view`, bukan JSON `value`."""
    import re
    view = client.get("/api/v1/challenges/%d" % cid).get_json()["data"]["view"]
    m = re.search(r'challenge-modal__value">\s*<span>\s*(\d+)\s*</span>', view)
    i = view.find("challenge-value")
    assert m, "angka poin tidak ditemukan di modal: %r" % view[max(0, i - 20):i + 200]
    return int(m.group(1))


@test
def modal_dan_profil_menampilkan_poin_sebenarnya(app, admin):
    snap = make_challenge(admin, "modalsnap")
    admin.patch("/api/v1/challenges/%d" % snap, json={
        "function": "snapshot", "initial": 500, "decay": 50, "minimum": 100})
    stat = make_challenge(admin, "modalstat", value=100)
    register(app, "mod1")
    register(app, "mod2")
    c1, c2 = login(app, "mod1"), login(app, "mod2")

    # Sebelum ada solve: modal snapshot menampilkan 500 (bukan 0), static 100.
    assert view_points(c1, snap) == 500
    assert view_points(c1, stat) == 100

    assert submit(c1, snap) == "correct"
    assert submit(c1, stat) == "correct"
    # Untuk solver berikutnya: 450. Static tetap 100.
    assert view_points(c2, snap) == 450
    assert view_points(c2, stat) == 100

    # Profil publik mod1: solve snapshot menampilkan poin terkunci 500.
    with app.app_context():
        uid = Users.query.filter_by(name="mod1").first().id
    assert submit(c2, snap) == "correct"
    html = c2.get("/users/%d" % uid).get_data(as_text=True)
    assert "500 EXP" in html and "100 EXP" in html, "poin solve di profil salah"
    assert ">0 EXP<" not in html.replace(" ", "").replace("\n", "")


def team_mode(app, admin):
    """Lomba sebenarnya per tim: urutan dan poin dihitung per tim, bukan per user."""
    cid = make_challenge(admin, "team")
    admin.patch("/api/v1/challenges/%d" % cid, json={
        "function": "snapshot", "initial": 500, "decay": 50, "minimum": 100})
    clients = []
    for i in range(1, 4):
        register(app, "tm%d" % i)
        c = login(app, "tm%d" % i)
        c.get("/teams/new")
        with c.session_transaction() as sess:
            nonce = sess.get("nonce")
        r = c.post("/teams/new", data={"name": "team%d" % i, "password": "password",
                                       "nonce": nonce})
        assert r.status_code == 302, r.status_code
        clients.append(c)
    from CTFd.models import Teams
    for i, c in enumerate(clients, start=1):
        assert submit(c, cid) == "correct"
    with app.app_context():
        got = [Teams.query.filter_by(name="team%d" % i).first().get_score(admin=True)
               for i in range(1, 4)]
    assert got == [500, 450, 400], got
    # tampilan daftar untuk tim berikutnya
    assert listed_value(clients[0], cid) == 350


def main():
    app = make_app()
    admin = login(app, "admin")
    failed = 0
    for fn in TESTS:
        try:
            fn(app, admin)
            print("PASS  %s" % fn.__name__)
        except Exception:  # noqa: BLE001
            failed += 1
            print("FAIL  %s" % fn.__name__)
            traceback.print_exc()
    total = len(TESTS)
    try:
        team_app = make_app("teams")
        team_mode(team_app, login(team_app, "admin"))
        print("PASS  team_mode")
    except Exception:  # noqa: BLE001
        failed += 1
        print("FAIL  team_mode")
        traceback.print_exc()
    total += 1
    print("\n%d test, %d gagal" % (total, failed))
    sys.exit(1 if failed else 0)


main()
