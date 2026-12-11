# Data Dictionary

All data in this project is synthetic. It is not connected to NiuPay or any real PNG institution, customer or merchant.

## customers

| Column | Type | Description |
|---|---|---|
| customer_id | text | Unique ID, e.g. C00001 |
| region | text | PNG region of the customer |
| signup_date | date | Date the wallet was opened |
| kyc_level | integer | Verification level: 1 (basic), 2 (standard), 3 (full) |

## merchants

| Column | Type | Description |
|---|---|---|
| merchant_id | text | Unique ID, e.g. M0001 |
| merchant_name | text | Fake business name |
| category | text | Retail, Food, Transport, Utilities, Services |
| region | text | PNG region of the merchant |

## transactions

| Column | Type | Description |
|---|---|---|
| transaction_id | text | Unique ID, e.g. T0000001 |
| customer_id | text | Links to customers |
| merchant_id | text | Links to merchants |
| txn_datetime | timestamp | When the payment was attempted |
| amount_kina | decimal | Amount in PGK |
| channel | text | QR, Mobile App, USSD, Agent |
| status | text | SUCCESS, FAILED, PENDING |
| failure_reason | text | Only filled when status is FAILED |