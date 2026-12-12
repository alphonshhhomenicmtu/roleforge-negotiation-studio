# RoleForge Negotiation Studio

Bilingual (CN / EN) **Modular AI Role & Isolated RAG Negotiation Simulator** built with FastAPI, PostgreSQL/`pgvector`-compatible multi-tenant retrieval, deterministic quantitative negotiation rubric scoring, and a zero-API-key static interactive frontend ready for GitHub Pages.

## Key Engineering Highlights

1. **Config-Driven Modular Role Engine (`backend/schemas.py`, `backend/app.py`)**
   - Create and publish new negotiation personas (`opening_anchor`, `concession_floor`, `batna`, `allowed_doc_ids`, arbitrary `custom_attributes`, and pluggable `llm_config`) via REST API with zero database schema migrations.
2. **Strict Tenant & Role RAG Isolation (`backend/rag_store.py`)**
   - Every retrieval query enforces `(tenant_id, role_id, allowed_doc_ids)` scoping and returns exact `[doc_id · section · page]` citations plus cosine similarity scores.
   - Ships with PostgreSQL + `pgvector` DDL (`GET /api/v1/pgvector-schema`) and deterministic SHA-256 GDPR erasure receipts (`DELETE /api/v1/roles/{role_id}/docs`).
3. **Pluggable LLM Gateway (`backend/llm_gateway.py`)**
   - Runs 100% offline with zero API keys by default (`offline_deterministic`) while exposing clean environment-variable hooks (`ROLEFORGE_LLM_BASE_URL`, `ROLEFORGE_LLM_API_KEY`, `ROLEFORGE_LLM_MODEL`) for any OpenAI-compatible provider.
4. **4-Axis Quantitative Negotiation Rubric (`backend/rubric.py`)**
   - Scores every dialogue 0-100 across Price Concession Discipline (25), BATNA Preservation (25), Objection Handling (25), and Citation Grounding (25), with 1-click Markdown debrief export and SHA-256 transcript digest.
5. **Zero-Key Static Interactive Frontend (`web/`)**
   - Instant CN / EN language toggle, 3 realistic presets (Enterprise SaaS Procurement, Cross-Border OEM Supplier Terms, AI Platform Milestone & Deposit), live custom-role creator, isolated knowledge-doc drawer with cross-tenant isolation probe, inline SVG 4-axis rubric radar, and 1-click Markdown debrief download.

## Quick Start

> **Requires Python 3.10+** (see `pyproject.toml`; uses PEP 604 `|` union annotations in Pydantic schemas).

```bash
# 1. Run backend test suite (26+ automated tests, zero API keys required)
pytest -q

# 2. Launch FastAPI + Interactive Studio locally
uvicorn backend.app:app --reload --port 8000

# 3. Or launch full stack with PostgreSQL + pgvector via Docker Compose
docker compose up --build
```

Open `http://127.0.0.1:8000/` for the interactive studio or `http://127.0.0.1:8000/docs` for live OpenAPI Swagger docs. The `web/` directory can also be deployed directly to GitHub Pages with zero backend required.
