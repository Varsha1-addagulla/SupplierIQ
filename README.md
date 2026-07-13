# SupplierIQ

AI-powered supplier intelligence for procurement teams — search, evaluate, and compare suppliers using a transparent, explainable risk-scoring model.

## Current status (be honest about this in interviews)

**Built and working:**
- Supplier search with filters (name, industry, state, capability, certification, min risk score)
- Rule-based risk scoring engine (certifications, review quality, operating stability, capability breadth) — fully explainable, not an LLM black box
- Three-state certification tracking: **active** (verified + current), **expired** (verified but lapsed), **unverified** (self-reported claim only) — each scored differently, not just a true/false flag
- Supplier detail view with risk score breakdown
- **Downloadable PDF risk report per supplier** — generated on-demand from the live risk engine (not a static template), includes company facts, score breakdown with drawn bar charts, certification status, capabilities, and the same explainability notes shown in the UI
- Side-by-side supplier comparison (2–4 suppliers)
- Seeded with **14 real, individually-sourced Texas manufacturers** (not invented data) — see "Data sourcing notes" below

## Data sourcing notes

Every supplier in `seed.py` was individually researched via ThomasNet, ZoomInfo, Datanyze, RocketReach, and company websites — not generated. Two suppliers' certifications were checked against actual downloaded certificate PDFs (Lewis Engineering — active; Special Products & Mfg — genuine but expired 2026-05-12). One supplier (All Metals Fabricating) had a stale/defunct certification on its ThomasNet listing (ISO 9001:2008, a standard retired in 2018) but a current, valid one on its own site — logged per the primary source, not the directory. Four companies were investigated and rejected before making the list because they weren't actually Texas-based despite marketing themselves that way (Owens Industries — Wisconsin; RivCut — California, admits it on their own site; Roberson Machine Co — templated SEO content, Missouri phone number; Modern Industries — Pennsylvania, Texas presence is a single-person testing lab).

This sourcing process is itself part of the project's value: it's a concrete demonstration of the exact fragmentation/verification problem the tool is meant to solve.

**Not built yet — do not claim these on a resume until they exist:**
- AI chat / natural language supplier search
- Semantic search via embeddings
- Favorites / collections
- Production deployment (currently local SQLite + local dev servers only)

## Why the risk score is rule-based, not LLM-generated

If someone asks "how does the 84 get calculated," you need a real answer. The engine in `backend/app/services/risk_engine.py` computes score from 4 weighted components you can explain in one sentence each. An LLM can be layered on top later to generate natural-language summaries of the score — but the number itself stays deterministic and auditable.

## Running locally

### Backend
```bash
cd backend
pip install -r requirements.txt
python seed.py          # populates SQLite with demo data
uvicorn app.main:app --reload --port 8000
```
API docs auto-generated at `http://localhost:8000/docs`.

### Frontend
```bash
cd frontend
npm install
npm run dev              # NOT `npm run preview` — dev server has the /api proxy
```
Opens at `http://localhost:5173`.

## Stack

- **Frontend:** React, TypeScript, Vite, Tailwind CSS, TanStack Query, React Router
- **Backend:** FastAPI, SQLAlchemy, Pydantic
- **Database:** SQLite locally (swap `DATABASE_URL` env var for Postgres/Supabase in prod — one line, not a rewrite, since everything goes through the ORM)

## Next steps (in priority order)

1. Deploy backend (Railway/Render) + frontend (Vercel) + migrate to Supabase Postgres
2. Add AI-generated natural-language summaries (strengths/weaknesses) layered on top of the existing risk breakdown — NOT replacing it
3. Only after 1–2 are real and demoable: semantic search via embeddings
