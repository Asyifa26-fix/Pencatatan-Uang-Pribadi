# Catatan Keuanganku — Implementasi Aplikasi Pencatatan Keuangan Pribadi

Tugas Pertemuan 9 Rekayasa Perangkat Lunak (Implementasi Perangkat Lunak Berbasis Design Baseline)
Kelompok 4 SI-5A: Mahda Nur Sabrina (2410220019), Mayla Ilalhaque (2410220021), Isna Dhiyaa' Assifa (2410220013)
Dosen pengampu: Mamur Setianama, M.Kom.

## Cara menjalankan

Pasang Python 3.10 atau lebih baru, lalu jalankan perintah berikut dari folder ini:

```
pip install -r requirements.txt
python app.py
```

Buka http://127.0.0.1:5000 di peramban, daftar akun baru, lalu masuk. Basis data SQLite (`instance/keuanganku.db`) dibuat otomatis saat aplikasi pertama kali dijalankan; untuk mengosongkannya kembali gunakan `flask --app app init-db`. Uji fungsional dijalankan dengan `pytest -q`.

## Keterkaitan dengan design baseline

Kode ini tidak ditulis dari nol, melainkan diterjemahkan langsung dari dokumen rancangan kelompok pada pertemuan sebelumnya, yaitu SKPL-PROYEK-KLP4-2026, diagram UML, wireframe dan mockup tujuh halaman, serta skema basis data `apk_pencatatan_pribadi`.

**Arsitektur.** Sesuai perspektif produk pada SKPL Subbab 2.1 (aplikasi web mandiri berbasis Python Flask dan SQLite), kode dipisah menjadi empat lapisan mengikuti pola MVC berlapis. Tampilan (View) berada di folder `templates/`, penanganan permintaan (Controller) di folder `controllers/` dengan satu berkas untuk setiap modul pada SKPL Subbab 2.2, logika bisnis dan validasi (Service) di `services.py`, serta akses data (Model/Repository) di `models.py`. Kueri SQL hanya boleh ditulis di `models.py`, sehingga perubahan tata letak halaman tidak menyentuh perhitungan saldo maupun kueri penyimpanan.

```
keuanganku/
├── app.py, config.py, requirements.txt
├── keuanganku/
│   ├── schema.sql          ← skema fisik basis data
│   ├── db.py               ← koneksi SQLite + Foreign Key aktif
│   ├── models.py           ← User/Category/Transaction/BudgetRepository
│   ├── services.py         ← Auth/Transaction/Category/Saldo/Budget/ReportService
│   ├── controllers/        ← auth, beranda, transaksi, kategori, anggaran, laporan
│   ├── templates/          ← halaman sesuai wireframe
│   └── static/style.css    ← warna & komponen sesuai mockup
└── tests/test_app.py       ← uji per kode SKPL
```

**Basis data.** Berkas `schema.sql` membuat keempat tabel persis seperti rancangan: `users`, `categories`, `transactions`, dan `budgets`, dengan nama kolom yang sama (misalnya `saldo_awal`, `is_default`, `bulan`, `tahun`, `batas`). Primary key, foreign key, dan relasinya mengikuti diagram: setiap kategori, transaksi, dan anggaran dimiliki satu pengguna, setiap transaksi dan anggaran merujuk satu kategori, dan jenis transaksi (pemasukan/pengeluaran) diturunkan dari kolom `tipe` pada kategori. Implementasi menambahkan constraint integritas yang belum tertulis di diagram, yaitu `CHECK (jumlah > 0)`, `UNIQUE` pada email serta pada kombinasi pengguna–kategori–bulan–tahun di tabel anggaran, dan `ON DELETE RESTRICT` agar kategori yang masih dipakai transaksi tidak ikut terhapus.

**Kebutuhan fungsional.** Registrasi, masuk, dan keluar (SKPL-F-01) ada di `controllers/auth.py` dan `AuthService`; dekorator `login_required` memastikan semua halaman lain hanya bisa dibuka setelah masuk. Pencatatan, pengubahan, dan penghapusan transaksi (SKPL-F-02) ada di `controllers/transaksi.py`, dengan tanggal yang terisi otomatis hari ini. Kategori bawaan Makanan, Transportasi, Tagihan, Hiburan, dan Belanja dibuat otomatis untuk setiap akun baru, dan kategori buatan pengguna dapat ditambah, diubah, atau dihapus (SKPL-F-03); kategori bawaan dikunci seperti label "Bawaan" pada wireframe. Saldo terkini dihitung `SaldoService` sebagai saldo awal ditambah seluruh pemasukan dikurangi seluruh pengeluaran sehingga selalu mengikuti perubahan transaksi (SKPL-F-04). `BudgetService` menetapkan anggaran per kategori per bulan dan memberi status "hampir habis" pada 80 persen serta "terlampaui" di atas batas (SKPL-F-05), dan peringatannya muncul di Beranda. Laporan bulanan berisi total pemasukan, pengeluaran, selisih, grafik per minggu, dan grafik per kategori (SKPL-F-06). Halaman Semua Transaksi menyediakan penyaringan bulan, jenis, kategori, dan pencarian catatan (SKPL-F-07), serta tombol unduh CSV untuk hasil saringan yang sama (SKPL-F-08).

**Kebutuhan non-fungsional.** Untuk kemudahan penggunaan (SKPL-NF-01), pencatatan cukup tiga ketukan, yaitu tombol + di Beranda, memilih kategori setelah mengisi jumlah, lalu Simpan; tampilannya responsif dengan lebar maksimum layar ponsel. Untuk keamanan (SKPL-NF-02), kata sandi disimpan sebagai hash melalui `werkzeug.security`, seluruh kueri memakai parameter (`?`) untuk mencegah injeksi SQL, setiap kueri dibatasi `user_id` pemilik sehingga membuka transaksi milik orang lain menghasilkan 404, dan cookie sesi diset aman untuk HTTPS di lingkungan produksi. Untuk kinerja (SKPL-NF-03), tabel transaksi diberi indeks `(user_id, tanggal)`. Untuk keandalan (SKPL-NF-04), uang disimpan sebagai bilangan bulat rupiah sehingga perhitungan tepat sampai satuan rupiah, dan setiap penyimpanan dijalankan dalam transaksi basis data yang dibatalkan (rollback) bila gagal.

**Antarmuka.** Setiap halaman di `templates/` dibuat dari wireframe dan mockup: `auth/login.html` (1. Login), `auth/register.html` (2. Registrasi Akun), `beranda.html` (3. Beranda/Saldo), `transaksi/form.html` (4. Tambah/Ubah Transaksi), `kategori/index.html` (5. Kelola Kategori), `anggaran/index.html` (6. Anggaran Bulanan), dan `laporan/index.html` (7. Laporan Bulanan). Navigasi bawah Beranda–Laporan–Anggaran–Kategori, pemilih bulan ◀ ▶, dan warna hijau utama mengikuti mockup. Halaman `transaksi/daftar.html` ditambahkan karena SKPL-F-07 dan SKPL-F-08 membutuhkan tempat untuk menyaring dan mengunduh transaksi.

**Penanganan kondisi gagal.** Input yang tidak valid (jumlah bukan angka atau nol, kategori tidak sesuai jenis, kata sandi kurang dari delapan karakter, email ganda, kategori yang masih dipakai) ditolak oleh lapisan Service dengan pesan yang jelas tanpa menghentikan aplikasi. Halaman yang tidak ditemukan dan gangguan server ditampilkan melalui `error.html`.

## Alur kerja tim dengan Git

Kode disimpan di satu repositori GitHub bersama. Branch `main` hanya berisi kode yang sudah berjalan, sedangkan setiap modul dikerjakan di branch terpisah, misalnya `fitur/autentikasi`, `fitur/transaksi`, `fitur/anggaran`, dan `fitur/laporan`, lalu digabungkan lewat pull request yang diperiksa anggota lain. Pesan commit ditulis spesifik dengan awalan jenis perubahan, misalnya `feat: tambah peringatan anggaran 80 persen` atau `fix: validasi jumlah transaksi negatif`. Setiap anggota menjalankan `git pull` sebelum mulai bekerja dan menyelesaikan merge conflict bersama-sama bila terjadi.
