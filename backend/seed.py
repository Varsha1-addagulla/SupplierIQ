"""
Run: python seed.py

Real data, not invented. Every supplier here was individually sourced and
sanity-checked (ThomasNet, ZoomInfo, Datanyze, RocketReach, company sites,
and — for two of them — actual downloaded ISO certificate PDFs) during a
manual research pass. Notes on data quality are preserved in code comments
below because they matter as much as the numbers:

- 4 companies were found and REJECTED before making this list: Owens
  Industries (actually Wisconsin), RivCut (actually California, admits it
  on their own site), Roberson Machine Co (templated SEO copy, Missouri
  phone number), Modern Industries (actually Pennsylvania; "Texas" presence
  is a 1-person testing lab). None of that is in here — this file is only
  the survivors.
- Two suppliers have real, individually-verified ISO 9001:2015 certificates:
  Lewis Engineering (active, expires 2028-01-27) and Special Products & Mfg
  (active, cert renewed 2026-04-08, expires 2029-05-12 — an EARLIER
  ThomasNet-cached PDF for this same cert number had shown a 2026-05-12
  expiration, initially logged as expired; the company's own current site
  showed the registrar had since renewed it). All Metals Fabricating's
  ThomasNet listing separately showed a stale/defunct ISO 9001:2008 cert,
  while their own site has a current active ISO 9001:2015. Both cases are
  the same underlying lesson: directory-cached certificate documents can
  lag a company's actual current status — verify against the company's own
  current site, not just whatever a directory has cached.
- Everything else marked verified=False is a self-reported claim off a
  company's own marketing page or a directory listing — NOT independently
  checked against a certificate. Don't upgrade these to verified without
  actually doing that check.
- Employee/revenue/founding-year gaps are left as None rather than guessed.
  A real dataset has gaps. Don't fill them with invented numbers.
"""
from datetime import date
from app.database import SessionLocal, Base, engine
from app.models.models import Supplier, Capability, Certification, Review

Base.metadata.create_all(bind=engine)
db = SessionLocal()

db.query(Review).delete()
db.query(Certification).delete()
db.query(Capability).delete()
db.query(Supplier).delete()
db.commit()

SUPPLIERS = [
    dict(
        company_name="Halsey Manufacturing", industry="CNC Machining",
        city="Denton", state="TX", website="https://www.halseymfg.com",
        description="CNC machining shop serving aerospace, automotive, medical, and telecommunications industries since 1979.",
        employee_size=7, year_founded=1979, lead_time_days=None, international_shipping=False,
        capabilities=["CNC Turning", "CNC Milling", "Laser Engraving", "3D Printing"],
        certs=[],
    ),
    dict(
        company_name="Rigid Concepts LLC", industry="CNC Machining / Engineering",
        city="Van Alstyne", state="TX", website="https://rigidconcepts.com",
        description="CNC/5-axis machining and engineering & design services for aerospace, defense, and medical. "
                     "NOTE: independent sources (BBB, LinkedIn, Buzzfile) describe this as a small 1-10 person "
                     "engineering/design firm - a scale mismatch against their marketing claim of '22 CNC machines, "
                     "6 five-axis centers.' Flagged, not resolved.",
        employee_size=8, year_founded=None, lead_time_days=None, international_shipping=False,
        capabilities=["CNC Machining", "5-Axis Machining", "Product Design"],
        certs=[("ISO9001", False, None), ("ITAR", False, None)],
    ),
    dict(
        company_name="B&R Productions", industry="CNC Machining",
        city="New Waverly", state="TX", website="https://www.bandrproduction.com",
        description="CNC turning/milling/manual machining for aerospace, defense, oil & gas, medical device, and "
                     "industrial clients since 1994. NOTE: runs identical templated marketing copy across a dozen "
                     "city-specific landing pages with unverifiable superlative claims - company itself is "
                     "confirmed real and Texas-based via independent directories, but treat marketing claims with skepticism.",
        employee_size=None, year_founded=1994, lead_time_days=None, international_shipping=False,
        capabilities=["CNC Turning", "CNC Milling", "Manual Machining", "Deep Hole Drilling"],
        certs=[("ISO9001", False, None)],
    ),
    dict(
        company_name="Beacon Industries", industry="CNC Machining",
        city="Dallas", state="TX", website="https://www.beaconind.com",
        description="Complex machined structural parts and assemblies for aerospace OEMs, Tier 1, and Tier 2 "
                     "manufacturers since 1976. NOTE: employee count sources disagree (ZoomInfo: 75, RocketReach: 13) "
                     "- using RocketReach figure since it is paired with a specific named president and revenue figure.",
        employee_size=13, year_founded=1976, lead_time_days=None, international_shipping=False,
        capabilities=["CNC Machining", "Structural Assembly"],
        certs=[],
    ),
    dict(
        company_name="Applegate EDM", industry="EDM / Precision Machining",
        city="Dallas", state="TX", website="https://precisionaeroholdings.com",
        description="Wire/sinker/hole-drill EDM services for aerospace, defense, and energy, 40+ years in operation.",
        employee_size=None, year_founded=None, lead_time_days=None, international_shipping=False,
        capabilities=["EDM", "Wire EDM", "Sinker EDM", "Hole Drilling"],
        certs=[("AS9100D", False, None), ("ISO9001", False, None)],
    ),
    dict(
        company_name="Icon Machine", industry="CNC Machining",
        city="Irving", state="TX", website="https://precisionaeroholdings.com",
        description="5-axis CNC milling and turning for aerospace and defense clients.",
        employee_size=None, year_founded=None, lead_time_days=None, international_shipping=False,
        capabilities=["5-Axis Machining", "CNC Milling", "CNC Turning"],
        certs=[("AS9100D", False, None), ("ISO9001", False, None)],
    ),
    dict(
        company_name="Owens Machine and Tool", industry="CNC Machining / Tooling",
        city="Decatur", state="TX", website="https://precisionaeroholdings.com",
        description="Multi-axis machining and tooling for defense and aerospace, woman-owned business since 1983.",
        employee_size=None, year_founded=1983, lead_time_days=None, international_shipping=False,
        capabilities=["CNC Machining", "Tooling", "Multi-Axis Machining"],
        certs=[("ISO9001", False, None), ("AS9100", False, None)],
    ),
    dict(
        company_name="AJ Medical Manufacturing", industry="Medical Device Contract Manufacturing",
        city="Houston", state="TX", website=None,
        description="FDA-registered contract manufacturer for medical device components.",
        employee_size=None, year_founded=None, lead_time_days=None, international_shipping=False,
        capabilities=["Medical Device Manufacturing"],
        certs=[("ISO13485", False, None), ("FDA", False, None)],
    ),
    dict(
        company_name="Centex Machining (Fathom)", industry="CNC Machining / Medical",
        city="Round Rock", state="TX", website=None,
        description="CNC machining for medical device and semiconductor clients, part of the Fathom manufacturing network.",
        employee_size=None, year_founded=None, lead_time_days=None, international_shipping=False,
        capabilities=["CNC Machining"],
        certs=[("ISO9001", False, None), ("ISO13485", False, None), ("FDA", False, None)],
    ),
    dict(
        company_name="Special Products & Mfg., Inc.", industry="Sheet Metal Fabrication / Contract Manufacturing",
        city="Rockwall", state="TX", website=None,
        description="Precision sheet metal fabrication, laser cutting, machining, electromechanical assembly for "
                     "aerospace, medical, and other OEM clients since 1963. Three TX facilities: Rockwall, Round "
                     "Rock, Fate. CORRECTED FINDING: a ThomasNet-cached certificate PDF (Cert No. 49626) showed an "
                     "expiration of 2026-05-12, which was initially logged as an expired cert. The company's OWN "
                     "current site shows the SAME certificate number renewed by the issuing registrar (ABS Quality "
                     "Evaluations): effective 2026-04-08, expiring 2029-05-12 - active. This is the second time in "
                     "this dataset (see All Metals Fabricating) that a directory-cached cert PDF was stale relative "
                     "to the company's own current documentation - a repeatable pattern, not a one-off. Logged as "
                     "active per the company's current primary source.",
        employee_size=350, year_founded=1963, lead_time_days=None, international_shipping=False,
        capabilities=["Laser Cutting", "Sheet Metal Fabrication", "CNC Machining", "Electromechanical Assembly", "Powder Coating"],
        certs=[("ISO9001", True, date(2029, 5, 12))],  # verified=True, active (renewed 2026-04-08)
    ),
    dict(
        company_name="Lewis Engineering Company", industry="CNC Machining / Metal Stamping",
        city="Marshall", state="TX", website=None,
        description="Family-owned precision metal components manufacturer for defense, aerospace, automotive, and "
                     "oil/gas since 1961. HUBZone small business. VERIFIED via downloaded certificate PDF: "
                     "ISO 9001:2015, Cert No. 21488, active, issued 2025-01-27, expires 2028-01-27.",
        employee_size=30, year_founded=1961, lead_time_days=None, international_shipping=False,
        capabilities=["CNC Machining", "Metal Stamping", "Chromate Plating", "Welding", "Assembly"],
        certs=[("ISO9001", True, date(2028, 1, 27))],
    ),
    dict(
        company_name="All Metals Fabricating, Inc.", industry="Sheet Metal Fabrication / CNC Machining",
        city="Allen", state="TX", website=None,
        description="Precision sheet metal fabrication for medical, automotive, aerospace, defense, and energy since "
                     "1953. NOTE: ThomasNet listing shows a stale/defunct ISO 9001:2008 certificate (that standard "
                     "version was retired industry-wide in 2018). Company's OWN website shows a current, genuine "
                     "ISO 9001:2015 certificate (re-registered 2023-09-18, expires 2026-09-18, next surveillance "
                     "audit due 2026-07-18 - imminent). Logged as the active current cert per primary source.",
        employee_size=75, year_founded=1953, lead_time_days=None, international_shipping=False,
        capabilities=["Laser Cutting", "CNC Punching", "CNC Machining", "Forming", "Robotic Welding"],
        certs=[("ISO9001", True, date(2026, 9, 18))],
    ),
    dict(
        company_name="Midland Manufacturing Company", industry="Metal Casting (general industrial)",
        city="Fort Worth", state="TX", website=None,
        description="Brass, bronze, and aluminum castings for general industrial applications since 1889. Does NOT "
                     "serve aerospace or medical - kept in dataset as an off-niche contrast case.",
        employee_size=25, year_founded=1889, lead_time_days=None, international_shipping=False,
        capabilities=["Casting", "CNC Finishing", "Heat Treating"],
        certs=[],
    ),
    dict(
        company_name="Radke Machine & Tool", industry="CNC Machining (general industrial)",
        city="Hubbard", state="TX", website=None,
        description="5-axis CNC machining for prison hardware and oil & gas industries. Does NOT serve aerospace "
                     "or medical - kept in dataset as an off-niche contrast case.",
        employee_size=25, year_founded=None, lead_time_days=None, international_shipping=False,
        capabilities=["5-Axis Machining", "CNC Turning", "Welding"],
        certs=[],
    ),
]

for s in SUPPLIERS:
    supplier = Supplier(
        company_name=s["company_name"], industry=s["industry"], city=s["city"], state=s["state"],
        country="USA", website=s["website"], description=s["description"],
        employee_size=s["employee_size"], year_founded=s["year_founded"],
        lead_time_days=s["lead_time_days"], international_shipping=s["international_shipping"],
    )
    db.add(supplier)
    db.flush()

    for cap in s["capabilities"]:
        db.add(Capability(supplier_id=supplier.supplier_id, capability=cap))
    for name, verified, expiration in s["certs"]:
        db.add(Certification(
            supplier_id=supplier.supplier_id, name=name,
            verified=verified, expiration_date=expiration,
        ))

db.commit()
print(f"Seeded {len(SUPPLIERS)} real, individually-sourced suppliers.")
db.close()
