from __future__ import annotations

from dataclasses import dataclass

import yaml


@dataclass
class Settings:
    vip_senders: list[str]
    urgent_keywords: list[str]
    newsletter_patterns: list[str]



def load_settings(path: str = "config/settings.yaml") -> Settings:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    priority = data.get("priority", {})
    return Settings(
        vip_senders=priority.get("vip_senders", []),
        urgent_keywords=priority.get("urgent_keywords", []),
        newsletter_patterns=priority.get("newsletter_patterns", []),
    )
