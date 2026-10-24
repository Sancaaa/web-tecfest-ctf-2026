"""TECART — tambahan kecil untuk tema.

Dua tugas plugin ini:

  1. Menyediakan `current_year` dan `scoreboard_frozen` di semua template.
     Footer memakai yang pertama untuk baris hak cipta; spanduk freeze
     memakai yang kedua.
  2. Menyemai halaman statis (Rules, About, Contact, Privacy Policy) ke
     tabel `pages` saat pertama kali dijalankan.

Kenapa `current_year` lewat plugin dan bukan `now()`:

  Jinja menyediakan `now()` lewat ekstensi milik Flask, dan CTFd memasang
  sandbox pada environment Jinja-nya (lihat jinja2/sandbox.py pada traceback).
  Di sandbox itu `now` tidak terdaftar sebagai global yang aman, sehingga
  `{{ now().year }}` melempar UndefinedError — dan karena footer dipakai
  halaman error juga, satu kesalahan ini membuat SELURUH situs balas 500.

  Menambahkan global lewat plugin jauh lebih aman: nilainya dihitung di
  Python dan disuntikkan sebagai data biasa, tanpa memanggil apa pun dari
  dalam template.

Alasan yang sama berlaku untuk `scoreboard_frozen`. Menghitungnya di template
tidak mungkin (tidak ada akses ke waktu sekarang), dan menghitungnya di
JavaScript justru salah: jam perangkat peserta bisa keliru, dan spanduknya
akan berkedip muncul setelah halaman selesai dimuat.
"""

import datetime
import logging
import time

from CTFd.cache import clear_pages
from CTFd.models import Pages, db
from CTFd.plugins import register_plugin_assets_directory
from CTFd.utils.config import get_config
from CTFd.utils.config.pages import get_page

from .pages_content import DEFAULT_PAGES, INDEX_FALLBACK_CONTENT

logger = logging.getLogger(__name__)


def _is_scoreboard_frozen():
    """Apakah waktu pembekuan papan skor sudah terlewat.

    `freeze` di CTFd adalah WAKTU, bukan saklar. Ia dianggap aktif begitu
    waktu sekarang melewatinya — sebelum itu skor masih berjalan normal dan
    spanduk akan menyesatkan. Perbandingan ini meniru cara core sendiri
    memutuskan (CTFd/models/__init__.py, yang menyaring solve dengan
    `Solves.date < datetime.utcfromtimestamp(freeze)`).

    Nilai kembalian selalu bool. Fungsi ini dipanggil dari context processor
    yang berjalan di SETIAP halaman — termasuk halaman error — jadi satu
    exception di sini akan membuat seluruh situs balas 500. Karena itu
    seluruh isinya dibungkus try/except.
    """
    try:
        freeze = get_config("freeze")
        if not freeze:
            return False
        return time.time() >= int(freeze)
    except Exception:
        # Nilai `freeze` yang tidak bisa diubah jadi int (mis. teks) atau
        # kegagalan baca config tidak boleh menjatuhkan situs.
        logger.exception("TECART: gagal menghitung status freeze")
        return False


def _seed_pages(app):
    """Buat halaman statis yang belum ada.

    Bersifat INSERT-ONLY. Baris yang sudah ada sengaja tidak disentuh, karena
    panitia akan menyunting isinya lewat panel admin dan suntingan itu tidak
    boleh hilang setiap kali container di-restart.
    """
    try:
        with app.app_context():
            created = []

            for page in DEFAULT_PAGES:
                if get_page(page["route"]) is None:
                    # `Pages` adalah model SQLAlchemy biasa — tidak punya
                    # `create()` seperti BaseChallenge. Jadi cukup tambahkan
                    # ke sesi lalu commit.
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

            # Baris `index` sudah ada sejak CTFd pertama diinisialisasi dan
            # biasanya masih berisi placeholder bawaan. Ia tidak boleh
            # dihapus — `get_page("index")` yang mengembalikan None membuat
            # rute `/` langsung 404 sebelum template tema sempat jalan.
            #
            # Sengaja memakai query mentah, bukan get_page(): fungsi itu
            # di-memoize, jadi pada boot pertama ia bisa mengembalikan salinan
            # lama dari cache dan placeholder-nya tidak pernah tergantikan.
            index_page = Pages.query.filter_by(route="index").first()
            if index_page is not None and "A cool CTF platform" in (
                index_page.content or ""
            ):
                index_page.content = INDEX_FALLBACK_CONTENT
                index_page.format = "markdown"
                created.append("index (konten diganti)")

            if created:
                # Satu commit untuk kedua jenis perubahan. Jangan taruh commit
                # di dalam cabang `index` saja — kalau tidak, perubahannya
                # hanya hidup di memori sesi dan hilang saat request selesai.
                db.session.commit()

                # get_page()/get_pages() di-memoize, dan clear_pages() hanya
                # dipanggil dari tiga endpoint API Pages. Tanpa baris ini,
                # halaman yang baru disemai tidak akan terlihat sampai cache
                # kebetulan kedaluwarsa.
                clear_pages()
                logger.info("TECART: halaman disemai — %s", ", ".join(created))
    except Exception:
        # load(app) dipanggil saat inisialisasi aplikasi; exception di sini
        # bisa membuat CTFd gagal start. Kegagalan menyemai halaman tidak
        # boleh sedramatis itu — halaman akan dicoba lagi saat boot berikutnya.
        logger.exception("TECART: gagal menyemai halaman statis")


def load(app):
    @app.context_processor
    def inject_globals():
        return {
            "current_year": datetime.datetime.now().year,
            "scoreboard_frozen": _is_scoreboard_frozen(),
        }

    _seed_pages(app)

    # Tidak ada aset statis untuk plugin ini; pemanggilan di bawah hanya
    # menegaskan bahwa folder assets memang tidak dipakai.
    register_plugin_assets_directory(app, base_path="/plugins/tecart_extras/assets/")
