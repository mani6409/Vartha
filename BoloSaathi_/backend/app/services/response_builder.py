from typing import List, Tuple
from ..database.models import Scheme

def build_response(intent: str, schemes: List[Scheme], language: str, original_message: str):
    is_hi = (language or "en").startswith("hi")
    if not schemes:
        reply = "मुझे अभी इस प्रश्न से जुड़ी योजना नहीं मिली। कृपया योजना का नाम या अपना राज्य बताएं।" if is_hi else "I couldn't find a matching scheme. Try naming the scheme or telling me your state."
        return reply, True, None, None

    scheme = schemes[0]
    name = scheme.scheme_name_hi if is_hi and scheme.scheme_name_hi else scheme.scheme_name
    url = scheme.official_source_url or scheme.application_url

    fields = {
        "benefits": (scheme.benefits, "लाभ" if is_hi else "Benefits"),
        "eligibility": (scheme.eligibility, "पात्रता" if is_hi else "Eligibility"),
        "documents": (scheme.documents, "आवश्यक दस्तावेज़" if is_hi else "Required documents"),
        "application": (scheme.application_process, "आवेदन प्रक्रिया" if is_hi else "Application process"),
    }
    if intent in fields:
        info, label = fields[intent]
        if info:
            reply = f"{name} — {label}: {info}"
        else:
            reply = (f"{name} के लिए यह जानकारी अभी उपलब्ध नहीं है। आधिकारिक स्रोत देखें।" if is_hi
                     else f"{name}: that detail is not in the current catalogue. Please check the official source.")
    else:
        description = scheme.description_hi if is_hi and scheme.description_hi else (scheme.description or scheme.description_en or "")
        reply = f"{name}: {description}" if description else (f"{name} के बारे में विवरण उपलब्ध नहीं है।" if is_hi else f"Details for {name} are not available yet.")

    # Be explicit that catalogue content is guidance, not an eligibility decision.
    caveat = "पात्रता और आवेदन की ताज़ा जानकारी आधिकारिक पोर्टल पर जाँचें।" if is_hi else "Please verify current eligibility and application details on the official portal."
    reply = f"{reply}\n\n{caveat}"
    return reply, False, [scheme.id], [url] if url else None
