"""Check that Python can connect to the PostgreSQL project database."""
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

with psycopg.connect(
    host=os.environ["DB_HOST"],
    port=os.environ["DB_PORT"],
    dbname=os.environ["DB_NAME"],
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    connect_timeout=10,
) as conn:
    row = conn.execute("SELECT current_database(), version();").fetchone()
    print("Connected to database:", row[0])
    print(row[1])