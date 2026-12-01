"""SQLite migration to add new scheme columns.

This script uses the built‑in ``sqlite3`` module, so it works without any
third‑party dependencies.  It examines ``backend/bolosaathi.db`` (the
default database used by the app) and adds any missing columns defined in
``NEW_COLUMNS``.

Run with:
    python backend/scripts/migrate_add_scheme_fields_sqlite.py
"""
import os
import sqlite3
from pathlib import Path

# Determine the DB path – same logic as ``backend/app/database/connection.py``
BASE_DIR = Path(__file__).resolve().parent.parent.parent  # backend directory
DB_PATH = BASE_DIR / "bolosaathi.db"

# Columns we need (name, SQLite type, nullable flag – SQLite columns are nullable by default)
NEW_COLUMNS = [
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
    # Legacy aliases kept for compatibility
    ("keywords", "TEXT"),
    ("description_hi", "TEXT"),
    ("description_en", "TEXT"),
    ("source_url", "TEXT"),
]


def column_exists(cursor, table: str, column: str) -> bool:
    cursor.execute(f"PRAGMA table_info({table});")
    return any(row[1] == column for row in cursor.fetchall())


def add_column(cursor, table: str, name: str, sql_type: str):
    stmt = f"ALTER TABLE {table} ADD COLUMN {name} {sql_type};"
    cursor.execute(stmt)
    print(f"Added column {name} ({sql_type})")


def main():
    if not DB_PATH.exists():
        print(f"Database not found at {DB_PATH}. Creating empty DB with schema...")
        # Create a fresh DB with the base ``schemes`` table (id, name, etc.)
        # Minimal schema to allow migration to run; the ORM can later create the table.
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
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
        conn.close()
        print("Base table created.")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    table = "schemes"
    # Ensure the table exists (if not, ORM would have created it on first run)
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?;", (table,))
    if not cur.fetchone():
        print(f"Table '{table}' does not exist – creating minimal schema.")
        # Minimal creation (same as above) – we reuse the code block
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

    for col_name, sql_type in NEW_COLUMNS:
        if not column_exists(cur, table, col_name):
            add_column(cur, table, col_name, sql_type)
        else:
            print(f"Column already present: {col_name}")

    conn.commit()
    conn.close()
    print("Migration finished.")

if __name__ == "__main__":
    main()
