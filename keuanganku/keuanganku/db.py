"""Koneksi basis data SQLite (satu koneksi per permintaan)."""
import sqlite3

import click
from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")  # aktifkan Foreign Key
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))


@click.command("init-db")
def init_db_command():
    """Membuat ulang seluruh tabel (data lama terhapus)."""
    init_db()
    click.echo("Basis data berhasil dibuat.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    # Buat tabel otomatis saat aplikasi pertama kali dijalankan.
    with app.app_context():
        ada = get_db().execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
        ).fetchone()
        if ada is None:
            init_db()
