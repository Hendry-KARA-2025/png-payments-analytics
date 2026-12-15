-- Schema for the synthetic PNG payments project.
-- Re-running this file drops and recreates the tables (data is reloaded by script).

DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS merchants;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id  TEXT PRIMARY KEY,
    region       TEXT NOT NULL,
    signup_date  DATE NOT NULL,
    kyc_level    SMALLINT NOT NULL CHECK (kyc_level IN (1, 2, 3))
);

CREATE TABLE merchants (
    merchant_id    TEXT PRIMARY KEY,
    merchant_name  TEXT NOT NULL,
    category       TEXT NOT NULL
        CHECK (category IN ('Retail', 'Food', 'Transport', 'Utilities', 'Services')),
    region         TEXT NOT NULL
);

CREATE TABLE transactions (
    transaction_id  TEXT PRIMARY KEY,
    customer_id     TEXT NOT NULL REFERENCES customers (customer_id),
    merchant_id     TEXT NOT NULL REFERENCES merchants (merchant_id),
    txn_datetime    TIMESTAMP NOT NULL,
    amount_kina     NUMERIC(12, 2) NOT NULL CHECK (amount_kina > 0),
    channel         TEXT NOT NULL
        CHECK (channel IN ('QR', 'Mobile App', 'USSD', 'Agent')),
    status          TEXT NOT NULL
        CHECK (status IN ('SUCCESS', 'FAILED', 'PENDING')),
    failure_reason  TEXT,
    CHECK (status = 'FAILED' OR failure_reason IS NULL)
);

CREATE INDEX idx_txn_datetime ON transactions (txn_datetime);
CREATE INDEX idx_txn_merchant ON transactions (merchant_id);
CREATE INDEX idx_txn_customer ON transactions (customer_id);