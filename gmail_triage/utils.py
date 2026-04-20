"""Utility helpers shared across modules."""

from __future__ import annotations

import base64
import re
import unicodedata
from email.utils import parseaddr


def normalize_text(text: str) -> str:
    """Normalize to lowercase ASCII-like text preserving spaces."""
    text = text or ""
    text = text.strip().lower()
    normalized = unicodedata.normalize("NFKD", text)
    normalized = "".join(ch for ch in normalized if not unicodedata.combining(ch))
    normalized = re.sub(r"\s+", " ", normalized)
    return normalized


def decode_base64url(data: str) -> str:
    """Decode Gmail body content (base64url) to UTF-8 text."""
    if not data:
        return ""
    padding = "=" * (-len(data) % 4)
    decoded = base64.urlsafe_b64decode((data + padding).encode("utf-8"))
    return decoded.decode("utf-8", errors="ignore")


def extract_email_from_header(from_header: str) -> str:
    """Extract plain email address from the From header."""
    _, email_addr = parseaddr(from_header or "")
    return email_addr or from_header or ""
