from __future__ import annotations

import re
from typing import Any

SIGNATURE_PATTERNS = [
    r"(?i)sent from my (iphone|android)",
    r"(?i)^best regards[\s\S]*$",
    r"(?i)^kind regards[\s\S]*$",
]


def clean_text(text: str) -> str:
    compact = re.sub(r"\s+", " ", text or "").strip()
    for pattern in SIGNATURE_PATTERNS:
        compact = re.sub(pattern, "", compact).strip()
    return compact


def normalize_message(msg: dict[str, Any]) -> dict[str, Any]:
    sender = (((msg.get("from") or {}).get("emailAddress") or {}).get("address") or "").lower()
    return {
        "id": msg["id"],
        "conversation_id": msg.get("conversationId", ""),
        "subject": (msg.get("subject") or "(sin asunto)").strip(),
        "sender": sender,
        "received_at": msg.get("receivedDateTime", ""),
        "body": clean_text(msg.get("bodyPreview", "")),
        "importance": (msg.get("importance") or "normal").lower(),
    }
