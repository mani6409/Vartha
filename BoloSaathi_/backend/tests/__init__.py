import os, sys
# Use a file‑based SQLite DB for isolated test runs (persist across connections)
os.environ['DATABASE_URL'] = 'sqlite:///test.db'
# Add project root to sys.path so imports work
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'backend')))
# Initialize DB schema and seed data
from app.database.connection import engine, Base
from app.database.seed import seed_schemes
from app.database.connection import SessionLocal
Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    seed_schemes(db)

