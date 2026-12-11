"""Fungsi bantu: format rupiah, nama bulan, dan periode bulan."""
from datetime import date

NAMA_BULAN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]


def rupiah(nilai):
    nilai = int(nilai or 0)
    tanda = "-" if nilai < 0 else ""
    return f"{tanda}Rp {abs(nilai):,}".replace(",", ".")


def nama_bulan(bulan):
    return NAMA_BULAN[int(bulan)]


def parse_rupiah(teks):
    """'1.250.000' atau 'Rp 15000' -> 1250000 / 15000. ValueError bila tidak valid."""
    bersih = str(teks or "").replace("Rp", "").replace(".", "").replace(" ", "").strip()
    if not bersih.isdigit():
        raise ValueError("bukan angka bulat")
    return int(bersih)


def ambil_periode(args):
    hari_ini = date.today()
    try:
        bulan = int(args.get("bulan", hari_ini.month))
        tahun = int(args.get("tahun", hari_ini.year))
    except (TypeError, ValueError):
        return hari_ini.month, hari_ini.year
    if not 1 <= bulan <= 12 or not 2000 <= tahun <= 2100:
        return hari_ini.month, hari_ini.year
    return bulan, tahun


def geser_periode(bulan, tahun, delta):
    indeks = tahun * 12 + (bulan - 1) + delta
    return indeks % 12 + 1, indeks // 12
