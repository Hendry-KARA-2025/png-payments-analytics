# PNG Payments Analytics

**End-to-End FinTech Data Analytics | Python | SQL | PostgreSQL | Power BI**

An end-to-end data analytics project exploring digital payment transactions, payment performance, merchant activity, data quality and rule-based transaction monitoring using a synthetic Papua New Guinea (PNG) payments dataset.

The project demonstrates how data engineering, SQL analytics, Python and business intelligence tools can be combined to support payment operations, performance monitoring and financial inclusion research.

> **Important:** This project uses entirely synthetic data. It is an independent portfolio project and is not affiliated with, connected to, or representative of BSP, NiuPay or any other financial institution in Papua New Guinea.

---

## 1. Project Objectives

The project was developed to demonstrate practical FinTech and data analytics capabilities through:

- Generating and processing synthetic digital payment data.
- Cleaning inconsistent and invalid transaction records.
- Performing data quality checks.
- Integrating structured data with PostgreSQL.
- Analysing transaction performance using SQL and Python.
- Visualising payment trends using Power BI.
- Implementing rule-based transaction monitoring.
- Developing automated tests to validate data quality.

## 2. Technologies and Tools

| Technology | Purpose |
|---|---|
| Python | Data generation, cleaning and analysis |
| Pandas | Data manipulation and processing |
| NumPy | Numerical operations |
| PostgreSQL | Relational database management |
| SQL | Data querying and analytical rules |
| Psycopg | Python–PostgreSQL connectivity |
| Power BI | Interactive dashboards and visualisation |
| Matplotlib | Analytical charts |
| Pytest | Automated data quality testing |
| Git & GitHub | Version control and project management |
| VS Code | Development environment |

## 3. Dataset Overview

The project uses a synthetic digital payments dataset representing a hypothetical PNG payment ecosystem.

**Dataset coverage:**

| Dataset | Records |
|---|---:|
| Customers | 2,000 |
| Merchants | 150 |
| Raw transactions | 50,307 |
| Cleaned transactions | 49,987 |
| Rejected transactions | 320 |

The synthetic transaction period covers January–June 2026.

### Transaction attributes

The transactions dataset includes:

- `transaction_id`
- `customer_id`
- `merchant_id`
- `txn_datetime`
- `amount_kina`
- `channel`
- `status`
- `failure_reason`

### Payment channels

The dataset includes four payment channels:

- QR
- Mobile App
- USSD
- Agent

### Transaction statuses

- SUCCESS
- FAILED
- PENDING

## 4. Data Cleaning and Quality

The raw transaction dataset contained duplicate records, missing values, invalid amounts and inconsistent identifiers.

A Python data cleaning process was developed to standardise and validate the records.

### Data quality results

| Issue | Rows | Action |
|---|---:|---|
| Duplicate transaction IDs | 150 | Rejected |
| Missing transaction amounts | 100 | Rejected |
| Negative transaction amounts | 40 | Rejected |
| Unknown merchant IDs | 30 | Rejected |
| Unknown customer IDs | 0 | No rejection required |
| Inconsistent channel names | 200 | Standardised |
| FAILED transactions without a reason | 50 | Filled with `Unknown` |

**Final data quality summary:**

- Raw records: 50,307
- Rejected records: 320
- Cleaned records: 49,987

The cleaned dataset is used for subsequent analysis.

See [`docs/data_quality_report.md`](docs/data_quality_report.md) for the detailed report.

## 5. Database and SQL Analytics

PostgreSQL was used to organise and query the project's structured data.

The SQL components include:

| File | Description |
|---|---|
| `01_schema.sql` | Database schema |
| `02_analysis_queries.sql` | Analytical SQL queries |
| `03_suspicious_rules.sql` | Rule-based transaction monitoring |

Python database connectivity was implemented using Psycopg.

The database component demonstrates relational data management and SQL-based analytical workflows.

## 6. Power BI Dashboard

An interactive Power BI dashboard was developed to present payment analytics and monitoring results.

**Dashboard file:** `dashboard/png_payments_dashboard.pbix`

The dashboard contains two pages:

### Page 1: Payments Analytics

Provides an analytical overview of digital payment activity.

### Page 2: Monitoring

Presents rule-based transaction monitoring results, allowing flagged transactions to be reviewed.

Supporting datasets:

- `dashboard/data/transactions_enriched.csv`
- `dashboard/data/suspicious_flags.csv`

## 7. Rule-Based Transaction Monitoring

A rule-based monitoring component was developed to identify transactions requiring further investigation.

The system generated 100 flags across three monitoring rules.

| Monitoring rule | Flags |
|---|---:|
| VELOCITY | 57 |
| LARGE_AMOUNT | 25 |
| REPEATED_FAILURES | 18 |
| **Total** | **100** |

### Monitoring rules

**Velocity:** Identifies transaction activity that meets predefined frequency thresholds.

**Large Amount:** Identifies transactions that meet predefined high-value thresholds.

**Repeated Failures:** Identifies repeated unsuccessful transaction attempts.

These rules are designed to demonstrate basic transaction monitoring concepts.

> Flags are indicators for further review, not proof of fraud or evidence of criminal activity. The project does not implement a validated fraud detection model.

## 8. Automated Testing

Automated tests were developed using Pytest to validate the cleaned transaction dataset.

The test suite checks:

- Unique transaction IDs.
- Missing and non-positive transaction amounts.
- Standardised payment channels.
- Valid transaction statuses.
- Failure reason consistency.
- Valid customer and merchant references.
- Transaction dates against customer signup dates.
- Expected transaction date range.
- Expected cleaned dataset row count.

### Test results

**11 tests passed successfully.**

Command used:

```bash
python -m pytest -v
```

Test file:

`tests/test_data_quality.py`

## 9. Project Structure

```text
png-payments-analytics/
│
├── dashboard/
│   ├── data/
│   │   ├── suspicious_flags.csv
│   │   └── transactions_enriched.csv
│   │
│   └── png_payments_dashboard.pbix
│
├── data/
│   ├── raw/
│   └── cleaned/
│
├── docs/
│   ├── data_dictionary.md
│   └── data_quality_report.md
│
├── notebooks/
│
├── outputs/
│   └── charts/
│
├── sql/
│   ├── 01_schema.sql
│   ├── 02_analysis_queries.sql
│   └── 03_suspicious_rules.sql
│
├── src/
│   ├── analyse_transactions.py
│   ├── clean_transactions.py
│   ├── create_tables.py
│   ├── db_check.py
│   ├── explore_messy.py
│   ├── export_for_powerbi.py
│   ├── generate_reference_data.py
│   ├── generate_transactions.py
│   ├── inject_anomalies.py
│   ├── investigate_velocity.py
│   ├── load_to_postgres.py
│   ├── make_charts.py
│   ├── run_queries.py
│   └── run_rules.py
│
├── tests/
│   └── test_data_quality.py
│
├── .gitignore
├── requirements.txt
└── README.md
```

## 10. Installation and Setup

### Prerequisites

- Python 3.14
- PostgreSQL
- Power BI Desktop
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/Hendry-KARA-2025/png-payments-analytics.git
```

```bash
cd png-payments-analytics
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Run automated tests

```bash
python -m pytest -v
```

### Step 5: Open the Power BI dashboard

Open:

```text
dashboard/png_payments_dashboard.pbix
```

A PostgreSQL instance and appropriate database configuration are required to reproduce the database workflow. Database credentials should be configured locally and must not be committed to GitHub.

## 11. Limitations

This project has several limitations:

1. All customer, merchant and transaction records are synthetic.
2. The dataset does not represent actual PNG banking or payment statistics.
3. Rule-based monitoring uses predefined conditions rather than a trained fraud detection model.
4. The monitoring flags require human investigation and validation.
5. The project does not connect to live banking infrastructure or payment gateways.
6. Network performance and actual payment channel reliability cannot be established from synthetic records.

## 12. Future Improvements

Potential future development includes:

- Advanced payment performance analytics.
- More comprehensive merchant performance monitoring.
- Improved transaction anomaly detection.
- Machine learning-based risk scoring.
- Payment channel reliability analysis using real-world data.
- Enhanced financial inclusion analytics.
- Additional dashboard capabilities.

## 13. Author

**Hendry Kara**

B.Tech Computer Science & Engineering (Artificial Intelligence) Student

Parul University

**Areas of Interest:**
- Financial Technology (FinTech)
- Artificial Intelligence
- Data Analytics
- Digital Banking
- Digital Payments
- Financial Inclusion

**GitHub:** https://github.com/Hendry-KARA-2025

---

*PNG Payments Analytics — An independent synthetic-data FinTech analytics portfolio project.*
