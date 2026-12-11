-- Versi MySQL dari skema basis data (untuk phpMyAdmin / XAMPP).
-- Aplikasi tetap memakai SQLite; berkas ini hanya untuk dokumentasi
-- atau bila kelak aplikasi dipindah ke MySQL.

CREATE DATABASE IF NOT EXISTS apk_pencatatan_pribadi
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE apk_pencatatan_pribadi;

CREATE TABLE users (
  id            INT(11)        NOT NULL AUTO_INCREMENT,
  nama          VARCHAR(100)   NOT NULL,
  email         VARCHAR(100)   NOT NULL,
  password_hash VARCHAR(255)   NOT NULL,
  saldo_awal    DECIMAL(15,2)  NOT NULL DEFAULT 0,
  created_at    DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uk_users_email (email),
  CONSTRAINT chk_users_saldo CHECK (saldo_awal >= 0)
) ENGINE=InnoDB;

CREATE TABLE categories (
  id         INT(11)      NOT NULL AUTO_INCREMENT,
  user_id    INT(11)      NOT NULL,
  nama       VARCHAR(50)  NOT NULL,
  tipe       ENUM('pemasukan','pengeluaran') NOT NULL,
  is_default TINYINT(1)   NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  UNIQUE KEY uk_categories_nama (user_id, nama, tipe),
  CONSTRAINT fk_categories_user FOREIGN KEY (user_id)
    REFERENCES users (id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE transactions (
  id          INT(11)        NOT NULL AUTO_INCREMENT,
  user_id     INT(11)        NOT NULL,
  category_id INT(11)        NOT NULL,
  jumlah      DECIMAL(15,2)  NOT NULL,
  tanggal     DATE           NOT NULL,
  catatan     VARCHAR(255)   NULL,
  created_at  DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at  DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_transactions_user_tanggal (user_id, tanggal),
  CONSTRAINT chk_transactions_jumlah CHECK (jumlah > 0),
  CONSTRAINT fk_transactions_user FOREIGN KEY (user_id)
    REFERENCES users (id) ON DELETE CASCADE,
  CONSTRAINT fk_transactions_category FOREIGN KEY (category_id)
    REFERENCES categories (id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE budgets (
  id          INT(11)        NOT NULL AUTO_INCREMENT,
  user_id     INT(11)        NOT NULL,
  category_id INT(11)        NOT NULL,
  bulan       TINYINT(4)     NOT NULL,
  tahun       SMALLINT(6)    NOT NULL,
  batas       DECIMAL(15,2)  NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uk_budgets_periode (user_id, category_id, bulan, tahun),
  CONSTRAINT chk_budgets_bulan CHECK (bulan BETWEEN 1 AND 12),
  CONSTRAINT chk_budgets_batas CHECK (batas > 0),
  CONSTRAINT fk_budgets_user FOREIGN KEY (user_id)
    REFERENCES users (id) ON DELETE CASCADE,
  CONSTRAINT fk_budgets_category FOREIGN KEY (category_id)
    REFERENCES categories (id) ON DELETE CASCADE
) ENGINE=InnoDB;
