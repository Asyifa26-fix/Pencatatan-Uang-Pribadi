"""Aplikasi Catatan Keuanganku (Kelompok 4 RPL SI-5A).

Pola arsitektur berlapis (MVC):
  templates/   -> View       (wireframe & mockup)
  controllers/ -> Controller (rute / endpoint per modul SKPL)
  services.py  -> Service    (logika bisnis & validasi)
  models.py    -> Model      (repository / kueri basis data)
"""
import os

from flask import Flask, render_template

from config import Config

from . import db
from .controllers import anggaran, auth, beranda, kategori, laporan, transaksi
from .utils import geser_periode, nama_bulan, rupiah


def create_app(config_class=Config, **overrides):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.config.update(overrides)
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)

    db.init_app(app)
    for modul in (auth, beranda, transaksi, kategori, anggaran, laporan):
        app.register_blueprint(modul.bp)

    app.jinja_env.filters["rupiah"] = rupiah
    app.jinja_env.globals.update(nama_bulan=nama_bulan, geser_periode=geser_periode)

    @app.errorhandler(404)
    def tidak_ditemukan(e):
        return render_template("error.html", pesan="Halaman atau data tidak ditemukan."), 404

    @app.errorhandler(500)
    def galat_server(e):
        # Penanganan kondisi gagal: tampilkan pesan, jangan hentikan layanan.
        return render_template("error.html", pesan="Terjadi gangguan pada server. Coba lagi."), 500

    return app
