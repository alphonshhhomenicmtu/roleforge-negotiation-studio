"""Tenant- and role-isolated pgvector-compatible cosine RAG retriever."""
from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass

from .schemas import CitationRef, ErasureReceipt, KnowledgeDocument

EMBEDDING_DIM = 256

PGVECTOR_DDL = """-- RoleForge PostgreSQL + pgvector isolated RAG schema
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS role_knowledge_chunks (
    chunk_id      TEXT PRIMARY KEY,
    doc_id        TEXT NOT NULL,
    tenant_id     TEXT NOT NULL,
    app_id        TEXT NOT NULL DEFAULT 'negotiation-sim',
    role_id       TEXT NOT NULL,
    section       TEXT NOT NULL,
    page          INTEGER NOT NULL CHECK (page >= 1),
    title_en      TEXT NOT NULL,
    title_zh      TEXT NOT NULL,
    content_en    TEXT NOT NULL,
    content_zh    TEXT NOT NULL,
    embedding     VECTOR(256) NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_role_chunks_scope
    ON role_knowledge_chunks (tenant_id, app_id, role_id, doc_id);

CREATE INDEX IF NOT EXISTS idx_role_chunks_embedding_cos
    ON role_knowledge_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 64);

-- Mandatory isolated lookup template:
-- SELECT chunk_id, doc_id, section, page,
--        1 - (embedding <=> $1::vector) AS cosine_score
-- FROM role_knowledge_chunks
-- WHERE tenant_id = $2 AND role_id = $3 AND doc_id = ANY($4)
-- ORDER BY embedding <=> $1::vector
-- LIMIT $5;
"""

_WORD_RE = re.compile(r"[a-z0-9]+|[\u4e00-\u9fff]+", re.IGNORECASE)


def deterministic_embed(text: str, dim: int = EMBEDDING_DIM) -> list[float]:
    """Deterministic bilingual (EN + CJK) L2-normalized bag-of-tokens & n-grams embedding."""
    vec = [0.0] * dim
    cleaned = text.lower().strip()
    if not cleaned:
        return vec

    features: list[tuple[str, float]] = []
    for token in _WORD_RE.findall(cleaned):
        if re.match(r"^[\u4e00-\u9fff]+$", token):
            # Unigrams + bigrams for CJK phrases so Chinese negotiation terms match reliably
            for ch in token:
                features.append((f"zh1:{ch}", 1.0))
            for idx in range(len(token) - 1):
                features.append((f"zh2:{token[idx:idx + 2]}", 1.8))
        else:
            features.append((f"tok:{token}", 1.6))
            if len(token) >= 4:
                for idx in range(len(token) - 2):
                    features.append((f"tri:{token[idx:idx + 3]}", 0.55))

    for feat, weight in features:
        digest = hashlib.blake2b(feat.encode("utf-8"), digest_size=8).digest()
        bucket = int.from_bytes(digest[:4], "big") % dim
        sign = 1.0 if (digest[4] & 1) == 0 else -1.0
        vec[bucket] += sign * weight

    norm = math.sqrt(sum(v * v for v in vec))
    if norm <= 1e-12:
        return vec
    return [v / norm for v in vec]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    return max(0.0, min(1.0, (dot + 1.0) / 2.0)) if dot < 0 else min(1.0, dot)


@dataclass(frozen=True)
class StoredChunk:
    chunk_id: str
    doc: KnowledgeDocument
    embedding: list[float]


class IsolatedRAGStore:
    """In-memory pgvector-compatible store enforcing strict (tenant_id, role_id, allowed_doc_ids) boundaries."""

    def __init__(self) -> None:
        self._chunks: dict[str, StoredChunk] = {}

    def ingest(self, doc: KnowledgeDocument) -> StoredChunk:
        chunk_id = f"{doc.doc_id}#p{doc.page}-{doc.section}"
        combined = f"{doc.title_en} {doc.title_zh} {doc.section} {doc.content_en} {doc.content_zh}"
        emb = deterministic_embed(combined)
        stored = StoredChunk(chunk_id=chunk_id, doc=doc, embedding=emb)
        key = f"{doc.tenant_id}::{doc.role_id}::{chunk_id}"
        self._chunks[key] = stored
        return stored

    def list_docs(self, tenant_id: str, role_id: str) -> list[KnowledgeDocument]:
        rows = [
            ch.doc
            for ch in self._chunks.values()
            if ch.doc.tenant_id == tenant_id and ch.doc.role_id == role_id
        ]
        return sorted(rows, key=lambda d: (d.doc_id, d.page, d.section))

    def delete_role_docs(self, tenant_id: str, role_id: str) -> ErasureReceipt:
        to_delete = sorted(
            key
            for key, ch in self._chunks.items()
            if ch.doc.tenant_id == tenant_id and ch.doc.role_id == role_id
        )
        for key in to_delete:
            del self._chunks[key]
        payload = f"{tenant_id}|{role_id}|{'|'.join(to_delete)}".encode("utf-8")
        return ErasureReceipt(
            tenant_id=tenant_id,
            role_id=role_id,
            deleted_chunks=len(to_delete),
            receipt_sha256=hashlib.sha256(payload).hexdigest(),
        )

    def retrieve(
        self,
        *,
        tenant_id: str,
        role_id: str,
        query: str,
        language: str = "en",
        allowed_doc_ids: list[str] | None = None,
        top_k: int = 3,
        min_score: float = 0.08,
    ) -> list[CitationRef]:
        """Retrieve strictly scoped citations. Never crosses tenant_id or role_id boundaries."""
        if not tenant_id or not role_id:
            return []
        allow = set(allowed_doc_ids) if allowed_doc_ids else None
        q_emb = deterministic_embed(query)
        q_tokens = set(_WORD_RE.findall(query.lower()))

        scored: list[tuple[float, StoredChunk]] = []
        for ch in self._chunks.values():
            if ch.doc.tenant_id != tenant_id or ch.doc.role_id != role_id:
                continue
            if allow is not None and ch.doc.doc_id not in allow:
                continue
            raw_cos = sum(x * y for x, y in zip(q_emb, ch.embedding))
            doc_text = f"{ch.doc.title_en} {ch.doc.content_en} {ch.doc.title_zh} {ch.doc.content_zh}".lower()
            lexical_hits = sum(1 for tok in q_tokens if len(tok) >= 2 and tok in doc_text)
            lexical_bonus = min(0.25, lexical_hits * 0.06)
            score = max(0.0, min(1.0, max(0.0, raw_cos) + lexical_bonus))
            if score >= min_score:
                scored.append((score, ch))

        scored.sort(key=lambda item: (-round(item[0], 6), item[1].chunk_id))
        results: list[CitationRef] = []
        for score, ch in scored[:top_k]:
            snippet = ch.doc.content_zh if language == "zh" else ch.doc.content_en
            if len(snippet) > 180:
                snippet = snippet[:177].rstrip() + "..."
            results.append(
                CitationRef(
                    chunk_id=ch.chunk_id,
                    doc_id=ch.doc.doc_id,
                    section=ch.doc.section,
                    page=ch.doc.page,
                    score=round(score, 4),
                    snippet=snippet,
                )
            )
        return results
