import json
from datetime import date, datetime
from pathlib import Path
from sqlalchemy.orm import Session
from .models import Scheme

DATA_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "national_schemes.json"

def _parse_date(value):
    if not value:
        return None
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None

def seed_national_schemes(db: Session):
    """Idempotently seed the bundled national catalogue into the current schema."""
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Scheme data file not found: {DATA_PATH}")
    with DATA_PATH.open("r", encoding="utf-8") as f:
        records = json.load(f)

    for item in records:
        scheme_key = item.get("scheme_id")
        if not scheme_key:
            continue
        exists = db.query(Scheme).filter(Scheme.scheme_id == scheme_key).first()
        if exists:
            continue
        db.add(Scheme(
            scheme_id=scheme_key,
            scheme_name=item["scheme_name"],
            scheme_name_hi=item.get("scheme_name_hi"),
            scheme_level=item.get("scheme_level") or "Central",
            state=item.get("state") or "ALL_INDIA",
            department=item.get("department"),
            category=item.get("category"),
            description=item.get("description"),
            benefits=item.get("benefits"),
            eligibility=item.get("eligibility"),
            documents=item.get("documents"),
            application_process=item.get("application_process"),
            application_url=item.get("application_url"),
            official_source_url=item.get("official_source_url"),
            status=item.get("status") or "Unverified",
            last_verified=_parse_date(item.get("last_verified")),
            source_language=item.get("source_language"),
            keywords=item.get("keywords"),
            description_hi=item.get("description_hi"),
            description_en=item.get("description_en"),
        ))
    db.commit()

# Backward-compatible name used by older startup code.
seed_schemes = seed_national_schemes
