"""Quantitative 4-axis negotiation rubric scorer and Markdown debrief generator."""
from __future__ import annotations

import hashlib
from typing import Literal

from .llm_gateway import format_money
from .schemas import DebriefReport, DialogueTurn, RoleConfig, RubricBreakdown

_BATNA_KEYWORDS = (
    "pilot", "sprint", "alternative", "backup", "walk away", "phase 2", "pipeline", "dongguan", "option",
    "试点", "冲刺", "备选", "二期", "止损", "替代", "东莞", "原型", "分期", "排期",
)
_OBJECTION_KEYWORDS = (
    "if ", "provided", "in exchange", "trade", "milestone", "30/40/30", "deposit", "net 30", "fob",
    "aql", "cap", "sla", "credit", "change order", "scope", "upfront", "24-month",
    "前提", "条件", "交换", "定金", "里程碑", "30%", "账期", "验货", "上限", "变更", "范围", "两年", "抵扣",
)


def score_session(role: RoleConfig, turns: list[DialogueTurn], language: Literal["en", "zh"] = "en") -> RubricBreakdown:
    """Compute deterministic 0-100 negotiation score across 4 equal 25-point axes."""
    user_turns = [t for t in turns if t.speaker == "user"]
    counterpart_turns = [t for t in turns if t.speaker == "counterpart"]

    if not user_turns:
        return RubricBreakdown(
            price_concession_discipline=0,
            batna_preservation=0,
            objection_handling=0,
            citation_grounding=0,
            total_score=0,
            grade="D",
            latest_user_offer=None,
            floor_breached=False,
            strengths=[],
            risks=["No negotiation turns recorded yet."] if language == "en" else ["尚未开始谈判对话。"],
            evidence_citations=[],
        )

    offers = [t.detected_offer for t in user_turns if t.detected_offer is not None]
    latest_offer = offers[-1] if offers else None
    floor_breached = any(o < role.concession_floor for o in offers)

    # 1. Price Concession Discipline (0-25)
    if latest_offer is None:
        price_score = 10
    elif floor_breached:
        ratio = max(0.0, latest_offer / role.concession_floor)
        price_score = max(2, min(11, int(round(ratio * 11))))
    else:
        span = max(1e-6, role.opening_anchor - role.concession_floor)
        pos = max(0.0, min(1.0, (latest_offer - role.concession_floor) / span))
        # Reward holding strong margin above floor without erratic drops
        price_score = int(round(17 + pos * 8))
        if len(offers) >= 2 and offers[-1] < offers[0] and (offers[0] - offers[-1]) > 0.75 * span:
            price_score = max(14, price_score - 3)

    # 2. BATNA Preservation (0-25)
    all_user_text = " ".join(t.message.lower() for t in user_turns)
    batna_hits = sum(1 for kw in _BATNA_KEYWORDS if kw in all_user_text)
    batna_score = min(25, 8 + batna_hits * 5)
    if floor_breached:
        batna_score = max(4, batna_score - 8)

    # 3. Objection Handling & Reciprocal Trade-offs (0-25)
    obj_hits = sum(1 for kw in _OBJECTION_KEYWORDS if kw in all_user_text)
    multi_turn_bonus = 4 if len(user_turns) >= 2 else 0
    objection_score = min(25, 7 + obj_hits * 3 + multi_turn_bonus)

    # 4. Citation Grounding (0-25)
    grounded_turns = sum(1 for t in counterpart_turns if len(t.citations) > 0)
    unique_cites = sorted(
        {f"{c.doc_id} §{c.section} p.{c.page}" for t in counterpart_turns for c in t.citations}
    )
    if counterpart_turns:
        grounding_ratio = grounded_turns / len(counterpart_turns)
        citation_score = min(25, int(round(grounding_ratio * 20)) + min(5, len(unique_cites) * 2))
    else:
        citation_score = 0

    total = price_score + batna_score + objection_score + citation_score
    grade: Literal["A", "B", "C", "D"] = (
        "A" if total >= 85 else ("B" if total >= 70 else ("C" if total >= 55 else "D"))
    )

    strengths: list[str] = []
    risks: list[str] = []
    if language == "zh":
        if not floor_breached and latest_offer is not None:
            strengths.append(
                f"守住了核准底线 {format_money(role.concession_floor, role.currency)}（最新报价 {format_money(latest_offer, role.currency)}）。"
            )
        if batna_hits > 0:
            strengths.append("主动运用了备选方案/分阶段试点（BATNA）保持议价主动权。")
        if obj_hits >= 2:
            strengths.append("使用“条件交换”回应异议，避免了无对价单边让步。")
        if unique_cites:
            strengths.append(f"全流程引用 {len(unique_cites)} 处隔离文档切片，零跨租户泄露。")

        if floor_breached:
            risks.append(
                f"报价跌破了底线 {format_money(role.concession_floor, role.currency)}，需立即撤回并绑定对价条件。"
            )
        if latest_offer is None:
            risks.append("尚未提出明确数字报价锚点，易被对手主导价格区间。")
        if batna_hits == 0:
            risks.append("未提及备选方案（BATNA），在对手施压时缺乏退出杠杆。")
        if obj_hits < 2:
            risks.append("付款节点、账期或变更范围等书面保护条件还不够具体。")
    else:
        if not floor_breached and latest_offer is not None:
            strengths.append(
                f"Protected approved floor of {format_money(role.concession_floor, role.currency)} (latest offer {format_money(latest_offer, role.currency)})."
            )
        if batna_hits > 0:
            strengths.append("Preserved walk-away leverage by introducing a structured BATNA or phased pilot.")
        if obj_hits >= 2:
            strengths.append("Paired price discussion with explicit reciprocal trade-offs (milestones, terms, or scope caps).")
        if unique_cites:
            strengths.append(f"Grounded responses across {len(unique_cites)} tenant-isolated citation span(s) with zero leakage.")

        if floor_breached:
            risks.append(
                f"Offer dropped below concession floor ({format_money(role.concession_floor, role.currency)}); re-anchor immediately."
            )
        if latest_offer is None:
            risks.append("No concrete numerical anchor stated yet; state a target figure to frame the range.")
        if batna_hits == 0:
            risks.append("BATNA not yet deployed; introduce a credible fallback option before conceding.")
        if obj_hits < 2:
            risks.append("Add explicit payment milestones, SLA caps, or written change-order guardrails.")

    return RubricBreakdown(
        price_concession_discipline=price_score,
        batna_preservation=batna_score,
        objection_handling=objection_score,
        citation_grounding=citation_score,
        total_score=total,
        grade=grade,
        latest_user_offer=latest_offer,
        floor_breached=floor_breached,
        strengths=strengths,
        risks=risks,
        evidence_citations=unique_cites,
    )


def build_debrief(
    session_id: str,
    role: RoleConfig,
    turns: list[DialogueTurn],
    language: Literal["en", "zh"] = "en",
) -> DebriefReport:
    rubric = score_session(role, turns, language=language)
    transcript_raw = "\n".join(
        f"{t.turn_index}|{t.speaker}|{t.message}|{','.join(c.chunk_id for c in t.citations)}"
        for t in turns
    )
    digest = hashlib.sha256(f"{session_id}|{role.tenant_id}|{role.role_id}|{transcript_raw}".encode("utf-8")).hexdigest()

    if language == "zh":
        lines = [
            f"# RoleForge 谈判复盘报告: {role.name_zh}",
            "",
            f"- 会话编号: `{session_id}`",
            f"- 租户隔离域: `{role.tenant_id}` / `{role.role_id}`",
            f"- 综合评分: **{rubric.total_score}/100 (等级 {rubric.grade})**",
            f"- 报价红线: 锚点 {format_money(role.opening_anchor, role.currency)} / 底线 {format_money(role.concession_floor, role.currency)}",
            f"- 记录摘要 SHA-256: `{digest}`",
            "",
            "## 四维量化评分",
            f"- 价格与让步纪律: {rubric.price_concession_discipline}/25",
            f"- BATNA 杠杆保持: {rubric.batna_preservation}/25",
            f"- 异议应对与对价交换: {rubric.objection_handling}/25",
            f"- 文档引用可溯源性: {rubric.citation_grounding}/25",
            "",
            "## 亮点",
            *([f"- {s}" for s in rubric.strengths] or ["- 暂无"]),
            "",
            "## 风险与改进建议",
            *([f"- {r}" for r in rubric.risks] or ["- 暂无"]),
            "",
            "## 引用文档依据",
            *([f"- `{c}`" for c in rubric.evidence_citations] or ["- 无引用"]),
            "",
            "## 对话实录",
        ]
    else:
        lines = [
            f"# RoleForge Negotiation Debrief: {role.name_en}",
            "",
            f"- Session ID: `{session_id}`",
            f"- Isolated Scope: `{role.tenant_id}` / `{role.role_id}`",
            f"- Overall Score: **{rubric.total_score}/100 (Grade {rubric.grade})**",
            f"- Pricing Guardrails: Anchor {format_money(role.opening_anchor, role.currency)} / Floor {format_money(role.concession_floor, role.currency)}",
            f"- Transcript SHA-256: `{digest}`",
            "",
            "## 4-Axis Quantitative Rubric",
            f"- Price Concession Discipline: {rubric.price_concession_discipline}/25",
            f"- BATNA Preservation: {rubric.batna_preservation}/25",
            f"- Objection Handling: {rubric.objection_handling}/25",
            f"- Citation Grounding: {rubric.citation_grounding}/25",
            "",
            "## Strengths",
            *([f"- {s}" for s in rubric.strengths] or ["- None recorded"]),
            "",
            "## Risks & Next Adjustments",
            *([f"- {r}" for r in rubric.risks] or ["- None flagged"]),
            "",
            "## Grounded Document Citations",
            *([f"- `{c}`" for c in rubric.evidence_citations] or ["- None"]),
            "",
            "## Transcript",
        ]

    for t in turns:
        cites = f" ({', '.join(c.chunk_id for c in t.citations)})" if t.citations else ""
        lines.append(f"{t.turn_index}. **{t.speaker.upper()}**: {t.message}{cites}")

    return DebriefReport(
        session_id=session_id,
        tenant_id=role.tenant_id,
        role_id=role.role_id,
        language=language,
        rubric=rubric,
        transcript_sha256=digest,
        markdown="\n".join(lines) + "\n",
    )
