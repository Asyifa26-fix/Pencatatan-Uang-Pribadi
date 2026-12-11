"""Controller modul Laporan Bulanan (SKPL-F-06)."""
from flask import Blueprint, g, render_template, request

from ..services import ReportService
from ..utils import ambil_periode
from .auth import login_required

bp = Blueprint("laporan", __name__, url_prefix="/laporan")


@bp.route("/")
@login_required
def index():
    bulan, tahun = ambil_periode(request.args)
    return render_template("laporan/index.html", bulan=bulan, tahun=tahun,
                           lap=ReportService.laporan(g.user["id"], bulan, tahun))
