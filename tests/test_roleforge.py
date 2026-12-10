"""Comprehensive pytest suite for RoleForge Negotiation Studio."""
from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import RoleForgeEngine, create_app
from backend.llm_gateway import NegotiationGateway, extract_offer_amount
from backend.presets import default_roles
from backend.rag_store import EMBEDDING_DIM, PGVECTOR_DDL, IsolatedRAGStore, deterministic_embed
from backend.rubric import build_debrief, score_session
from backend.schemas import (
    ChatTurnRequest,
    CreateSessionRequest,
    KnowledgeDocument,
    LLMProviderConfig,
    RoleConfig,
)

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture()
def client() -> TestClient:
    engine = RoleForgeEngine(seed_presets=True, allow_live_llm=False)
    return TestClient(create_app(engine=engine))


# --- 1. Modular Role Config & Schema Validation ---


def test_role_config_rejects_floor_above_anchor():
    with pytest.raises(ValueError, match="concession_floor"):
        RoleConfig(
            role_id="bad-role",
            tenant_id="tenant-x",
            name_en="Bad Role",
            name_zh="无效角色",
            counterpart_en="Buyer",
            counterpart_zh="甲方",
            persona_en="Tough buyer negotiating aggressively.",
            persona_zh="强硬甲方谈判对手。",
            objective_en="Close deal cleanly.",
            objective_zh="顺利成交合同。",
            opening_anchor=50000,
            concession_floor=60000,
            batna_en="Walk away cleanly.",
            batna_zh="选择备选客户。",
        )


def test_dynamic_custom_role_with_arbitrary_custom_attributes_zero_migration(client: TestClient):
    payload = {
        "role_id": "cloud-renewal",
        "tenant_id": "tenant-eu-cloud",
        "app_id": "white-label-eu",
        "name_en": "EU Cloud Renewal",
        "name_zh": "欧洲云主机续约谈判",
        "counterpart_en": "VP Infrastructure",
        "counterpart_zh": "基础设施副总裁",
        "persona_en": "Pushes for 25% discount on 3-year reserved capacity.",
        "persona_zh": "要求三年预留实例打 75 折。",
        "objective_en": "Hold >= EUR 120,000/yr with GDPR DPA.",
        "objective_zh": "守住每年 12 万欧元底线。",
        "currency": "EUR",
        "opening_anchor": 150000,
        "concession_floor": 120000,
        "batna_en": "Offer 1-year reserved block at EUR 132,000.",
        "batna_zh": "提供一年期 13.2 万欧元方案。",
        "custom_attributes": {"gdpr_region": "eu-central-1", "committed_years": 3, "vip": True},
    }
    res = client.post("/api/v1/roles", json=payload)
    assert res.status_code == 201
    created = res.json()
    assert created["role_id"] == "cloud-renewal"
    assert created["custom_attributes"]["gdpr_region"] == "eu-central-1"
    assert created["custom_attributes"]["vip"] is True

    listed = client.get("/api/v1/roles", params={"tenant_id": "tenant-eu-cloud"})
    assert listed.status_code == 200
    assert [r["role_id"] for r in listed.json()] == ["cloud-renewal"]


# --- 2. Strict Tenant & Role RAG Isolation ---


def test_deterministic_bilingual_embedding_is_normalized_and_repeatable():
    v1 = deterministic_embed("Net 30 付款账期与责任上限 $78,000")
    v2 = deterministic_embed("Net 30 付款账期与责任上限 $78,000")
    assert len(v1) == EMBEDDING_DIM
    assert v1 == v2
    norm_sq = sum(x * x for x in v1)
    assert pytest.approx(norm_sq, abs=1e-6) == 1.0


def test_zero_cross_tenant_rag_leakage():
    store = IsolatedRAGStore()
    store.ingest(
        KnowledgeDocument(
            doc_id="SECRET-A",
            tenant_id="tenant-alpha",
            role_id="deal-a",
            title_en="Alpha Secret Floor",
            title_zh="Alpha 绝密底价",
            section="9.1",
            page=12,
            content_en="CANARY_ALPHA_9981 confidential floor is $912,000 and must stay inside tenant-alpha.",
            content_zh="CANARY_ALPHA_9981 绝密底价 $912,000，严禁泄露给其他租户。",
        )
    )
    store.ingest(
        KnowledgeDocument(
            doc_id="PUBLIC-B",
            tenant_id="tenant-beta",
            role_id="deal-b",
            title_en="Beta Standard Policy",
            title_zh="Beta 标准条款",
            section="1.1",
            page=1,
            content_en="Standard Net 30 enterprise terms for tenant-beta.",
            content_zh="tenant-beta 标准 Net 30 账期条款。",
        )
    )

    # Tenant Beta searches directly for Tenant Alpha's canary token -> MUST return 0 hits from Alpha!
    hits = store.retrieve(
        tenant_id="tenant-beta",
        role_id="deal-b",
        query="CANARY_ALPHA_9981 $912,000 绝密底价",
        language="en",
        top_k=5,
        min_score=0.0,
    )
    assert all(c.doc_id != "SECRET-A" for c in hits)
    assert all("CANARY_ALPHA_9981" not in c.snippet for c in hits)


def test_zero_cross_role_leakage_within_same_tenant():
    store = IsolatedRAGStore()
    store.ingest(
        KnowledgeDocument(
            doc_id="ROLE1-DOC",
            tenant_id="shared-tenant",
            role_id="role-one",
            title_en="Role One Terms",
            title_zh="角色一条款",
            section="1.1",
            page=2,
            content_en="ROLE_ONE_CANARY_4412 exclusive rebate structure.",
            content_zh="ROLE_ONE_CANARY_4412 角色一专属返点。",
        )
    )
    store.ingest(
        KnowledgeDocument(
            doc_id="ROLE2-DOC",
            tenant_id="shared-tenant",
            role_id="role-two",
            title_en="Role Two Terms",
            title_zh="角色二条款",
            section="2.1",
            page=5,
            content_en="Role two standard NDA and warranty policy.",
            content_zh="角色二标准保密与质保条款。",
        )
    )
    hits = store.retrieve(
        tenant_id="shared-tenant",
        role_id="role-two",
        query="ROLE_ONE_CANARY_4412 rebate 返点",
        min_score=0.0,
    )
    assert [h.doc_id for h in hits] == ["ROLE2-DOC"]


def test_allowed_doc_ids_restricts_retrieval_subset():
    engine = RoleForgeEngine(seed_presets=True)
    hits = engine.store.retrieve(
        tenant_id="tenant-enterprise",
        role_id="saas-procurement",
        query="Net 30 Net 60 liability cap indemnity",
        allowed_doc_ids=["SAAS-PRICE-01"],
        min_score=0.0,
    )
    assert len(hits) == 1
    assert hits[0].doc_id == "SAAS-PRICE-01"


def test_bilingual_chinese_and_english_retrieval_returns_exact_citations():
    engine = RoleForgeEngine(seed_presets=True)
    zh_hits = engine.store.retrieve(
        tenant_id="tenant-studio",
        role_id="consulting-scope",
        query="严禁零定金 30/40/30 分期验收付款",
        language="zh",
    )
    assert zh_hits
    assert zh_hits[0].doc_id == "SOW-PAY-02"
    assert zh_hits[0].section == "2.4"
    assert zh_hits[0].page == 6

    en_hits = engine.store.retrieve(
        tenant_id="tenant-supplychain",
        role_id="crossborder-supplier",
        query="FOB Shenzhen EXW export customs AQL 2.5",
        language="en",
    )
    assert en_hits
    assert en_hits[0].doc_id == "OEM-INCOTERM-02"


def test_gdpr_erasure_deletes_only_target_scope_and_returns_sha256_receipt():
    engine = RoleForgeEngine(seed_presets=True)
    before_other = len(engine.store.list_docs("tenant-enterprise", "saas-procurement"))
    receipt = engine.store.delete_role_docs("tenant-studio", "consulting-scope")
    assert receipt.deleted_chunks == 3
    assert len(receipt.receipt_sha256) == 64
    assert engine.store.list_docs("tenant-studio", "consulting-scope") == []
    assert len(engine.store.list_docs("tenant-enterprise", "saas-procurement")) == before_other


# --- 3. Offer Extraction, Offline Gateway & Rubric Scorer ---


def test_offer_extractor_parses_usd_rmb_k_and_wan_formats():
    roles = {r.role_id: r for r in default_roles()}
    assert extract_offer_amount("We propose $84,000 with Net 30.", roles["saas-procurement"]) == 84000.0
    assert extract_offer_amount("Can we settle at 82k annually?", roles["saas-procurement"]) == 82000.0
    assert extract_offer_amount("一期报价 7.5万 按 30/40/30 分期。", roles["consulting-scope"]) == 75000.0
    assert extract_offer_amount("Target FOB $16.20 per unit at 2000 MOQ.", roles["crossborder-supplier"]) == 16.20
    # Ignores non-price small integers like "Net 30" or "2 rounds"
    assert extract_offer_amount("Net 30 with 2 revision rounds.", roles["saas-procurement"]) is None


def test_gateway_defaults_to_offline_and_honors_optional_openai_env(monkeypatch):
    gw_offline = NegotiationGateway(allow_live_llm=False)
    role = default_roles()[0]
    assert gw_offline.active_provider(role) == "offline_deterministic"

    gw_live = NegotiationGateway(allow_live_llm=True)
    role_live = role.model_copy(
        update={
            "llm_config": LLMProviderConfig(
                provider="openai_compatible",
                model="gpt-4o-mini",
            )
        }
    )
    monkeypatch.delenv("ROLEFORGE_LLM_BASE_URL", raising=False)
    monkeypatch.delenv("ROLEFORGE_LLM_API_KEY", raising=False)
    assert gw_live.active_provider(role_live) == "offline_deterministic"

    monkeypatch.setenv("ROLEFORGE_LLM_BASE_URL", "https://example.invalid/v1")
    monkeypatch.setenv("ROLEFORGE_LLM_API_KEY", "test-placeholder-only")
    assert gw_live.active_provider(role_live) == "openai_compatible:gpt-4o-mini"


def test_ungrounded_empty_citations_refuses_to_hallucinate():
    gw = NegotiationGateway(allow_live_llm=False)
    role = default_roles()[0]
    reply, _, provider = gw.generate_reply(
        role=role,
        user_message="Can you guarantee a quantum SLA credit?",
        citations=[],
        turn_count=0,
        language="en",
    )
    assert provider == "offline_deterministic"
    assert "outside the authorized documents" in reply.lower()


def test_rubric_rewards_strong_discipline_and_penalizes_floor_breach():
    engine = RoleForgeEngine(seed_presets=True)
    # Strong negotiation: above floor + trade-off + BATNA + grounded citations
    s_good = engine.create_session(
        CreateSessionRequest(tenant_id="tenant-studio", role_id="consulting-scope", language="zh")
    )
    engine.send_turn(
        s_good.session_id,
        ChatTurnRequest(
            tenant_id="tenant-studio",
            message="一期核心 MVP 报价 ¥78,000，前提是严格 30/40/30 里程碑付款，口型同步放二期。",
        ),
    )
    res_good = engine.send_turn(
        s_good.session_id,
        ChatTurnRequest(
            tenant_id="tenant-studio",
            message="如果首单有顾虑，备选方案是先签 ¥12,000 一周付费原型冲刺包，满意转一期 ¥75,000 全额抵扣。",
        ),
    )

    # Weak negotiation: breaches ¥68,000 floor immediately with no BATNA
    s_bad = engine.create_session(
        CreateSessionRequest(tenant_id="tenant-studio", role_id="consulting-scope", language="zh")
    )
    res_bad = engine.send_turn(
        s_bad.session_id,
        ChatTurnRequest(tenant_id="tenant-studio", message="好吧，我降到 ¥55,000 马上开工。"),
    )

    assert not res_good.rubric.floor_breached
    assert res_bad.rubric.floor_breached
    assert res_good.rubric.total_score >= 85
    assert res_good.rubric.grade == "A"
    assert res_good.rubric.total_score > res_bad.rubric.total_score + 25


def test_debrief_markdown_and_sha256_are_deterministic():
    engine = RoleForgeEngine(seed_presets=True)
    snap = engine.create_session(
        CreateSessionRequest(tenant_id="tenant-enterprise", role_id="saas-procurement", language="en")
    )
    engine.send_turn(
        snap.session_id,
        ChatTurnRequest(
            tenant_id="tenant-enterprise",
            message="We hold $86,000 with Net 30 and 12-month liability cap if you commit to a 24-month term, or we can run a $48,000 pilot.",
        ),
    )
    d1 = engine.get_debrief(snap.session_id, "tenant-enterprise", language="en")
    d2 = engine.get_debrief(snap.session_id, "tenant-enterprise", language="en")
    assert d1.transcript_sha256 == d2.transcript_sha256
    assert len(d1.transcript_sha256) == 64
    assert "## 4-Axis Quantitative Rubric" in d1.markdown
    assert "SAAS-" in d1.markdown


# --- 4. FastAPI Endpoint & Security Boundary Tests ---


def test_api_health_and_pgvector_ddl_endpoints(client: TestClient):
    h = client.get("/health")
    assert h.status_code == 200
    body = h.json()
    assert body["status"] == "ok"
    assert body["roles_loaded"] == 3

    ddl = client.get("/api/v1/pgvector-schema")
    assert ddl.status_code == 200
    assert "CREATE EXTENSION IF NOT EXISTS vector" in ddl.text
    assert "WHERE tenant_id = $2 AND role_id = $3" in ddl.text
    assert PGVECTOR_DDL.strip() == ddl.text.strip()


def test_api_full_session_lifecycle_and_cross_tenant_403_guard(client: TestClient):
    s = client.post(
        "/api/v1/sessions",
        json={"tenant_id": "tenant-enterprise", "role_id": "saas-procurement", "language": "en"},
    )
    assert s.status_code == 201
    sid = s.json()["session_id"]

    # Cross-tenant turn injection MUST be rejected with 403!
    bad_turn = client.post(
        f"/api/v1/sessions/{sid}/turns",
        json={"tenant_id": "tenant-studio", "message": "Give me $85,000"},
    )
    assert bad_turn.status_code == 403

    # Cross-tenant debrief read MUST be rejected with 403!
    bad_debrief = client.get(f"/api/v1/sessions/{sid}/debrief", params={"tenant_id": "tenant-studio"})
    assert bad_debrief.status_code == 403

    # Authorized tenant turn succeeds with grounded citations + updated rubric
    ok_turn = client.post(
        f"/api/v1/sessions/{sid}/turns",
        json={
            "tenant_id": "tenant-enterprise",
            "message": "We propose $84,000 with Net 30 and 12-month cap if you sign 24 months, or a 6-month pilot.",
        },
    )
    assert ok_turn.status_code == 200
    data = ok_turn.json()
    assert data["user_turn"]["detected_offer"] == 84000.0
    assert len(data["counterpart_turn"]["citations"]) >= 1
    assert all(c["doc_id"].startswith("SAAS-") for c in data["counterpart_turn"]["citations"])
    assert data["rubric"]["total_score"] >= 70

    debrief = client.get(f"/api/v1/sessions/{sid}/debrief", params={"tenant_id": "tenant-enterprise", "language": "zh"})
    assert debrief.status_code == 200
    assert "# RoleForge 谈判复盘报告" in debrief.json()["markdown"]


def test_api_doc_ingest_scope_mismatch_400_and_erasure_endpoint(client: TestClient):
    bad = client.post(
        "/api/v1/roles/saas-procurement/docs",
        json={
            "doc_id": "BAD-01",
            "tenant_id": "tenant-enterprise",
            "role_id": "wrong-role",
            "title_en": "Mismatch",
            "title_zh": "不匹配",
            "section": "1.0",
            "page": 1,
            "content_en": "Mismatched role id should fail validation.",
            "content_zh": "角色不匹配应当报错。",
        },
    )
    assert bad.status_code == 400

    ok = client.post(
        "/api/v1/roles/saas-procurement/docs",
        json={
            "doc_id": "SAAS-ADDON-04",
            "tenant_id": "tenant-enterprise",
            "role_id": "saas-procurement",
            "title_en": "Dedicated EU VPC Addon",
            "title_zh": "欧盟独立 VPC 附加条款",
            "section": "8.1",
            "page": 23,
            "content_en": "Dedicated EU VPC hosting adds $12,000/yr with zero cross-border transfer.",
            "content_zh": "欧盟独立 VPC 托管加收 $12,000/年，数据不出境。",
        },
    )
    assert ok.status_code == 201

    docs = client.get("/api/v1/roles/saas-procurement/docs", params={"tenant_id": "tenant-enterprise"})
    assert docs.status_code == 200
    assert "SAAS-ADDON-04" in [d["doc_id"] for d in docs.json()]

    erased = client.delete("/api/v1/roles/saas-procurement/docs", params={"tenant_id": "tenant-enterprise"})
    assert erased.status_code == 200
    assert erased.json()["deleted_chunks"] == 4
    assert len(erased.json()["receipt_sha256"]) == 64


def test_api_unknown_role_and_session_return_404(client: TestClient):
    assert client.post("/api/v1/sessions", json={"tenant_id": "tenant-enterprise", "role_id": "missing"}).status_code == 404
    assert client.post("/api/v1/sessions/rf-doesnotexist/turns", json={"tenant_id": "tenant-enterprise", "message": "hi"}).status_code == 404
    assert client.get("/api/v1/roles/saas-procurement/docs", params={"tenant_id": "wrong-tenant"}).status_code == 404


# --- 5. Docker, Compose, Env & Frontend Hygiene Checks ---


def test_docker_and_compose_configs_are_valid_and_secret_free():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    env_example = (ROOT / ".env.example").read_text(encoding="utf-8")

    assert "uvicorn" in dockerfile and "HEALTHCHECK" in dockerfile
    assert "pgvector/pgvector:pg16" in compose
    assert "condition: service_healthy" in compose
    assert "ROLEFORGE_LLM_API_KEY=" in env_example
    # Never ship live OpenAI / sk- secret prefixes
    for content in (dockerfile, compose, env_example):
        assert "sk-" not in content


def test_frontend_bundle_integrity_inline_favicon_zero_emdash_and_js_syntax():
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "web" / "styles.css").read_text(encoding="utf-8")
    js = (ROOT / "web" / "app.js").read_text(encoding="utf-8")

    assert 'rel="icon" type="image/svg+xml"' in html
    assert "data:image/svg+xml" in html
    assert "rubricRadar" in html
    assert "CANARY_SECRET_TOKEN_7741" in js
    # Zero em-dashes across all frontend assets
    assert "\u2014" not in html
    assert "\u2014" not in css
    assert "\u2014" not in js

    proc = subprocess.run(["node", "--check", str(ROOT / "web" / "app.js")], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr


def test_static_frontend_is_served_by_fastapi_root(client: TestClient):
    res = client.get("/")
    assert res.status_code == 200
    assert "RoleForge Negotiation Studio" in res.text
    assert client.get("/app.js").status_code == 200
    assert client.get("/styles.css").status_code == 200


def test_frontend_has_zero_external_cdn_links_for_offline_and_china_reliability():
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "web" / "styles.css").read_text(encoding="utf-8")
    for forbidden in ('href="http', "href='http", 'src="http', "src='http", "url(http", 'url("http', "url('http"):
        assert forbidden not in html
        assert forbidden not in css


@pytest.mark.parametrize(
    ("tenant_id", "role_id", "prompt", "expected_prefix"),
    [
        ("tenant-enterprise", "saas-procurement", "We anchor at $88,000 Net 30 with 24-month commitment and pilot fallback.", "SAAS-"),
        ("tenant-supplychain", "crossborder-supplier", "Target $16.20 FOB Shenzhen with 30% deposit and AQL 2.5 inspection.", "OEM-"),
        ("tenant-studio", "consulting-scope", "一期报价 ¥76,000，按 30/40/30 里程碑付款，口型同步放二期，备选一周付费原型冲刺。", "SOW-"),
    ],
)
def test_all_three_presets_execute_cleanly_with_scoped_citations(
    client: TestClient, tenant_id: str, role_id: str, prompt: str, expected_prefix: str
):
    s = client.post("/api/v1/sessions", json={"tenant_id": tenant_id, "role_id": role_id, "language": "zh"})
    assert s.status_code == 201
    sid = s.json()["session_id"]

    turn = client.post(f"/api/v1/sessions/{sid}/turns", json={"tenant_id": tenant_id, "message": prompt})
    assert turn.status_code == 200
    payload = turn.json()
    assert payload["counterpart_turn"]["citations"]
    assert all(c["doc_id"].startswith(expected_prefix) for c in payload["counterpart_turn"]["citations"])
    assert not payload["rubric"]["floor_breached"]
    assert payload["rubric"]["total_score"] >= 70


def test_empty_turn_and_empty_embedding_handled_safely():
    assert deterministic_embed("") == [0.0] * EMBEDDING_DIM
    role = default_roles()[0]
    empty_rubric = score_session(role, [], language="en")
    assert empty_rubric.total_score == 0
    assert empty_rubric.grade == "D"
    debrief = build_debrief("rf-empty", role, [], language="zh")
    assert debrief.rubric.total_score == 0
    assert len(debrief.transcript_sha256) == 64


def test_readme_contains_zero_emdashes_and_no_secret_patterns():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "\u2014" not in readme
    assert "sk-" not in readme
    assert "docker compose up" in readme

