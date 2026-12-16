"""Run each query in sql/02_analysis_queries.sql and print the results."""
import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

pd.set_option("display.width", 120)

root = Path(__file__).resolve().parent.parent
load_dotenv(root / ".env")
text = (root / "sql" / "02_analysis_queries.sql").read_text(encoding="utf-8")
blocks = text.split("-- name:")[1:]  # drop the header before the first marker

with psycopg.connect(
    host=os.environ["DB_HOST"], port=os.environ["DB_PORT"],
    dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"], connect_timeout=10,
) as conn:
    for block in blocks:
        name, _, query = block.partition("\n")
        cur = conn.execute(query)
        df = pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description])
        print(f"\n=== {name.strip().upper()} ===")
        print(df.to_string(index=False))