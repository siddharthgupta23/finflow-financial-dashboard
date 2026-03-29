CREATE DATABASE IF NOT EXISTS finflow
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE finflow;

CREATE TABLE IF NOT EXISTS accounts (
  id INT NOT NULL AUTO_INCREMENT,
  name VARCHAR(120) NOT NULL,
  account_type ENUM('CHECKING', 'SAVINGS', 'CREDIT', 'CASH', 'INVESTMENT') NOT NULL,
  balance_cents INT NOT NULL DEFAULT 0,
  currency VARCHAR(3) NOT NULL DEFAULT 'USD',
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME(6) NOT NULL,
  updated_at DATETIME(6) NOT NULL,
  PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS budgets (
  id INT NOT NULL AUTO_INCREMENT,
  category ENUM('HOUSING', 'FOOD', 'TRANSPORT', 'UTILITIES', 'HEALTH', 'ENTERTAINMENT', 'SHOPPING', 'EDUCATION', 'INCOME', 'TRANSFER', 'SAVINGS', 'OTHER') NOT NULL,
  amount_cents INT NOT NULL,
  year INT NOT NULL,
  month INT NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME(6) NOT NULL,
  updated_at DATETIME(6) NOT NULL,
  PRIMARY KEY (id),
  CONSTRAINT uq_budgets_category_year_month UNIQUE (category, year, month),
  CONSTRAINT ck_budgets_month_range CHECK (month >= 1 AND month <= 12),
  CONSTRAINT ck_budgets_amount_non_negative CHECK (amount_cents >= 0),
  INDEX ix_budgets_category (category),
  INDEX ix_budgets_month (month),
  INDEX ix_budgets_year (year)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS transactions (
  id INT NOT NULL AUTO_INCREMENT,
  account_id INT NOT NULL,
  transfer_account_id INT NULL,
  transaction_type ENUM('INCOME', 'EXPENSE', 'TRANSFER') NOT NULL,
  category ENUM('HOUSING', 'FOOD', 'TRANSPORT', 'UTILITIES', 'HEALTH', 'ENTERTAINMENT', 'SHOPPING', 'EDUCATION', 'INCOME', 'TRANSFER', 'SAVINGS', 'OTHER') NOT NULL,
  description TEXT NOT NULL,
  amount_cents INT NOT NULL,
  transaction_date DATE NOT NULL,
  merchant VARCHAR(120) NULL,
  notes TEXT NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME(6) NOT NULL,
  updated_at DATETIME(6) NOT NULL,
  PRIMARY KEY (id),
  CONSTRAINT ck_transactions_amount_non_negative CHECK (amount_cents >= 0),
  CONSTRAINT fk_transactions_account_id FOREIGN KEY (account_id) REFERENCES accounts(id),
  CONSTRAINT fk_transactions_transfer_account_id FOREIGN KEY (transfer_account_id) REFERENCES accounts(id),
  INDEX ix_transactions_account_id (account_id),
  INDEX ix_transactions_transfer_account_id (transfer_account_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS alembic_version (
  version_num VARCHAR(32) NOT NULL,
  PRIMARY KEY (version_num)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT IGNORE INTO alembic_version (version_num)
VALUES ('2a4936c8f033');

-- Useful verification queries
-- SELECT * FROM accounts;
-- SELECT * FROM alembic_version;
-- SELECT * FROM budgets;
-- SELECT * FROM transactions;
