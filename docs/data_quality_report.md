# Data Quality Report

Synthetic data. Produced by src/clean_transactions.py.

- Rows in raw file: 50307
- Rows in cleaned file: 49987
- Rows rejected: 320

| Issue | Rows | Action |
|---|---|---|
| Duplicate transaction_id | 150 | Rejected |
| Missing amount | 100 | Rejected |
| Negative amount | 40 | Rejected |
| Unknown merchant_id | 30 | Rejected |
| Unknown customer_id | 0 | Rejected |
| Messy channel names | 200 | Standardised |
| FAILED with no reason | 50 | Filled with 'Unknown' |
