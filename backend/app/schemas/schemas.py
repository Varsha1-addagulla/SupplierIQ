from pydantic import BaseModel
from datetime import date
from typing import Optional


class CapabilityOut(BaseModel):
    capability: str
    class Config:
        from_attributes = True


class CertificationOut(BaseModel):
    name: str
    verified: bool
    expiration_date: Optional[date] = None
    status: str = "unverified"  # "active" | "expired" | "unverified" — computed by the API, not stored
    class Config:
        from_attributes = True


class ReviewOut(BaseModel):
    review: Optional[str]
    rating: Optional[float]
    source: Optional[str]
    class Config:
        from_attributes = True


class RiskBreakdown(BaseModel):
    certifications: float
    reviews: float
    stability: float
    capabilities: float


class SupplierSummary(BaseModel):
    supplier_id: int
    company_name: str
    industry: Optional[str]
    city: Optional[str]
    state: Optional[str]
    employee_size: Optional[int]
    year_founded: Optional[int]
    lead_time_days: Optional[int]
    risk_score: Optional[float] = None

    class Config:
        from_attributes = True


class SupplierDetail(SupplierSummary):
    website: Optional[str]
    description: Optional[str]
    international_shipping: Optional[bool]
    capabilities: list[CapabilityOut] = []
    certifications: list[CertificationOut] = []
    reviews: list[ReviewOut] = []
    risk_breakdown: Optional[RiskBreakdown] = None
    risk_notes: list[str] = []

    class Config:
        from_attributes = True


class CompareRequest(BaseModel):
    supplier_ids: list[int]
