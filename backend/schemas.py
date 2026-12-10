"""Pydantic v2 schemas for RoleForge Negotiation Studio."""
from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, field_validator


class LLMProviderConfig(BaseModel):
    provider: Literal["offline_deterministic", "openai_compatible"] = "offline_deterministic"
    model: str = "roleforge-offline-v1"
    temperature: float = Field(default=0.2, ge=0.0, le=1.0)
    base_url_env: str = "ROLEFORGE_LLM_BASE_URL"
    api_key_env: str = "ROLEFORGE_LLM_API_KEY"


class RoleConfig(BaseModel):
    role_id: str = Field(..., min_length=2, max_length=64, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    tenant_id: str = Field(..., min_length=2, max_length=64, pattern=r"^[a-z0-9][a-z0-9_-]*$")
    app_id: str = Field(default="negotiation-sim", min_length=2, max_length=64)
    name_en: str = Field(..., min_length=2, max_length=120)
    name_zh: str = Field(..., min_length=2, max_length=120)
    counterpart_en: str = Field(..., min_length=2, max_length=120)
    counterpart_zh: str = Field(..., min_length=2, max_length=120)
    persona_en: str = Field(..., min_length=10, max_length=1200)
    persona_zh: str = Field(..., min_length=10, max_length=1200)
    objective_en: str = Field(..., min_length=5, max_length=400)
    objective_zh: str = Field(..., min_length=5, max_length=400)
    currency: Literal["USD", "RMB", "EUR"] = "USD"
    opening_anchor: float = Field(..., gt=0)
    concession_floor: float = Field(..., gt=0)
    unit_label_en: str = "contract"
    unit_label_zh: str = "合同总价"
    batna_en: str = Field(..., min_length=5, max_length=400)
    batna_zh: str = Field(..., min_length=5, max_length=400)
    allowed_doc_ids: list[str] = Field(default_factory=list)
    custom_attributes: dict[str, str | int | float | bool] = Field(default_factory=dict)
    llm_config: LLMProviderConfig = Field(default_factory=LLMProviderConfig)

    @field_validator("concession_floor")
    @classmethod
    def validate_floor(cls, value: float, info) -> float:
        anchor = info.data.get("opening_anchor")
        if anchor is not None and value > anchor:
            raise ValueError("concession_floor must be less than or equal to opening_anchor")
        return value


class KnowledgeDocument(BaseModel):
    doc_id: str = Field(..., min_length=2, max_length=64, pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
    tenant_id: str = Field(..., min_length=2, max_length=64)
    role_id: str = Field(..., min_length=2, max_length=64)
    title_en: str = Field(..., min_length=2, max_length=160)
    title_zh: str = Field(..., min_length=2, max_length=160)
    section: str = Field(..., min_length=1, max_length=80)
    page: int = Field(default=1, ge=1, le=9999)
    content_en: str = Field(..., min_length=10, max_length=4000)
    content_zh: str = Field(..., min_length=10, max_length=4000)


class CitationRef(BaseModel):
    chunk_id: str
    doc_id: str
    section: str
    page: int
    score: float = Field(..., ge=0.0, le=1.0)
    snippet: str


class CreateSessionRequest(BaseModel):
    tenant_id: str = Field(..., min_length=2, max_length=64)
    role_id: str = Field(..., min_length=2, max_length=64)
    language: Literal["en", "zh"] = "en"


class ChatTurnRequest(BaseModel):
    tenant_id: str = Field(..., min_length=2, max_length=64)
    message: str = Field(..., min_length=1, max_length=2000)
    language: Literal["en", "zh"] | None = None


class DialogueTurn(BaseModel):
    turn_index: int
    speaker: Literal["user", "counterpart"]
    message: str
    detected_offer: float | None = None
    citations: list[CitationRef] = Field(default_factory=list)
    provider_used: str = "offline_deterministic"


class RubricBreakdown(BaseModel):
    price_concession_discipline: int = Field(..., ge=0, le=25)
    batna_preservation: int = Field(..., ge=0, le=25)
    objection_handling: int = Field(..., ge=0, le=25)
    citation_grounding: int = Field(..., ge=0, le=25)
    total_score: int = Field(..., ge=0, le=100)
    grade: Literal["A", "B", "C", "D"]
    latest_user_offer: float | None = None
    floor_breached: bool = False
    strengths: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    evidence_citations: list[str] = Field(default_factory=list)


class ChatTurnResponse(BaseModel):
    session_id: str
    role_id: str
    tenant_id: str
    user_turn: DialogueTurn
    counterpart_turn: DialogueTurn
    rubric: RubricBreakdown


class SessionSnapshot(BaseModel):
    session_id: str
    tenant_id: str
    role_id: str
    language: Literal["en", "zh"]
    turns: list[DialogueTurn]
    rubric: RubricBreakdown


class DebriefReport(BaseModel):
    session_id: str
    tenant_id: str
    role_id: str
    language: Literal["en", "zh"]
    rubric: RubricBreakdown
    transcript_sha256: str
    markdown: str


class ErasureReceipt(BaseModel):
    tenant_id: str
    role_id: str
    deleted_chunks: int
    receipt_sha256: str
