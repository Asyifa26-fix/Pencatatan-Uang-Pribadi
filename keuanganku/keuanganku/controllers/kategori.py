"""Controller modul Kelola Kategori (SKPL-F-03)."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..models import CategoryRepository
from ..services import TIPE_VALID, CategoryService, ValidationError
from .auth import login_required

bp = Blueprint("kategori", __name__, url_prefix="/kategori")


@bp.route("/")
@login_required
def index():
    tipe = request.args.get("tipe")
    tipe = tipe if tipe in TIPE_VALID else "pengeluaran"
    return render_template("kategori/index.html", tipe=tipe,
                           kategori=CategoryRepository.list_by_user(g.user["id"], tipe))


def _jalankan(aksi, pesan_sukses, tipe):
    try:
        aksi()
    except ValidationError as e:
        flash(str(e), "error")
    else:
        flash(pesan_sukses, "sukses")
    return redirect(url_for("kategori.index", tipe=tipe))


@bp.route("/tambah", methods=["POST"])
@login_required
def tambah():
    f = request.form
    return _jalankan(lambda: CategoryService.tambah(g.user["id"], f.get("nama"), f.get("tipe")),
                     "Kategori ditambahkan.", f.get("tipe"))


@bp.route("/<int:category_id>/ubah", methods=["POST"])
@login_required
def ubah(category_id):
    return _jalankan(lambda: CategoryService.ubah(g.user["id"], category_id, request.form.get("nama")),
                     "Kategori diperbarui.", request.form.get("tipe"))


@bp.route("/<int:category_id>/hapus", methods=["POST"])
@login_required
def hapus(category_id):
    return _jalankan(lambda: CategoryService.hapus(g.user["id"], category_id),
                     "Kategori dihapus.", request.form.get("tipe"))
