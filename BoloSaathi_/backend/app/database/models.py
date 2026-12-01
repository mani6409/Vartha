from sqlalchemy import Column, Integer, String, Text, Date
from .connection import Base

class Scheme(Base):
    __tablename__ = "schemes"

    # Core identifier
    id = Column(Integer, primary_key=True, index=True)
    scheme_id = Column(String, unique=True, nullable=False)
    scheme_name = Column(String, nullable=False)
    scheme_name_hi = Column(String, nullable=True)
    scheme_level = Column(String, nullable=False)  # Central / State / UT
    state = Column(String, nullable=True)  # State name or ALL_INDIA
    department = Column(String, nullable=True)
    category = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    benefits = Column(Text, nullable=True)
    eligibility = Column(Text, nullable=True)
    documents = Column(Text, nullable=True)
    application_process = Column(Text, nullable=True)
    application_url = Column(String, nullable=True)
    official_source_url = Column(String, nullable=True)
    status = Column(String, nullable=True)  # Active / Closed / Discontinued / Unverified
    last_verified = Column(Date, nullable=True)
    source_language = Column(String, nullable=True)
    # Legacy/short fields kept for backward compatibility
    keywords = Column(String, nullable=True)
    description_hi = Column(Text, nullable=True)
    description_en = Column(Text, nullable=True)

