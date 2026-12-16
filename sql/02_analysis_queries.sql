-- Analysis queries. Success rate = SUCCESS / (SUCCESS + FAILED); PENDING excluded.
-- Each block below has a name marker so the runner script can print them one by one.

-- name: overall
SELECT COUNT(*) AS attempts,
       COUNT(*) FILTER (WHERE status = 'SUCCESS') AS successes,
       COUNT(*) FILTER (WHERE status = 'FAILED') AS failures,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'SUCCESS')
             / COUNT(*) FILTER (WHERE status IN ('SUCCESS', 'FAILED')), 1) AS success_rate_pct,
       ROUND(SUM(amount_kina) FILTER (WHERE status = 'SUCCESS'), 0) AS value_kina
FROM transactions;

-- name: by_channel
SELECT channel,
       COUNT(*) AS attempts,
       COUNT(*) FILTER (WHERE status = 'FAILED') AS failures,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'SUCCESS')
             / COUNT(*) FILTER (WHERE status IN ('SUCCESS', 'FAILED')), 1) AS success_rate_pct,
       ROUND(SUM(amount_kina) FILTER (WHERE status = 'SUCCESS'), 0) AS value_kina
FROM transactions
GROUP BY channel
ORDER BY success_rate_pct;

-- name: by_category
SELECT m.category,
       COUNT(*) AS attempts,
       ROUND(100.0 * COUNT(*) FILTER (WHERE t.status = 'SUCCESS')
             / COUNT(*) FILTER (WHERE t.status IN ('SUCCESS', 'FAILED')), 1) AS success_rate_pct,
       ROUND(SUM(t.amount_kina) FILTER (WHERE t.status = 'SUCCESS'), 0) AS value_kina
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
GROUP BY m.category
ORDER BY value_kina DESC;

-- name: monthly
SELECT TO_CHAR(txn_datetime, 'YYYY-MM') AS month,
       COUNT(*) AS attempts,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'SUCCESS')
             / COUNT(*) FILTER (WHERE status IN ('SUCCESS', 'FAILED')), 1) AS success_rate_pct
FROM transactions
GROUP BY 1
ORDER BY 1;

-- name: lowest_merchants
SELECT t.merchant_id, m.merchant_name,
       COUNT(*) AS attempts,
       ROUND(100.0 * COUNT(*) FILTER (WHERE t.status = 'SUCCESS')
             / COUNT(*) FILTER (WHERE t.status IN ('SUCCESS', 'FAILED')), 1) AS success_rate_pct
FROM transactions t
JOIN merchants m ON m.merchant_id = t.merchant_id
GROUP BY t.merchant_id, m.merchant_name
HAVING COUNT(*) >= 150
ORDER BY success_rate_pct
LIMIT 10;