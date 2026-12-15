"""Create the project tables by running sql/01_schema.sql."""
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

root = Path(__file__).resolve().parent.parent
load_dotenv(root / ".env")
schema = (root / "sql" / "01_schema.sql").read_text(encoding="utf-8")

with psycopg.connect(
    host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
    dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"], connect_timeout=10,
) as conn:
    conn.execute(schema)
    rows = conn.execute(
        """SELECT table_name, COUNT(*) FROM information_schema.columns
           WHERE table_schema = 'public' GROUP BY table_name ORDER BY table_name"""
    ).fetchall()

print("Tables created:")
for name, n_cols in rows:
    print(f"  {name}: {n_cols} columns")