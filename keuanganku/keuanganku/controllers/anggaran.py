"""Controller modul Anggaran Bulanan (SKPL-F-05)."""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from ..models import CategoryRepository
from ..services import BudgetService, ValidationError
from ..utils import ambil_periode
from .auth import login_required

bp = Blueprint("anggaran", __name__, url_prefix="/anggaran")


@bp.route("/")
@login_required
def index():
    bulan, tahun = ambil_periode(request.args)
    return render_template("anggaran/index.html", bulan=bulan, tahun=tahun,
                           anggaran=BudgetService.ringkasan(g.user["id"], bulan, tahun),
                           kategori=CategoryRepository.list_by_user(g.user["id"], "pengeluaran"))


@bp.route("/atur", methods=["POST"])
@login_required
def atur():
    bulan, tahun = ambil_periode(request.form)
    try:
        BudgetService.atur(g.user["id"], request.form, bulan, tahun)
    except ValidationError as e:
        flash(str(e), "error")
    else:
        flash("Anggaran disimpan.", "sukses")
    return redirect(url_for("anggaran.index", bulan=bulan, tahun=tahun))


@bp.route("/<int:budget_id>/hapus", methods=["POST"])
@login_required
def hapus(budget_id):
    bulan, tahun = ambil_periode(request.form)
    BudgetService.hapus(g.user["id"], budget_id)
    flash("Anggaran dihapus.", "sukses")
    return redirect(url_for("anggaran.index", bulan=bulan, tahun=tahun))
