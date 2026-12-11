"""Uji fungsional singkat; tiap uji menyebut kode kebutuhan SKPL yang diuji.
Jalankan dengan: pytest -q
"""
import pytest

from keuanganku import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(DATABASE=str(tmp_path / "uji.db"), TESTING=True, SECRET_KEY="uji")
    return app.test_client()


def daftar_dan_masuk(client, email="isna@contoh.com"):
    client.post("/daftar", data={"nama": "Isna", "email": email, "password": "rahasia123",
                                 "konfirmasi": "rahasia123", "saldo_awal": "1.000.000"})
    client.post("/masuk", data={"email": email, "password": "rahasia123"})


def kategori_id(client, nama):
    halaman = client.get("/transaksi/tambah").get_data(as_text=True)
    potong = halaman.split(f">{nama}</option>")[0]
    return potong.rsplit('value="', 1)[1].split('"')[0]


def test_f01_halaman_wajib_login(client):
    assert client.get("/").status_code == 302


def test_f01_login_salah(client):
    daftar_dan_masuk(client)
    client.post("/keluar")
    r = client.post("/masuk", data={"email": "isna@contoh.com", "password": "salah"})
    assert "Email atau kata sandi salah" in r.get_data(as_text=True)


def test_f02_f04_saldo_otomatis(client):
    daftar_dan_masuk(client)
    client.post("/transaksi/tambah", data={"tipe": "pengeluaran", "jumlah": "15000",
                                           "category_id": kategori_id(client, "Makanan")})
    client.post("/transaksi/tambah", data={"tipe": "pemasukan", "jumlah": "2000000",
                                           "category_id": kategori_id(client, "Uang Saku")})
    assert "Rp 2.985.000" in client.get("/").get_data(as_text=True)


def test_f02_validasi_jumlah(client):
    daftar_dan_masuk(client)
    r = client.post("/transaksi/tambah", data={"tipe": "pengeluaran", "jumlah": "-5",
                                               "category_id": kategori_id(client, "Makanan")})
    assert "harus berupa angka bulat" in r.get_data(as_text=True)


def test_f05_peringatan_anggaran(client):
    daftar_dan_masuk(client)
    makan = kategori_id(client, "Makanan")
    client.post("/anggaran/atur", data={"category_id": makan, "batas": "100000"})
    client.post("/transaksi/tambah", data={"tipe": "pengeluaran", "jumlah": "85000", "category_id": makan})
    assert "Anggaran Makanan sudah terpakai 85%" in client.get("/").get_data(as_text=True)


def test_nf02_data_terpisah_antar_pengguna(client):
    daftar_dan_masuk(client)
    client.post("/transaksi/tambah", data={"tipe": "pengeluaran", "jumlah": "15000",
                                           "category_id": kategori_id(client, "Makanan")})
    client.post("/keluar")
    daftar_dan_masuk(client, "lain@contoh.com")
    assert client.get("/transaksi/1/ubah").status_code == 404


def test_f08_ekspor_csv(client):
    daftar_dan_masuk(client)
    client.post("/transaksi/tambah", data={"tipe": "pengeluaran", "jumlah": "12000",
                                           "category_id": kategori_id(client, "Transportasi"),
                                           "catatan": "Ojek online"})
    r = client.get("/transaksi/ekspor")
    assert r.mimetype == "text/csv" and "Ojek online" in r.get_data(as_text=True)
