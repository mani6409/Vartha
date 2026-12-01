from datetime import date
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

class SchemeBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    scheme_id: str = Field(..., description="Unique scheme identifier")
    scheme_name: str
    scheme_name_hi: Optional[str] = None
    scheme_level: str
    state: Optional[str] = None
    department: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    benefits: Optional[str] = None
    eligibility: Optional[str] = None
    documents: Optional[str] = None
    application_process: Optional[str] = None
    application_url: Optional[str] = None
    official_source_url: Optional[str] = None
    status: Optional[str] = None
    last_verified: Optional[date] = None
    source_language: Optional[str] = None
    keywords: Optional[str] = None
    description_hi: Optional[str] = None
    description_en: Optional[str] = None
    source_url: Optional[str] = None

class SchemeOut(SchemeBase):
    id: int
