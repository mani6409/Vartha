"""Migration script to add new columns to the `schemes` table.

Run with:
    python -m bolosaathi.backend.scripts.migrate_add_scheme_fields

The script inspects the existing SQLite database, detects which of the
new fields defined in the updated ORM are missing, and issues the appropriate
`ALTER TABLE` statements. It is safe to run multiple times – only missing
columns will be added.
"""
import sys
from sqlalchemy import inspect, String, Text, Date
from sqlalchemy.exc import OperationalError
from bolosaathi.backend.app.database.connection import engine, Base

# List of new columns to ensure exist (name, SQLAlchemy type, nullable flag)
NEW_COLUMNS = [
    ("scheme_id", String, False),
    ("scheme_name", String, False),
    ("scheme_name_hi", String, True),
    ("scheme_level", String, False),
    ("state", String, True),
    ("department", String, True),
    ("category", String, True),
    ("description", Text, True),
    ("benefits", Text, True),
    ("eligibility", Text, True),
    ("documents", Text, True),
    ("application_process", Text, True),
    ("application_url", String, True),
    ("official_source_url", String, True),
    ("status", String, True),
    ("last_verified", Date, True),
    ("source_language", String, True),
    # Legacy aliases kept for compatibility
    ("keywords", String, True),
    ("description_hi", Text, True),
    ("description_en", Text, True),
    ("source_url", String, True),
]


def column_exists(inspector, table_name, column_name):
    """Return True if `column_name` exists in `table_name`."""
    return any(col["name"] == column_name for col in inspector.get_columns(table_name))


def add_column(table_name: str, column_name: str, column_type, nullable: bool):
    """Execute an ALTER TABLE to add a column.

    SQLite can only add a column; it cannot modify or drop existing ones.
    We add the column as nullable (or with a default) because NOT NULL
    constraints are not supported without a default value.
    """
    nullable_sql = "" if nullable else " NOT NULL"
    sql_type = {
        String: "VARCHAR",
        Text: "TEXT",
        Date: "DATE",
    }.get(column_type, "VARCHAR")
    stmt = f"ALTER TABLE {table_name} ADD COLUMN {column_name} {sql_type}{nullable_sql};"
    try:
        with engine.begin() as conn:
            conn.execute(stmt)
        print(f"Added column: {column_name}")
    except OperationalError as e:
        print(f"Failed to add {column_name}: {e}")


def main():
    inspector = inspect(engine)
    table_name = "schemes"
    if not inspector.has_table(table_name):
        print(f"Table '{table_name}' does not exist – creating via ORM metadata.")
        Base.metadata.create_all(bind=engine)
        return

    for col_name, col_type, nullable in NEW_COLUMNS:
        if not column_exists(inspector, table_name, col_name):
            add_column(table_name, col_name, col_type, nullable)
        else:
            print(f"Column already present: {col_name}")

    print("Migration complete.")

if __name__ == "__main__":
    sys.exit(main())