"""Controller halaman Beranda (SKPL-F-04 saldo, ringkasan bulan, peringatan anggaran)."""
from flask import Blueprint, g, render_template, request

from ..models import TransactionRepository
from ..services import BudgetService, SaldoService
from ..utils import ambil_periode
from .auth import login_required

bp = Blueprint("beranda", __name__)


@bp.route("/")
@login_required
def index():
    bulan, tahun = ambil_periode(request.args)
    uid = g.user["id"]
    return render_template(
        "beranda.html", bulan=bulan, tahun=tahun,
        saldo=SaldoService.saldo_terkini(g.user),
        total=TransactionRepository.totals(uid, bulan, tahun),
        peringatan=BudgetService.peringatan(uid, bulan, tahun),
        rows=TransactionRepository.search(uid, bulan=bulan, tahun=tahun, limit=5),
    )
