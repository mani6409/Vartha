#!/usr/bin/env python3
"""SQLite migration for the backend database used by the app.

Creates (if missing) the file ``backend/bolosaathi.db`` and ensures the
``schemes`` table contains all columns required by the new ORM.
"""
import sqlite3
from pathlib import Path

# Path to the backend SQLite DB (same logic as ``backend/app/database/connection.py``)
BASE_DIR = Path(__file__).resolve().parent.parent.parent / "backend"
DB_PATH = BASE_DIR / "bolosaathi.db"

# Columns needed (name, SQLite type)
COLUMNS = [
    ("scheme_id", "TEXT"),
    ("scheme_name", "TEXT"),
    ("scheme_name_hi", "TEXT"),
    ("scheme_level", "TEXT"),
    ("state", "TEXT"),
    ("department", "TEXT"),
    ("category", "TEXT"),
    ("description", "TEXT"),
    ("benefits", "TEXT"),
    ("eligibility", "TEXT"),
    ("documents", "TEXT"),
    ("application_process", "TEXT"),
    ("application_url", "TEXT"),
    ("official_source_url", "TEXT"),
    ("status", "TEXT"),
    ("last_verified", "DATE"),
    ("source_language", "TEXT"),
    # Legacy columns (already present in the original schema but kept here for completeness)
    ("keywords", "TEXT"),
    ("description_hi", "TEXT"),
    ("description_en", "TEXT"),
    ("source_url", "TEXT"),
]

def column_exists(cur, table: str, column: str) -> bool:
    cur.execute(f"PRAGMA table_info({table});")
    return any(row[1] == column for row in cur.fetchall())

def add_column(cur, table: str, name: str, typ: str):
    cur.execute(f"ALTER TABLE {table} ADD COLUMN {name} {typ};")
    print(f"Added column {name}")

def ensure_db():
    if not DB_PATH.parent.exists():
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    create_new = not DB_PATH.exists()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    if create_new:
        # Minimal base schema – matches what the original app created
        cur.execute("""
            CREATE TABLE schemes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT,
                description TEXT,
                benefits TEXT,
                eligibility TEXT,
                documents TEXT,
                application TEXT,
                keywords TEXT,
                description_hi TEXT,
                description_en TEXT,
                state TEXT,
                last_verified DATE
            );
        """)
        conn.commit()
        print("Created fresh DB and base schemes table.")
    # Add missing columns
    for col, typ in COLUMNS:
        if not column_exists(cur, "schemes", col):
            add_column(cur, "schemes", col, typ)
    conn.commit()
    conn.close()
    print("Migration finished.")

if __name__ == "__main__":
    ensure_db()
