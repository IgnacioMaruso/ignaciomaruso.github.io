from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RuleConfig:
    vip_senders: list[str]
    urgent_keywords: list[str]
    newsletter_patterns: list[str]


def classify_and_score(message: dict, cfg: RuleConfig) -> dict:
    subject = message.get("subject", "").lower()
    body = message.get("body", "").lower()
    sender = message.get("sender", "").lower()

    text = f"{subject} {body}"
    score = 0

    if sender in {s.lower() for s in cfg.vip_senders}:
        score += 30
    if any(k.lower() in text for k in cfg.urgent_keywords):
        score += 25
    if message.get("importance") == "high":
        score += 20
    if any(p.lower() in sender for p in cfg.newsletter_patterns):
        score -= 20

    if score >= 45:
        category = "urgent"
    elif score <= 0:
        category = "fyi"
    else:
        category = "normal"

    needs_reply = category == "urgent" or "?" in message.get("body", "")

    return {
        "priority_score": score,
        "category": category,
        "needs_reply": needs_reply,
    }
