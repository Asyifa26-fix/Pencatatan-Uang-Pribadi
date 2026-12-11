"""Lapisan Service: logika bisnis dan validasi input sesuai SKPL Bab 3.

Controller hanya memanggil service; service memanggil repository.
Dengan begitu perubahan tampilan tidak menyentuh perhitungan uang.
"""
import calendar
import csv
import io
import re
from datetime import date

from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db
from .models import (BudgetRepository, CategoryRepository,
                     TransactionRepository, UserRepository)
from .utils import parse_rupiah, rupiah

TIPE_VALID = ("pemasukan", "pengeluaran")
BATAS_PERINGATAN = 0.8  # SKPL-F-05: peringatan saat pengeluaran mencapai 80%
JUMLAH_MAKS = 999_999_999_999
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class ValidationError(Exception):
    """Kesalahan input yang pesannya aman ditampilkan ke pengguna."""


def _nominal(teks, nama_isian, boleh_nol=False):
    try:
        nilai = parse_rupiah(teks)
    except ValueError:
        raise ValidationError(f"{nama_isian} harus berupa angka bulat, contoh 15000.")
    if nilai > JUMLAH_MAKS:
        raise ValidationError(f"{nama_isian} terlalu besar.")
    if nilai == 0 and not boleh_nol:
        raise ValidationError(f"{nama_isian} harus lebih dari 0.")
    return nilai


def _commit_atau_batal(fungsi):
    db = get_db()
    try:
        hasil = fungsi()
        db.commit()
        return hasil
    except Exception:
        db.rollback()
        raise


# ---------- SKPL-F-01: Registrasi dan Masuk Akun ----------
class AuthService:
    @staticmethod
    def register(nama, email, password, konfirmasi, saldo_awal):
        nama, email = (nama or "").strip(), (email or "").strip().lower()
        if not nama or len(nama) > 100:
            raise ValidationError("Nama wajib diisi (maksimal 100 karakter).")
        if not EMAIL_RE.match(email) or len(email) > 100:
            raise ValidationError("Format email tidak valid.")
        if len(password or "") < 8:
            raise ValidationError("Kata sandi minimal 8 karakter.")
        if password != konfirmasi:
            raise ValidationError("Konfirmasi kata sandi tidak sama.")
        saldo = _nominal(saldo_awal or "0", "Saldo awal", boleh_nol=True)
        if UserRepository.find_by_email(email):
            raise ValidationError("Email sudah terdaftar.")

        def simpan():
            # SKPL-NF-02: kata sandi disimpan dalam bentuk hash.
            user_id = UserRepository.create(nama, email, generate_password_hash(password), saldo)
            CategoryRepository.seed_defaults(user_id)
            return user_id
        return _commit_atau_batal(simpan)

    @staticmethod
    def login(email, password):
        email = (email or "").strip().lower()
        if not email or not password:
            raise ValidationError("Email dan kata sandi wajib diisi.")
        user = UserRepository.find_by_email(email)
        if user is None or not check_password_hash(user["password_hash"], password):
            raise ValidationError("Email atau kata sandi salah.")
        return user


# ---------- SKPL-F-02: Pencatatan Transaksi ----------
class TransactionService:
    @staticmethod
    def validasi(user_id, form):
        tipe = form.get("tipe")
        if tipe not in TIPE_VALID:
            raise ValidationError("Jenis transaksi tidak valid.")
        jumlah = _nominal(form.get("jumlah"), "Jumlah")
        try:
            category_id = int(form.get("category_id") or 0)
        except ValueError:
            category_id = 0
        kategori = CategoryRepository.find(user_id, category_id)
        if kategori is None or kategori["tipe"] != tipe:
            raise ValidationError("Pilih kategori yang sesuai dengan jenis transaksi.")
        tanggal = (form.get("tanggal") or "").strip() or date.today().isoformat()
        try:
            tanggal = date.fromisoformat(tanggal).isoformat()
        except ValueError:
            raise ValidationError("Format tanggal tidak valid.")
        catatan = (form.get("catatan") or "").strip()
        if len(catatan) > 255:
            raise ValidationError("Catatan maksimal 255 karakter.")
        return category_id, jumlah, tanggal, catatan or None

    @classmethod
    def simpan(cls, user_id, form, trx_id=None):
        data = cls.validasi(user_id, form)
        if trx_id:
            _commit_atau_batal(lambda: TransactionRepository.update(user_id, trx_id, *data))
        else:
            _commit_atau_batal(lambda: TransactionRepository.create(user_id, *data))

    @staticmethod
    def hapus(user_id, trx_id):
        _commit_atau_batal(lambda: TransactionRepository.delete(user_id, trx_id))

    @staticmethod
    def ekspor_csv(rows):
        """SKPL-F-08: daftar transaksi hasil penyaringan dalam format CSV."""
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["Tanggal", "Jenis", "Kategori", "Jumlah", "Catatan"])
        for t in rows:
            writer.writerow([t["tanggal"], t["tipe"], t["kategori"], int(t["jumlah"]), t["catatan"] or ""])
        return "\ufeff" + buffer.getvalue()  # BOM agar huruf terbaca benar di Excel


# ---------- SKPL-F-03: Pengelolaan Kategori ----------
class CategoryService:
    @staticmethod
    def _nama_valid(nama):
        nama = (nama or "").strip()
        if not nama or len(nama) > 50:
            raise ValidationError("Nama kategori wajib diisi (maksimal 50 karakter).")
        return nama

    @classmethod
    def tambah(cls, user_id, nama, tipe):
        nama = cls._nama_valid(nama)
        if tipe not in TIPE_VALID:
            raise ValidationError("Jenis kategori tidak valid.")
        if CategoryRepository.find_by_name(user_id, nama, tipe):
            raise ValidationError(f"Kategori {nama} sudah ada.")
        _commit_atau_batal(lambda: CategoryRepository.create(user_id, nama, tipe))

    @classmethod
    def ubah(cls, user_id, category_id, nama):
        kategori = CategoryRepository.find(user_id, category_id)
        if kategori is None or kategori["is_default"]:
            raise ValidationError("Kategori bawaan tidak dapat diubah.")
        nama = cls._nama_valid(nama)
        sama = CategoryRepository.find_by_name(user_id, nama, kategori["tipe"])
        if sama and sama["id"] != category_id:
            raise ValidationError(f"Kategori {nama} sudah ada.")
        _commit_atau_batal(lambda: CategoryRepository.rename(user_id, category_id, nama))

    @staticmethod
    def hapus(user_id, category_id):
        kategori = CategoryRepository.find(user_id, category_id)
        if kategori is None or kategori["is_default"]:
            raise ValidationError("Kategori bawaan tidak dapat dihapus.")
        jumlah = CategoryRepository.count_transactions(user_id, category_id)
        if jumlah:
            raise ValidationError(
                f"Kategori {kategori['nama']} masih dipakai oleh {jumlah} transaksi. "
                "Pindahkan transaksinya ke kategori lain terlebih dahulu.")
        _commit_atau_batal(lambda: CategoryRepository.delete(user_id, category_id))


# ---------- SKPL-F-04: Perhitungan Saldo Otomatis ----------
class SaldoService:
    @staticmethod
    def saldo_terkini(user):
        """Saldo = saldo awal + seluruh pemasukan - seluruh pengeluaran."""
        total = TransactionRepository.totals(user["id"])
        return user["saldo_awal"] + total["pemasukan"] - total["pengeluaran"]


# ---------- SKPL-F-05: Anggaran Bulanan dan Peringatan ----------
class BudgetService:
    @staticmethod
    def ringkasan(user_id, bulan, tahun):
        hasil = []
        for b in BudgetRepository.list_with_usage(user_id, bulan, tahun):
            batas, terpakai = b["batas"], b["terpakai"]
            if terpakai > batas:
                status = "lewat"
            elif terpakai >= batas * BATAS_PERINGATAN:
                status = "hampir"
            else:
                status = "aman"
            hasil.append({**dict(b), "sisa": batas - terpakai,
                          "persen": round(terpakai * 100 / batas), "status": status})
        return hasil

    @classmethod
    def peringatan(cls, user_id, bulan, tahun):
        pesan = []
        for b in cls.ringkasan(user_id, bulan, tahun):
            if b["status"] == "lewat":
                pesan.append({"status": "lewat", "pesan": f"Anggaran {b['kategori']} terlampaui "
                              f"{rupiah(b['terpakai'] - b['batas'])}."})
            elif b["status"] == "hampir":
                pesan.append({"status": "hampir",
                              "pesan": f"Anggaran {b['kategori']} sudah terpakai {b['persen']}%."})
        return pesan

    @staticmethod
    def atur(user_id, form, bulan, tahun):
        try:
            category_id = int(form.get("category_id") or 0)
        except ValueError:
            category_id = 0
        kategori = CategoryRepository.find(user_id, category_id)
        if kategori is None or kategori["tipe"] != "pengeluaran":
            raise ValidationError("Anggaran hanya dapat dibuat untuk kategori pengeluaran.")
        batas = _nominal(form.get("batas"), "Batas anggaran")
        _commit_atau_batal(lambda: BudgetRepository.upsert(user_id, category_id, bulan, tahun, batas))

    @staticmethod
    def hapus(user_id, budget_id):
        _commit_atau_batal(lambda: BudgetRepository.delete(user_id, budget_id))


# ---------- SKPL-F-06: Laporan Bulanan ----------
class ReportService:
    @staticmethod
    def laporan(user_id, bulan, tahun):
        total = TransactionRepository.totals(user_id, bulan, tahun)
        keluar = total["pengeluaran"]
        kategori = [{"nama": r["nama"], "total": r["total"],
                     "persen": round(r["total"] * 100 / keluar) if keluar else 0}
                    for r in TransactionRepository.pengeluaran_per_kategori(user_id, bulan, tahun)]
        per_minggu = {r["minggu"]: r["total"]
                      for r in TransactionRepository.pengeluaran_per_minggu(user_id, bulan, tahun)}
        jumlah_minggu = (calendar.monthrange(tahun, bulan)[1] + 6) // 7
        minggu = [{"label": f"M{i}", "total": per_minggu.get(i, 0)} for i in range(1, jumlah_minggu + 1)]
        tertinggi = max([m["total"] for m in minggu] + [1])
        for m in minggu:
            m["tinggi"] = round(m["total"] * 100 / tertinggi)
        return {"pemasukan": total["pemasukan"], "pengeluaran": keluar,
                "selisih": total["pemasukan"] - keluar, "kategori": kategori, "minggu": minggu}
