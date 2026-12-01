import re

PATTERNS = {
    "documents": [r"\bdocument(s)?\b", r"\bpaperwork\b", r"दस्तावेज", r"कागजात"],
    "eligibility": [r"\beligib(le|ility)\b", r"\bwho can apply\b", r"पात्रता", r"कौन आवेदन"],
    "benefits": [r"\bbenefit(s)?\b", r"\bhow much\b", r"लाभ", r"कितना पैसा"],
    "application": [r"\bhow to apply\b", r"\bapply\b", r"application process", r"आवेदन", r"कैसे अप्लाई"],
    "scheme_info": [r"\bwhat is\b", r"\btell me about\b", r"जानकारी", r"बताइए"],
    "general": [r"^(hi|hello|namaste)|नमस्ते", r"\bhelp\b", r"मदद"],
}

def detect_intent(message: str) -> str:
    msg = (message or "").strip().lower()
    for intent, patterns in PATTERNS.items():
        if any(re.search(pattern, msg, re.IGNORECASE) for pattern in patterns):
            return intent
    return "scheme_search"
