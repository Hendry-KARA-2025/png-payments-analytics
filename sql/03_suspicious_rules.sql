-- Rule-based monitoring view. Flags are indicators for review, not proof of fraud.
CREATE OR REPLACE VIEW suspicious_flags AS
WITH velocity AS (
    SELECT transaction_id, customer_id, txn_datetime,
           COUNT(*) OVER (PARTITION BY customer_id ORDER BY txn_datetime
                          RANGE BETWEEN INTERVAL '10 minutes' PRECEDING AND CURRENT ROW) AS n
    FROM transactions
),
failures AS (
    SELECT transaction_id, customer_id, txn_datetime,
           COUNT(*) OVER (PARTITION BY customer_id ORDER BY txn_datetime
                          RANGE BETWEEN INTERVAL '30 minutes' PRECEDING AND CURRENT ROW) AS n
    FROM transactions
    WHERE status = 'FAILED'
)
SELECT transaction_id, customer_id, txn_datetime, 'VELOCITY' AS rule
FROM velocity WHERE n >= 6
UNION ALL
SELECT transaction_id, customer_id, txn_datetime, 'REPEATED_FAILURES'
FROM failures WHERE n >= 4
UNION ALL
SELECT transaction_id, customer_id, txn_datetime, 'LARGE_AMOUNT'
FROM transactions WHERE amount_kina >= 5000;