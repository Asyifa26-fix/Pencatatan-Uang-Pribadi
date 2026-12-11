-- Skema fisik basis data, diturunkan dari rancangan apk_pencatatan_pribadi
-- (tabel users, categories, transactions, budgets) pada tugas UI/UX.
-- Uang disimpan sebagai bilangan bulat rupiah (SKPL-NF-04), bukan pecahan.

DROP TABLE IF EXISTS budgets;
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nama          VARCHAR(100)   NOT NULL,
    email         VARCHAR(100)   NOT NULL UNIQUE,
    password_hash VARCHAR(255)   NOT NULL,
    saldo_awal    DECIMAL(15,2)  NOT NULL DEFAULT 0 CHECK (saldo_awal >= 0),
    created_at    DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE categories (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER      NOT NULL,
    nama       VARCHAR(50)  NOT NULL,
    tipe       TEXT         NOT NULL CHECK (tipe IN ('pemasukan', 'pengeluaran')),
    is_default TINYINT(1)   NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    UNIQUE (user_id, nama, tipe)
);

CREATE TABLE transactions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER        NOT NULL,
    category_id INTEGER        NOT NULL,
    jumlah      DECIMAL(15,2)  NOT NULL CHECK (jumlah > 0),
    tanggal     DATE           NOT NULL,
    catatan     VARCHAR(255),
    created_at  DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)     REFERENCES users (id)      ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE RESTRICT
);

CREATE TABLE budgets (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER        NOT NULL,
    category_id INTEGER        NOT NULL,
    bulan       TINYINT(4)     NOT NULL CHECK (bulan BETWEEN 1 AND 12),
    tahun       SMALLINT(6)    NOT NULL,
    batas       DECIMAL(15,2)  NOT NULL CHECK (batas > 0),
    FOREIGN KEY (user_id)     REFERENCES users (id)      ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories (id) ON DELETE CASCADE,
    UNIQUE (user_id, category_id, bulan, tahun)
);

-- SKPL-NF-03: mempercepat kueri beranda dan laporan per bulan.
CREATE INDEX idx_transactions_user_tanggal ON transactions (user_id, tanggal);
