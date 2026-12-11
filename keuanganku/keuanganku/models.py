"""Lapisan Model / Repository.

Satu-satunya tempat kueri SQL ditulis. Setiap kueri memakai parameter (?)
untuk mencegah injeksi SQL dan selalu dibatasi user_id (SKPL-NF-02).
Nama kelas mengikuti entitas pada rancangan: User, Category, Transaction, Budget.
"""
from .db import get_db

# SKPL-F-03: kategori bawaan yang diberikan ke setiap akun baru.
KATEGORI_BAWAAN = [
    ("Makanan", "pengeluaran"), ("Transportasi", "pengeluaran"),
    ("Tagihan", "pengeluaran"), ("Hiburan", "pengeluaran"),
    ("Belanja", "pengeluaran"), ("Uang Saku", "pemasukan"),
    ("Penghasilan Sampingan", "pemasukan"),
]


def _periode(bulan, tahun):
    return f"{int(tahun):04d}-{int(bulan):02d}"


class UserRepository:
    @staticmethod
    def find_by_id(user_id):
        return get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()

    @staticmethod
    def find_by_email(email):
        return get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

    @staticmethod
    def create(nama, email, password_hash, saldo_awal):
        cur = get_db().execute(
            "INSERT INTO users (nama, email, password_hash, saldo_awal) VALUES (?, ?, ?, ?)",
            (nama, email, password_hash, saldo_awal),
        )
        return cur.lastrowid


class CategoryRepository:
    @staticmethod
    def list_by_user(user_id, tipe=None):
        sql, params = "SELECT * FROM categories WHERE user_id = ?", [user_id]
        if tipe:
            sql += " AND tipe = ?"
            params.append(tipe)
        sql += " ORDER BY tipe DESC, is_default DESC, nama"
        return get_db().execute(sql, params).fetchall()

    @staticmethod
    def find(user_id, category_id):
        return get_db().execute(
            "SELECT * FROM categories WHERE id = ? AND user_id = ?", (category_id, user_id)
        ).fetchone()

    @staticmethod
    def find_by_name(user_id, nama, tipe):
        return get_db().execute(
            "SELECT * FROM categories WHERE user_id = ? AND tipe = ? AND LOWER(nama) = LOWER(?)",
            (user_id, tipe, nama),
        ).fetchone()

    @staticmethod
    def create(user_id, nama, tipe, is_default=0):
        get_db().execute(
            "INSERT INTO categories (user_id, nama, tipe, is_default) VALUES (?, ?, ?, ?)",
            (user_id, nama, tipe, is_default),
        )

    @staticmethod
    def seed_defaults(user_id):
        get_db().executemany(
            "INSERT INTO categories (user_id, nama, tipe, is_default) VALUES (?, ?, ?, 1)",
            [(user_id, nama, tipe) for nama, tipe in KATEGORI_BAWAAN],
        )

    @staticmethod
    def rename(user_id, category_id, nama):
        get_db().execute(
            "UPDATE categories SET nama = ? WHERE id = ? AND user_id = ? AND is_default = 0",
            (nama, category_id, user_id),
        )

    @staticmethod
    def delete(user_id, category_id):
        get_db().execute(
            "DELETE FROM categories WHERE id = ? AND user_id = ? AND is_default = 0",
            (category_id, user_id),
        )

    @staticmethod
    def count_transactions(user_id, category_id):
        return get_db().execute(
            "SELECT COUNT(*) FROM transactions WHERE user_id = ? AND category_id = ?",
            (user_id, category_id),
        ).fetchone()[0]


class TransactionRepository:
    _SELECT = (
        "SELECT t.*, c.nama AS kategori, c.tipe FROM transactions t "
        "JOIN categories c ON c.id = t.category_id WHERE t.user_id = ?"
    )

    @classmethod
    def search(cls, user_id, bulan=None, tahun=None, tipe=None,
               category_id=None, keyword=None, limit=None):
        """SKPL-F-07: penyaringan per bulan, jenis, kategori, dan kata kunci catatan."""
        sql, params = cls._SELECT, [user_id]
        if bulan and tahun:
            sql += " AND substr(t.tanggal, 1, 7) = ?"
            params.append(_periode(bulan, tahun))
        if tipe:
            sql += " AND c.tipe = ?"
            params.append(tipe)
        if category_id:
            sql += " AND t.category_id = ?"
            params.append(category_id)
        if keyword:
            sql += " AND t.catatan LIKE ?"
            params.append(f"%{keyword}%")
        sql += " ORDER BY t.tanggal DESC, t.id DESC"
        if limit:
            sql += " LIMIT ?"
            params.append(limit)
        return get_db().execute(sql, params).fetchall()

    @classmethod
    def find(cls, user_id, trx_id):
        return get_db().execute(cls._SELECT + " AND t.id = ?", (user_id, trx_id)).fetchone()

    @staticmethod
    def create(user_id, category_id, jumlah, tanggal, catatan):
        get_db().execute(
            "INSERT INTO transactions (user_id, category_id, jumlah, tanggal, catatan) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, category_id, jumlah, tanggal, catatan),
        )

    @staticmethod
    def update(user_id, trx_id, category_id, jumlah, tanggal, catatan):
        get_db().execute(
            "UPDATE transactions SET category_id = ?, jumlah = ?, tanggal = ?, catatan = ?, "
            "updated_at = CURRENT_TIMESTAMP WHERE id = ? AND user_id = ?",
            (category_id, jumlah, tanggal, catatan, trx_id, user_id),
        )

    @staticmethod
    def delete(user_id, trx_id):
        get_db().execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (trx_id, user_id))

    @staticmethod
    def totals(user_id, bulan=None, tahun=None):
        sql = ("SELECT c.tipe, COALESCE(SUM(t.jumlah), 0) AS total FROM transactions t "
               "JOIN categories c ON c.id = t.category_id WHERE t.user_id = ?")
        params = [user_id]
        if bulan and tahun:
            sql += " AND substr(t.tanggal, 1, 7) = ?"
            params.append(_periode(bulan, tahun))
        hasil = {"pemasukan": 0, "pengeluaran": 0}
        for row in get_db().execute(sql + " GROUP BY c.tipe", params):
            hasil[row["tipe"]] = row["total"]
        return hasil

    @staticmethod
    def pengeluaran_per_kategori(user_id, bulan, tahun):
        return get_db().execute(
            "SELECT c.nama, SUM(t.jumlah) AS total FROM transactions t "
            "JOIN categories c ON c.id = t.category_id "
            "WHERE t.user_id = ? AND c.tipe = 'pengeluaran' AND substr(t.tanggal, 1, 7) = ? "
            "GROUP BY c.id ORDER BY total DESC",
            (user_id, _periode(bulan, tahun)),
        ).fetchall()

    @staticmethod
    def pengeluaran_per_minggu(user_id, bulan, tahun):
        # Minggu ke-1 = tanggal 1-7, ke-2 = 8-14, dan seterusnya.
        return get_db().execute(
            "SELECT ((CAST(substr(t.tanggal, 9, 2) AS INTEGER) - 1) / 7) + 1 AS minggu, "
            "SUM(t.jumlah) AS total FROM transactions t "
            "JOIN categories c ON c.id = t.category_id "
            "WHERE t.user_id = ? AND c.tipe = 'pengeluaran' AND substr(t.tanggal, 1, 7) = ? "
            "GROUP BY minggu",
            (user_id, _periode(bulan, tahun)),
        ).fetchall()


class BudgetRepository:
    @staticmethod
    def list_with_usage(user_id, bulan, tahun):
        return get_db().execute(
            "SELECT b.*, c.nama AS kategori, "
            "  COALESCE((SELECT SUM(t.jumlah) FROM transactions t "
            "            WHERE t.user_id = b.user_id AND t.category_id = b.category_id "
            "              AND substr(t.tanggal, 1, 7) = ?), 0) AS terpakai "
            "FROM budgets b JOIN categories c ON c.id = b.category_id "
            "WHERE b.user_id = ? AND b.bulan = ? AND b.tahun = ? ORDER BY c.nama",
            (_periode(bulan, tahun), user_id, bulan, tahun),
        ).fetchall()

    @staticmethod
    def upsert(user_id, category_id, bulan, tahun, batas):
        get_db().execute(
            "INSERT INTO budgets (user_id, category_id, bulan, tahun, batas) VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT (user_id, category_id, bulan, tahun) DO UPDATE SET batas = excluded.batas",
            (user_id, category_id, bulan, tahun, batas),
        )

    @staticmethod
    def delete(user_id, budget_id):
        get_db().execute("DELETE FROM budgets WHERE id = ? AND user_id = ?", (budget_id, user_id))
