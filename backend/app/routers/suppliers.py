from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from typing import Optional

from app.database import get_db
from app.models.models import Supplier, Capability, Certification
from app.schemas.schemas import SupplierSummary, SupplierDetail, CompareRequest
from app.services.risk_engine import compute_risk_score, _cert_status
from app.services.report_generator import generate_supplier_report

router = APIRouter(prefix="/api/suppliers", tags=["suppliers"])


def _attach_risk(supplier: Supplier) -> dict:
    result = compute_risk_score(supplier)
    data = SupplierDetail.model_validate(supplier).model_dump()
    data["risk_score"] = result["risk_score"]
    data["risk_breakdown"] = result["breakdown"]
    data["risk_notes"] = result["notes"]
    # attach computed status per certification (active/expired/unverified)
    for cert_out, cert_obj in zip(data["certifications"], supplier.certifications):
        cert_out["status"] = _cert_status(cert_obj)
    return data


@router.get("/", response_model=list[SupplierSummary])
def search_suppliers(
    q: Optional[str] = Query(None, description="search text: company name, industry, or capability"),
    state: Optional[str] = None,
    min_risk: Optional[float] = None,
    capability: Optional[str] = None,
    certification: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Supplier).options(
        joinedload(Supplier.capabilities),
        joinedload(Supplier.certifications),
        joinedload(Supplier.reviews),
    )

    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                Supplier.company_name.ilike(like),
                Supplier.industry.ilike(like),
                Supplier.description.ilike(like),
            )
        )
    if state:
        query = query.filter(Supplier.state.ilike(state))
    if capability:
        query = query.join(Capability).filter(Capability.capability.ilike(f"%{capability}%"))
    if certification:
        query = query.join(Certification).filter(Certification.name.ilike(f"%{certification}%"))

    suppliers = query.distinct().all()

    results = []
    for s in suppliers:
        risk = compute_risk_score(s)
        if min_risk is not None and risk["risk_score"] < min_risk:
            continue
        summary = SupplierSummary.model_validate(s).model_dump()
        summary["risk_score"] = risk["risk_score"]
        results.append(summary)

    results.sort(key=lambda r: r["risk_score"], reverse=True)
    return results


@router.get("/{supplier_id}", response_model=SupplierDetail)
def get_supplier(supplier_id: int, db: Session = Depends(get_db)):
    supplier = (
        db.query(Supplier)
        .options(
            joinedload(Supplier.capabilities),
            joinedload(Supplier.certifications),
            joinedload(Supplier.reviews),
        )
        .filter(Supplier.supplier_id == supplier_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return _attach_risk(supplier)


@router.get("/{supplier_id}/report")
def download_supplier_report(supplier_id: int, db: Session = Depends(get_db)):
    supplier = (
        db.query(Supplier)
        .options(
            joinedload(Supplier.capabilities),
            joinedload(Supplier.certifications),
            joinedload(Supplier.reviews),
        )
        .filter(Supplier.supplier_id == supplier_id)
        .first()
    )
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    pdf_bytes = generate_supplier_report(supplier)
    filename = f"SupplierIQ_Report_{supplier.company_name.replace(' ', '_').replace(',', '')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/compare")
def compare_suppliers(payload: CompareRequest, db: Session = Depends(get_db)):
    if len(payload.supplier_ids) < 2:
        raise HTTPException(status_code=400, detail="Provide at least 2 supplier_ids to compare")

    suppliers = (
        db.query(Supplier)
        .options(
            joinedload(Supplier.capabilities),
            joinedload(Supplier.certifications),
            joinedload(Supplier.reviews),
        )
        .filter(Supplier.supplier_id.in_(payload.supplier_ids))
        .all()
    )
    if len(suppliers) != len(payload.supplier_ids):
        raise HTTPException(status_code=404, detail="One or more supplier_ids not found")

    return [_attach_risk(s) for s in suppliers]
