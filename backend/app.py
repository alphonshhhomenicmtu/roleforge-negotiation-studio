"""FastAPI application for RoleForge Modular AI Role & RAG Negotiation Studio."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from .llm_gateway import NegotiationGateway
from .presets import default_documents, default_roles
from .rag_store import PGVECTOR_DDL, IsolatedRAGStore
from .rubric import build_debrief, score_session
from .schemas import (
    ChatTurnRequest,
    ChatTurnResponse,
    CreateSessionRequest,
    DebriefReport,
    DialogueTurn,
    ErasureReceipt,
    KnowledgeDocument,
    RoleConfig,
    SessionSnapshot,
)


@dataclass
class _SessionRecord:
    session_id: str
    tenant_id: str
    role_id: str
    language: Literal["en", "zh"]
    turns: list[DialogueTurn] = field(default_factory=list)


class RoleForgeEngine:
    """Self-contained multi-tenant orchestration engine backing FastAPI routes and tests."""

    def __init__(self, *, seed_presets: bool = True, allow_live_llm: bool = False) -> None:
        self.roles: dict[tuple[str, str], RoleConfig] = {}
        self.store = IsolatedRAGStore()
        self.gateway = NegotiationGateway(allow_live_llm=allow_live_llm)
        self.sessions: dict[str, _SessionRecord] = {}
        if seed_presets:
            for role in default_roles():
                self.register_role(role)
            for doc in default_documents():
                self.ingest_document(doc)

    def register_role(self, role: RoleConfig) -> RoleConfig:
        self.roles[(role.tenant_id, role.role_id)] = role
        return role

    def get_role(self, tenant_id: str, role_id: str) -> RoleConfig:
        role = self.roles.get((tenant_id, role_id))
        if role is None:
            raise KeyError(f"Role not found for scope ({tenant_id}, {role_id})")
        return role

    def list_roles(self, tenant_id: str | None = None) -> list[RoleConfig]:
        rows = [
            role
            for role in self.roles.values()
            if tenant_id is None or role.tenant_id == tenant_id
        ]
        return sorted(rows, key=lambda r: (r.tenant_id, r.role_id))

    def ingest_document(self, doc: KnowledgeDocument) -> KnowledgeDocument:
        role = self.get_role(doc.tenant_id, doc.role_id)
        self.store.ingest(doc)
        if doc.doc_id not in role.allowed_doc_ids:
            updated = role.model_copy(update={"allowed_doc_ids": [*role.allowed_doc_ids, doc.doc_id]})
            self.roles[(role.tenant_id, role.role_id)] = updated
        return doc

    def create_session(self, req: CreateSessionRequest) -> SessionSnapshot:
        role = self.get_role(req.tenant_id, req.role_id)
        sid = f"rf-{uuid.uuid4().hex[:12]}"
        rec = _SessionRecord(
            session_id=sid,
            tenant_id=role.tenant_id,
            role_id=role.role_id,
            language=req.language,
        )
        self.sessions[sid] = rec
        return SessionSnapshot(
            session_id=sid,
            tenant_id=rec.tenant_id,
            role_id=rec.role_id,
            language=rec.language,
            turns=[],
            rubric=score_session(role, [], language=rec.language),
        )

    def send_turn(self, session_id: str, req: ChatTurnRequest) -> ChatTurnResponse:
        rec = self.sessions.get(session_id)
        if rec is None:
            raise KeyError(f"Session not found: {session_id}")
        if rec.tenant_id != req.tenant_id:
            raise PermissionError("Cross-tenant session access denied")
        role = self.get_role(rec.tenant_id, rec.role_id)
        lang = req.language or rec.language

        citations = self.store.retrieve(
            tenant_id=role.tenant_id,
            role_id=role.role_id,
            query=req.message,
            language=lang,
            allowed_doc_ids=role.allowed_doc_ids or None,
            top_k=3,
        )
        reply_text, detected_offer, provider = self.gateway.generate_reply(
            role=role,
            user_message=req.message,
            citations=citations,
            turn_count=len(rec.turns) // 2,
            language=lang,
        )

        user_turn = DialogueTurn(
            turn_index=len(rec.turns) + 1,
            speaker="user",
            message=req.message,
            detected_offer=detected_offer,
            citations=[],
            provider_used="client",
        )
        counterpart_turn = DialogueTurn(
            turn_index=len(rec.turns) + 2,
            speaker="counterpart",
            message=reply_text,
            detected_offer=None,
            citations=citations,
            provider_used=provider,
        )
        rec.turns.extend([user_turn, counterpart_turn])
        rec.language = lang
        rubric = score_session(role, rec.turns, language=lang)
        return ChatTurnResponse(
            session_id=session_id,
            role_id=role.role_id,
            tenant_id=role.tenant_id,
            user_turn=user_turn,
            counterpart_turn=counterpart_turn,
            rubric=rubric,
        )

    def get_debrief(self, session_id: str, tenant_id: str, language: Literal["en", "zh"] | None = None) -> DebriefReport:
        rec = self.sessions.get(session_id)
        if rec is None:
            raise KeyError(f"Session not found: {session_id}")
        if rec.tenant_id != tenant_id:
            raise PermissionError("Cross-tenant debrief access denied")
        role = self.get_role(rec.tenant_id, rec.role_id)
        return build_debrief(session_id, role, rec.turns, language=language or rec.language)


def create_app(*, engine: RoleForgeEngine | None = None) -> FastAPI:
    eng = engine or RoleForgeEngine(seed_presets=True, allow_live_llm=False)
    app = FastAPI(
        title="RoleForge Negotiation Studio API",
        version="1.0.0",
        description="Modular multi-tenant AI role configuration, pgvector-compatible isolated RAG, and quantitative negotiation rubric engine.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.state.engine = eng

    @app.get("/health")
    def health() -> dict[str, object]:
        return {
            "status": "ok",
            "service": "roleforge-negotiation-studio",
            "roles_loaded": len(eng.roles),
            "mode": "offline_deterministic",
        }

    @app.get("/api/v1/pgvector-schema", response_class=PlainTextResponse)
    def pgvector_schema() -> str:
        return PGVECTOR_DDL

    @app.get("/api/v1/roles", response_model=list[RoleConfig])
    def list_roles(tenant_id: str | None = Query(default=None)) -> list[RoleConfig]:
        return eng.list_roles(tenant_id=tenant_id)

    @app.post("/api/v1/roles", response_model=RoleConfig, status_code=201)
    def create_role(role: RoleConfig) -> RoleConfig:
        return eng.register_role(role)

    @app.get("/api/v1/roles/{role_id}/docs", response_model=list[KnowledgeDocument])
    def list_role_docs(role_id: str, tenant_id: str = Query(...)) -> list[KnowledgeDocument]:
        try:
            eng.get_role(tenant_id, role_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return eng.store.list_docs(tenant_id, role_id)

    @app.post("/api/v1/roles/{role_id}/docs", response_model=KnowledgeDocument, status_code=201)
    def ingest_role_doc(role_id: str, doc: KnowledgeDocument) -> KnowledgeDocument:
        if doc.role_id != role_id:
            raise HTTPException(status_code=400, detail="Path role_id does not match document role_id")
        try:
            return eng.ingest_document(doc)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.delete("/api/v1/roles/{role_id}/docs", response_model=ErasureReceipt)
    def delete_role_docs(role_id: str, tenant_id: str = Query(...)) -> ErasureReceipt:
        try:
            eng.get_role(tenant_id, role_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return eng.store.delete_role_docs(tenant_id, role_id)

    @app.post("/api/v1/sessions", response_model=SessionSnapshot, status_code=201)
    def create_session(req: CreateSessionRequest) -> SessionSnapshot:
        try:
            return eng.create_session(req)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/v1/sessions/{session_id}/turns", response_model=ChatTurnResponse)
    def post_turn(session_id: str, req: ChatTurnRequest) -> ChatTurnResponse:
        try:
            return eng.send_turn(session_id, req)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc

    @app.get("/api/v1/sessions/{session_id}/debrief", response_model=DebriefReport)
    def get_debrief(
        session_id: str,
        tenant_id: str = Query(...),
        language: Literal["en", "zh"] | None = Query(default=None),
    ) -> DebriefReport:
        try:
            return eng.get_debrief(session_id, tenant_id, language=language)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc

    web_dir = Path(__file__).resolve().parent.parent / "web"
    if web_dir.is_dir():
        app.mount("/", StaticFiles(directory=str(web_dir), html=True), name="web")

    return app


app = create_app()
