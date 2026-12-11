"""Controller modul Otentikasi & Hak Akses (SKPL-F-01)."""
import functools

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from ..models import UserRepository
from ..services import AuthService, ValidationError

bp = Blueprint("auth", __name__)


@bp.before_app_request
def muat_pengguna():
    user_id = session.get("user_id")
    g.user = UserRepository.find_by_id(user_id) if user_id else None


def login_required(view):
    @functools.wraps(view)
    def dibungkus(**kwargs):
        if g.user is None:
            flash("Silakan masuk terlebih dahulu.", "info")
            return redirect(url_for("auth.login"))
        return view(**kwargs)
    return dibungkus


@bp.route("/masuk", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("beranda.index"))
    if request.method == "POST":
        try:
            user = AuthService.login(request.form.get("email"), request.form.get("password"))
        except ValidationError as e:
            flash(str(e), "error")
        else:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("beranda.index"))
    return render_template("auth/login.html")


@bp.route("/daftar", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("beranda.index"))
    if request.method == "POST":
        f = request.form
        try:
            AuthService.register(f.get("nama"), f.get("email"), f.get("password"),
                                 f.get("konfirmasi"), f.get("saldo_awal"))
        except ValidationError as e:
            flash(str(e), "error")
        else:
            flash("Akun berhasil dibuat. Silakan masuk.", "sukses")
            return redirect(url_for("auth.login"))
    return render_template("auth/register.html")


@bp.route("/keluar", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
