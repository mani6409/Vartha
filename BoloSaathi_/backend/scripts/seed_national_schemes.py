#!/usr/bin/env python3
"""Seed the database with both legacy scheme JSON and the new national schemes.

Run with:
    python3 backend/scripts/seed_national_schemes.py
"""
import sys
from bolosaathi.backend.app.database.connection import SessionLocal
from bolosaathi.backend.app.database.seed import seed_schemes, seed_national_schemes

def main() -> int:
    db = SessionLocal()
    try:
        # First seed the old generic scheme file (if needed)
        try:
            seed_schemes(db)
            print("✅ Legacy schemes seeded (if any).")
        except Exception as e:
            print(f"⚠️ Legacy seeding error (ignored): {e}")
        # Then seed the national schemes
        seed_national_schemes(db)
        print("✅ National schemes seeded successfully.")
    except Exception as exc:
        print(f"❌ Seeding failed: {exc}")
        return 1
    finally:
        db.close()
    return 0

if __name__ == "__main__":
    sys.exit(main())
