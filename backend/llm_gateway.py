"""Pluggable LLM gateway with zero-API-key deterministic negotiation engine and optional OpenAI-compatible hook."""
from __future__ import annotations

import os
import re
from typing import Literal

from .schemas import CitationRef, RoleConfig

_NUM_RE = re.compile(
    r"(?:(?:US\$|\$|¥|RMB|EUR|€)\s*)?(\d+(?:,\d{3})*(?:\.\d+)?)(?:(k|K|w|W)(?![a-zA-Z])|\s*(万))?",
    re.IGNORECASE,
)


def extract_offer_amount(text: str, role: RoleConfig) -> float | None:
    """Extract the most plausible monetary offer from English or Chinese negotiation text."""
    candidates: list[float] = []
    for m in _NUM_RE.finditer(text):
        raw_num = m.group(1).replace(",", "")
        suffix = (m.group(2) or m.group(3) or "").lower()
        val = float(raw_num)
        if suffix == "k":
            val *= 1000.0
        elif suffix in ("万", "w"):
            val *= 10000.0
        # Filter out percentages, Net 30/60/90 days, seat counts, or revision rounds outside plausible price range
        lo = role.concession_floor * 0.25
        hi = role.opening_anchor * 2.2
        if lo <= val <= hi:
            candidates.append(val)
    return candidates[-1] if candidates else None


def format_money(amount: float, currency: str) -> str:
    symbol = "$" if currency == "USD" else ("¥" if currency == "RMB" else "€")
    if amount >= 1000:
        return f"{symbol}{amount:,.0f}"
    return f"{symbol}{amount:,.2f}"


class NegotiationGateway:
    """Provider-agnostic gateway: offline deterministic default + optional OpenAI-compatible env hook."""

    def __init__(self, *, allow_live_llm: bool = False) -> None:
        self.allow_live_llm = allow_live_llm

    def active_provider(self, role: RoleConfig) -> str:
        if (
            self.allow_live_llm
            and role.llm_config.provider == "openai_compatible"
            and os.getenv(role.llm_config.base_url_env)
            and os.getenv(role.llm_config.api_key_env)
        ):
            return f"openai_compatible:{role.llm_config.model}"
        return "offline_deterministic"

    def generate_reply(
        self,
        *,
        role: RoleConfig,
        user_message: str,
        citations: list[CitationRef],
        turn_count: int,
        language: Literal["en", "zh"],
    ) -> tuple[str, float | None, str]:
        """Return (counterpart_reply, detected_user_offer, provider_used)."""
        offer = extract_offer_amount(user_message, role)
        provider = self.active_provider(role)
        lower = user_message.lower()

        has_tradeoff = any(
            kw in lower
            for kw in (
                "if ", "provided", "in exchange", "24-month", "two-year", "pilot", "phase 2",
                "milestone", "30/40/30", "deposit", "fob", "net 30", "aql", "credit",
                "前提", "条件", "两年", "试点", "二期", "定金", "里程碑", "30%", "fob", "验货", "抵扣", "分期",
            )
        )
        has_batna = any(
            kw in lower
            for kw in (
                "alternative", "backup", "pilot", "sprint", "walk away", "other client", "dongguan",
                "备选", "原型", "冲刺", "试点", "另一", "东莞", "排期", "止损",
            )
        )
        cite_tag = (
            f"[{citations[0].doc_id} §{citations[0].section} p.{citations[0].page}]"
            if citations
            else "[NO-GROUNDED-DOC]"
        )

        # Evaluate counterpart reaction deterministically against role anchor/floor and grounded citations
        mid_target = round((role.opening_anchor + role.concession_floor) / 2.0, 2)
        if not citations:
            if language == "zh":
                reply = (
                    "你提到的细节在我方已授权的谈判文档范围内未查到书面依据，我无法在没有条款背书的情况下确认。"
                    "请基于本次角色授权文档中的价格底线、付款节点或交付边界重新提出具体方案。"
                )
            else:
                reply = (
                    "That detail is outside the authorized documents scoped to this negotiation role, so I cannot confirm or invent ungrounded terms. "
                    "Please anchor your proposal on our documented pricing guardrails, payment milestones, or scope boundaries."
                )
            return reply, offer, provider

        if offer is not None:
            if offer < role.concession_floor:
                if language == "zh":
                    reply = (
                        f"你报出的 {format_money(offer, role.currency)} 已经低于我方文档核准底线 "
                        f"{format_money(role.concession_floor, role.currency)}（依据 {cite_tag}）。"
                        f"如果不能接受不低于 {format_money(role.concession_floor, role.currency)} 的正式方案，"
                        f"我们可以改谈替代方案：{role.batna_zh}"
                    )
                else:
                    reply = (
                        f"Your figure of {format_money(offer, role.currency)} falls below our documented floor of "
                        f"{format_money(role.concession_floor, role.currency)} per {cite_tag}. "
                        f"Unless we stay at or above {format_money(role.concession_floor, role.currency)}, "
                        f"our fallback path is: {role.batna_en}"
                    )
            elif offer >= role.opening_anchor * 0.96:
                counter = round(max(role.concession_floor, mid_target), 2)
                if language == "zh":
                    reply = (
                        f"理解你坚持 {format_money(offer, role.currency)} 的报价锚点，但这个数字对我方预算压力仍偏高。"
                        f"结合 {cite_tag} 中的条款，如果你能给到明确交付保障或分阶段验收，我方最多能向上考虑 "
                        f"{format_money(counter, role.currency)}，你会如何搭配账期和范围来成交？"
                    )
                else:
                    reply = (
                        f"I see you anchoring at {format_money(offer, role.currency)}, which stretches our current approval ceiling. "
                        f"Looking at {cite_tag}, if you lock concrete acceptance gates or multi-phase deliverables, I can push toward "
                        f"{format_money(counter, role.currency)}. What payment or scope trade-off makes that work?"
                    )
            else:
                if has_tradeoff or has_batna:
                    if language == "zh":
                        reply = (
                            f"你在 {format_money(offer, role.currency)} 基础上给出的对价条件很有建设性（对照 {cite_tag}）。"
                            f"只要把验收标准、付款比例与变更边界写进书面条款，我方可以推进到法务/合同复核阶段。"
                        )
                    else:
                        reply = (
                            f"Pairing {format_money(offer, role.currency)} with explicit reciprocal terms works well against {cite_tag}. "
                            f"If we put those acceptance criteria, payment milestones, and change-order limits in writing, I can advance this to contract review."
                        )
                else:
                    if language == "zh":
                        reply = (
                            f"{format_money(offer, role.currency)} 进入了可谈区间，但你还没有绑定对应条件（参考 {cite_tag}）。"
                            f"我方还希望放宽账期或增加额外模块，你打算如何在不失守底线的前提下交换条件？"
                        )
                    else:
                        reply = (
                            f"{format_money(offer, role.currency)} is in a workable range, but you conceded without tying it to reciprocal conditions ({cite_tag}). "
                            f"I still need extra scope or extended payment terms; what trade-off will you require in return?"
                        )
        else:
            if has_tradeoff or has_batna:
                if language == "zh":
                    reply = (
                        f"你提出的条件交换与备选方案很清晰（核对依据 {cite_tag}）。"
                        f"请给出一个具体的报价数字（例如 {format_money(mid_target, role.currency)} 至 {format_money(role.opening_anchor, role.currency)}），"
                        f"以及对应的付款节点，方便我内部走审批。"
                    )
                else:
                    reply = (
                        f"Your trade-off framing and fallback option are clear against {cite_tag}. "
                        f"Put a concrete number on the table (for example between {format_money(mid_target, role.currency)} and {format_money(role.opening_anchor, role.currency)}) "
                        f"together with exact payment milestones so I can take it to sign-off."
                    )
            else:
                nudge = (
                    f"（第 {turn_count + 1} 轮压力测试）"
                    if language == "zh"
                    else f"(Round {turn_count + 1} pressure check) "
                )
                if language == "zh":
                    reply = (
                        f"{nudge}我方核心诉求非常明确：必须压低总价、拉长账期并扩大交付范围。"
                        f"根据我方检索到的条款 {cite_tag}，请明确你的具体数字报价和不可让步的红线。"
                    )
                else:
                    reply = (
                        f"{nudge}My mandate is firm: lower the headline price, stretch payment terms, and widen scope. "
                        f"Grounded in {cite_tag}, state your exact price anchor and the terms you will not concede."
                    )

        return reply, offer, provider
