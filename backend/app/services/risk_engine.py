"""
Risk scoring engine.

DELIBERATELY rule-based and transparent instead of an LLM black box. When
someone in an interview asks "how does the 84 get calculated," you need a
30-second answer you can say out loud, not "the AI decided."

Score components (100 pts total), REVISED after real-data testing exposed
a flaw — a large supplier with an EXPIRED certification was outscoring a
smaller supplier with an ACTIVE one, because stability points outweighed
the cert penalty. That's backwards: compliance status should function as
something closer to a gate, not just one weighted ingredient a company can
outsize its way past. Fixed two ways below:
  1. Reweighted: certifications 30->35, stability 20->15 (capabilities and
     reviews unchanged at 20 and 30). Compliance now outweighs scale.
  2. Hard cap: ANY expired certification caps the supplier's total score at
     55, regardless of how well they score elsewhere. Modeling a real
     procurement/audit reality — a lapsed safety certification is often
     disqualifying on its own, not just "somewhat concerning."

Score components:
  - Certifications (35 pts): verified+active > verified+expired > self-reported > none
  - Review quality (30 pts): avg rating + volume, with penalties for reviews
    that specifically flag late delivery or quality defects (see below)
  - Operating stability (15 pts): years in business + employee size
  - Capability breadth (20 pts): more capabilities = more resilient to a
    single production line going down

NOTE ON REVIEW FLAGS (mentions_late_delivery / mentions_quality_issue):
this is a real, working mechanism, not a placeholder — but none of the 14
suppliers currently in seed.py have sourced review text, so it scores 0.0
penalty across the board today. Populating real review data with real
delivery/quality complaints is future sourcing work, not a code gap.
"""
import math
from datetime import date
from app.models.models import Supplier


CERT_WEIGHTS = {
    "ISO9001": 9, "ISO 9001:2015": 9, "ISO13485": 9, "ISO 13485:2016": 9,
    "AS9100": 9, "AS9100D": 9, "AS9100:2016": 9, "FDA": 7, "UL": 6, "ITAR": 5,
}
DEFAULT_CERT_WEIGHT = 4
EXPIRED_CERT_SCORE_CAP = 55.0


def _cert_status(cert) -> str:
    """
    Three real states, not two — discovered by hand-verifying actual
    certificate PDFs against today's date while sourcing supplier data:
      - "active":     verified document, not expired (or no expiry known)
      - "expired":    verified document, but past its expiration date
      - "unverified": self-reported claim only, no document checked
    """
    if not cert.verified:
        return "unverified"
    if cert.expiration_date and cert.expiration_date < date.today():
        return "expired"
    return "active"


def score_certifications(supplier: Supplier) -> tuple[float, list[str], bool]:
    """Returns (score, notes, has_expired_cert) — the bool drives the hard cap."""
    if not supplier.certifications:
        return 0.0, ["No certifications on file — cannot verify quality/safety compliance"], False

    points = 0.0
    notes = []
    has_expired = False
    for cert in supplier.certifications:
        base = CERT_WEIGHTS.get(cert.name, DEFAULT_CERT_WEIGHT)
        status = _cert_status(cert)

        if status == "active":
            multiplier = 1.0
        elif status == "expired":
            multiplier = 0.35
            has_expired = True
            notes.append(f"{cert.name} certificate is verified but EXPIRED as of {cert.expiration_date}")
        else:
            multiplier = 0.5
            notes.append(f"{cert.name} is self-reported, not independently verified")

        points += base * multiplier

    return min(points, 35.0), notes, has_expired


def score_reviews(supplier: Supplier) -> tuple[float, list[str]]:
    if not supplier.reviews:
        return 10.0, ["No reviews on file — unproven track record, defaulting to neutral-low score"]

    ratings = [r.rating for r in supplier.reviews if r.rating is not None]
    if not ratings:
        return 10.0, ["Reviews present but unrated"]

    avg = sum(ratings) / len(ratings)
    volume_factor = min(math.log2(len(ratings) + 1) / 5, 1.0)
    score = (avg / 5.0) * 30.0 * (0.5 + 0.5 * volume_factor)

    notes = []
    if len(ratings) < 3:
        notes.append(f"Only {len(ratings)} review(s) — low confidence in average rating")

    # Structured delivery/quality flags — NOT sentiment analysis on free text.
    # Each flagged review knocks points off directly and explainably.
    late_count = sum(1 for r in supplier.reviews if r.mentions_late_delivery)
    quality_count = sum(1 for r in supplier.reviews if r.mentions_quality_issue)
    if late_count:
        penalty = min(late_count * 4, 15)
        score -= penalty
        notes.append(f"{late_count} review(s) specifically mention missed/late delivery (-{penalty} pts)")
    if quality_count:
        penalty = min(quality_count * 5, 15)
        score -= penalty
        notes.append(f"{quality_count} review(s) specifically mention product quality defects (-{penalty} pts)")

    return round(max(score, 0.0), 1), notes


def score_stability(supplier: Supplier) -> tuple[float, list[str]]:
    years = (date.today().year - supplier.year_founded) if supplier.year_founded else 0
    employees = supplier.employee_size or 0

    years_score = min(years / 20, 1.0) * 9   # 20+ years = full marks (was 12/20 total)
    size_score = min(employees / 300, 1.0) * 6  # 300+ employees = full marks (was 8/20 total)

    notes = []
    if years < 3:
        notes.append("Founded recently — limited operating history")
    if employees < 10:
        notes.append("Very small headcount — single points of failure risk")

    return round(years_score + size_score, 1), notes


def score_capabilities(supplier: Supplier) -> tuple[float, list[str]]:
    count = len(supplier.capabilities)
    score = min(count / 6, 1.0) * 20
    notes = []
    if count <= 1:
        notes.append("Single-capability supplier — no fallback if that line is down")
    return round(score, 1), notes


def compute_risk_score(supplier: Supplier) -> dict:
    cert_score, cert_notes, has_expired = score_certifications(supplier)
    review_score, review_notes = score_reviews(supplier)
    stability_score, stability_notes = score_stability(supplier)
    capability_score, capability_notes = score_capabilities(supplier)

    total = round(cert_score + review_score + stability_score + capability_score, 1)
    notes = cert_notes + review_notes + stability_notes + capability_notes

    if has_expired and total > EXPIRED_CERT_SCORE_CAP:
        notes.append(
            f"Score capped at {EXPIRED_CERT_SCORE_CAP} — an expired certification is treated as a "
            f"compliance gap that limits overall trust regardless of other strengths"
        )
        total = EXPIRED_CERT_SCORE_CAP

    return {
        "risk_score": total,
        "breakdown": {
            "certifications": cert_score,
            "reviews": review_score,
            "stability": stability_score,
            "capabilities": capability_score,
        },
        "notes": notes,
    }
