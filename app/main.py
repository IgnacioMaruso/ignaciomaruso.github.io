from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

from app.actions import suggest_reply
from app.classify import RuleConfig, classify_and_score
from app.config import load_settings
from app.graph_client import build_client_from_env
from app.preprocess import normalize_message
from app.storage import has_message, init_db, log_event, save_message
from app.summarize import daily_digest, summarize_message


def run() -> None:
    load_dotenv()
    init_db()

    settings = load_settings()
    rules = RuleConfig(
        vip_senders=settings.vip_senders,
        urgent_keywords=settings.urgent_keywords,
        newsletter_patterns=settings.newsletter_patterns,
    )

    client = build_client_from_env()
    mailbox_user = os.environ["MAILBOX_USER"]
    hours_back = int(os.environ.get("HOURS_BACK", "24"))
    out_dir = Path(os.environ.get("OUT_DIR", "./out"))
    out_dir.mkdir(parents=True, exist_ok=True)

    messages = client.fetch_messages(mailbox_user=mailbox_user, hours_back=hours_back)
    processed: list[dict] = []

    for raw in messages:
        normalized = normalize_message(raw)
        if has_message(normalized["id"]):
            continue

        classification = classify_and_score(normalized, rules)
        record = {**normalized, **classification}
        record["summary"] = summarize_message(record)
        record["reply_draft"] = suggest_reply(record) if record["needs_reply"] else ""

        save_message(record)
        processed.append(record)

    digest_md = daily_digest(processed)
    digest_file = out_dir / "digest_diario.md"
    digest_file.write_text(digest_md, encoding="utf-8")

    log_event("info", f"Mensajes procesados: {len(processed)}")
    print(f"OK - procesados={len(processed)} - digest={digest_file}")


if __name__ == "__main__":
    run()
