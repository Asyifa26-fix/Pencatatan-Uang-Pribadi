"""Konfigurasi aplikasi Catatan Keuanganku."""
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Ganti lewat variabel lingkungan SECRET_KEY pada lingkungan produksi.
    SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-kunci-rahasia-ini")
    DATABASE = os.environ.get(
        "DATABASE", os.path.join(BASE_DIR, "instance", "keuanganku.db")
    )
    # SKPL-NF-02: cookie sesi hanya dikirim lewat HTTPS saat produksi.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = os.environ.get("FLASK_ENV") == "production"
