import re
from typing import List, Tuple

from sqlalchemy.orm import Session

from ..database.models import Scheme

# Hyphen-like characters: the catalogue uses non-breaking hyphens (PM‑KISAN,
# e‑NAM) while users type "-". Hyphens are dropped so "e-nam", "e‑NAM" and
# "enam" are the same token.
_HYPHENS = re.compile(r"[\-‐‑‒–—−]")
# Split on whitespace and punctuation only; \W would also split Devanagari
# vowel signs off their letters.
_SPLIT = re.compile(r"[\s()\[\]{},.;:!?/&'\"|]+")

# Words that say what the user wants, not which scheme: they match almost
# every scheme and drown out the scheme name.
STOPWORDS = {
    "the", "and", "for", "are", "what", "which", "who", "how", "can", "tell",
    "about", "me", "is", "of", "to", "in", "on", "a", "an", "my", "i", "do",
    "does", "need", "needed", "required", "require", "documents", "document",
    "benefits", "benefit", "eligibility", "eligible", "apply", "application",
    "process", "scheme", "schemes", "yojana", "please", "give", "details",
    "info", "information", "under", "get", "with",
    "के", "की", "का", "को", "में", "है", "हैं", "क्या", "लिए", "बारे", "बताइए",
    "बताओ", "योजना", "कैसे", "कौन", "और", "से",
}

NAME_WEIGHT = 5      # scheme name, Hindi name or short code
KEYWORD_WEIGHT = 3
TEXT_WEIGHT = 1      # description, category, department


def _tokens(text: str | None) -> set[str]:
    if not text:
        return set()
    text = _HYPHENS.sub("", text.lower())
    return {t for t in _SPLIT.split(text) if t}


def _query_terms(query: str) -> list[str]:
    return [t for t in _tokens(query)
            if t not in STOPWORDS and (len(t) > 2 or t.isdigit())]


def score_schemes(query: str, db: Session) -> List[Tuple[int, bool, Scheme]]:
    """Rank schemes for a query; returns (score, names_scheme, scheme), best first.

    names_scheme is True when a query word matches the scheme's name, Hindi
    name, code or keywords, i.e. the user named this scheme.
    """
    terms = _query_terms(query)
    if not terms:
        return []
    scored = []
    for scheme in db.query(Scheme).all():
        name = (_tokens(scheme.scheme_name) | _tokens(scheme.scheme_name_hi)
                | _tokens(scheme.scheme_id))
        keywords = _tokens(scheme.keywords)
        text = (_tokens(scheme.category) | _tokens(scheme.department)
                | _tokens(scheme.description) | _tokens(scheme.description_hi)
                | _tokens(scheme.description_en))
        score, named = 0, False
        for term in terms:
            if term in name:
                score += NAME_WEIGHT
                named = True
            elif term in keywords:
                score += KEYWORD_WEIGHT
                named = True
            elif term in text:
                score += TEXT_WEIGHT
        if score:
            scored.append((score, named, scheme))
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored


def retrieve_schemes(query: str, db: Session) -> List[Scheme]:
    """Search scheme names, codes, keywords and descriptions; best matches first."""
    if not _query_terms(query):
        return db.query(Scheme).limit(5).all()
    return [scheme for _, _, scheme in score_schemes(query, db)[:5]]
