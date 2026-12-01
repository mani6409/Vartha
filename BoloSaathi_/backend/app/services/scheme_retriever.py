from typing import List
from sqlalchemy.orm import Session
from ..database.models import Scheme

def retrieve_schemes(query: str, db: Session) -> List[Scheme]:
    """Search scheme names, categories, descriptions and keywords; rank best matches."""
    terms = [t for t in query.lower().split() if len(t) > 2]
    candidates = db.query(Scheme).all()
    if not terms:
        return candidates[:5]

    scored = []
    for scheme in candidates:
        haystack = " ".join(filter(None, [
            scheme.scheme_id, scheme.scheme_name, scheme.scheme_name_hi,
            scheme.category, scheme.department, scheme.description,
            scheme.keywords, scheme.description_hi, scheme.description_en,
        ])).lower()
        score = sum(3 if term in (scheme.scheme_id or "").lower() else 1 for term in terms if term in haystack)
        if score:
            scored.append((score, scheme))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [scheme for _, scheme in scored[:5]]
