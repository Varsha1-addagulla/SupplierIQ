"""
SupplierIQ database models.

Design note: risk_score is NOT stored as a static column that gets typed in
manually. It's computed from certifications + reviews + capabilities via
services/risk_engine.py and cached onto the AIReport table. This matters —
if you hardcode risk scores, there's no analytical story to tell in an
interview. The whole point is that the score is derived.
"""
from sqlalchemy import (
    Column, Integer, String, Float, ForeignKey, Date, Text, Boolean
)
from sqlalchemy.orm import relationship
from app.database import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    supplier_id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String, nullable=False, index=True)
    industry = Column(String, index=True)
    city = Column(String)
    state = Column(String)
    country = Column(String, default="USA")
    website = Column(String)
    description = Column(Text)
    employee_size = Column(Integer)
    year_founded = Column(Integer)
    lead_time_days = Column(Integer)  # avg quoted lead time, drives comparisons
    international_shipping = Column(Boolean, default=False)

    capabilities = relationship("Capability", back_populates="supplier", cascade="all, delete-orphan")
    certifications = relationship("Certification", back_populates="supplier", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="supplier", cascade="all, delete-orphan")
    ai_report = relationship("AIReport", back_populates="supplier", uselist=False, cascade="all, delete-orphan")


class Capability(Base):
    __tablename__ = "capabilities"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"))
    capability = Column(String, index=True)  # e.g. "Laser Cutting", "CNC"

    supplier = relationship("Supplier", back_populates="capabilities")


class Certification(Base):
    """
    verified=True means an actual certificate document was checked (not just
    a badge/claim on a marketing page). expiration_date, when present, lets
    the risk engine distinguish a verified-and-active cert from a
    verified-but-lapsed one — these are meaningfully different risk levels,
    discovered the hard way while sourcing real supplier data (Special
    Products & Mfg's ISO 9001:2015 cert was genuine but expired 2026-05-12).
    """
    __tablename__ = "certifications"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"))
    name = Column(String, index=True)  # e.g. "ISO9001", "AS9100", "FDA"
    verified = Column(Boolean, default=False)  # certificate document checked vs self-reported claim
    expiration_date = Column(Date, nullable=True)  # null = unknown/not applicable

    supplier = relationship("Supplier", back_populates="certifications")


class Review(Base):
    """
    mentions_late_delivery / mentions_quality_issue are structured flags, not
    NLP sentiment analysis on free text. Consistent with the rest of this
    engine's design: a human (or a documented keyword rule) tags what a
    review actually says, so the risk score stays explainable in one
    sentence rather than depending on a black-box interpretation of text.
    """
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"))
    review = Column(Text)
    rating = Column(Float)  # 1-5
    source = Column(String)  # "Google", "ThomasNet", etc.
    date = Column(Date)
    mentions_late_delivery = Column(Boolean, default=False)
    mentions_quality_issue = Column(Boolean, default=False)

    supplier = relationship("Supplier", back_populates="reviews")


class AIReport(Base):
    """
    Cached output of the risk engine. Recomputed whenever underlying
    certifications/reviews/capabilities change — never edited by hand.
    """
    __tablename__ = "ai_reports"

    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id"), unique=True)
    summary = Column(Text)
    risk_score = Column(Float)
    strengths = Column(Text)       # JSON-encoded list
    weaknesses = Column(Text)      # JSON-encoded list
    recommendations = Column(Text) # JSON-encoded list

    supplier = relationship("Supplier", back_populates="ai_report")
