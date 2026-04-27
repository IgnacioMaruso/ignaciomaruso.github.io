from __future__ import annotations

import os
from typing import Iterable


def _fallback_summary(subject: str, body: str, category: str) -> str:
    body_cut = (body[:220] + "...") if len(body) > 220 else body
    return f"[{category.upper()}] {subject}: {body_cut}"


def summarize_message(message: dict) -> str:
    # Hook para integrar un LLM real (OpenAI/Azure OpenAI/etc.).
    # Si no hay API key, usa resumen extractivo simple.
    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        return _fallback_summary(message.get("subject", ""), message.get("body", ""), message.get("category", "normal"))

    # Implementación mínima segura para starter kit:
    # dejamos fallback hasta que el usuario defina proveedor/endpoint corporativo.
    return _fallback_summary(message.get("subject", ""), message.get("body", ""), message.get("category", "normal"))


def daily_digest(records: Iterable[dict]) -> str:
    records = list(records)
    urgent = [r for r in records if r.get("category") == "urgent"]
    normal = [r for r in records if r.get("category") == "normal"]
    fyi = [r for r in records if r.get("category") == "fyi"]

    lines = [
        "# Digest Diario de Correos",
        f"Total procesados: {len(records)}",
        f"Urgentes: {len(urgent)} | Normales: {len(normal)} | FYI: {len(fyi)}",
        "",
        "## Top urgentes",
    ]

    for item in urgent[:10]:
        lines.append(f"- ({item.get('priority_score', 0)}) {item.get('summary', '')}")

    lines.extend(["", "## Pendientes recomendados"])
    actionables = [r for r in records if r.get("needs_reply")]
    for item in actionables[:15]:
        lines.append(f"- Responder: {item.get('subject')} ({item.get('sender')})")

    return "\n".join(lines)
