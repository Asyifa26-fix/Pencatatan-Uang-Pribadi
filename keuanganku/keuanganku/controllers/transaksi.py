"""Controller modul Transaksi (SKPL-F-02, SKPL-F-07, SKPL-F-08)."""
from datetime import date

from flask import (Blueprint, Response, abort, flash, g, redirect, render_template,
                   request, url_for)

from ..models import CategoryRepository, TransactionRepository
from ..services import TIPE_VALID, TransactionService, ValidationError
from ..utils import ambil_periode
from .auth import login_required

bp = Blueprint("transaksi", __name__, url_prefix="/transaksi")


def _saringan():
    bulan, tahun = ambil_periode(request.args)
    tipe = request.args.get("tipe")
    return {
        "bulan": bulan, "tahun": tahun,
        "tipe": tipe if tipe in TIPE_VALID else None,
        "category_id": request.args.get("kategori", type=int),
        "keyword": (request.args.get("q") or "").strip() or None,
    }


@bp.route("/")
@login_required
def daftar():
    s = _saringan()
    return render_template("transaksi/daftar.html", s=s,
                           rows=TransactionRepository.search(g.user["id"], **s),
                           kategori=CategoryRepository.list_by_user(g.user["id"]))


@bp.route("/ekspor")
@login_required
def ekspor():
    s = _saringan()
    isi = TransactionService.ekspor_csv(TransactionRepository.search(g.user["id"], **s))
    nama_berkas = f"transaksi_{s['tahun']}-{s['bulan']:02d}.csv"
    return Response(isi, mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={nama_berkas}"})


def _form(trx=None):
    kategori = CategoryRepository.list_by_user(g.user["id"])
    if request.method == "POST":
        data = request.form
    elif trx:
        data = {"tipe": trx["tipe"], "jumlah": int(trx["jumlah"]), "category_id": trx["category_id"],
                "tanggal": trx["tanggal"], "catatan": trx["catatan"]}
    else:
        # Tanggal terisi otomatis hari ini (SKPL-F-02) agar pencatatan cepat (SKPL-NF-01).
        data = {"tipe": request.args.get("tipe", "pengeluaran"), "jumlah": "",
                "category_id": "", "tanggal": date.today().isoformat(), "catatan": ""}
    return render_template("transaksi/form.html", trx=trx, data=data, kategori=kategori)


@bp.route("/tambah", methods=["GET", "POST"])
@login_required
def tambah():
    if request.method == "POST":
        try:
            TransactionService.simpan(g.user["id"], request.form)
        except ValidationError as e:
            flash(str(e), "error")
        else:
            flash("Transaksi tersimpan.", "sukses")
            return redirect(url_for("beranda.index"))
    return _form()


@bp.route("/<int:trx_id>/ubah", methods=["GET", "POST"])
@login_required
def ubah(trx_id):
    trx = TransactionRepository.find(g.user["id"], trx_id)
    if trx is None:
        abort(404)  # termasuk bila transaksi milik pengguna lain (SKPL-NF-02)
    if request.method == "POST":
        try:
            TransactionService.simpan(g.user["id"], request.form, trx_id)
        except ValidationError as e:
            flash(str(e), "error")
        else:
            flash("Transaksi diperbarui.", "sukses")
            return redirect(url_for("beranda.index"))
    return _form(trx)


@bp.route("/<int:trx_id>/hapus", methods=["POST"])
@login_required
def hapus(trx_id):
    if TransactionRepository.find(g.user["id"], trx_id) is None:
        abort(404)
    TransactionService.hapus(g.user["id"], trx_id)
    flash("Transaksi dihapus.", "sukses")
    return redirect(url_for("beranda.index"))
