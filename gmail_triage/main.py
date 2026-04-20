"""Entry point for Gmail triage automation."""

from __future__ import annotations

import csv
from datetime import datetime, timezone

from classifier import RuleBasedClassifier
from config import load_settings
from gmail_client import GmailClient
from labels import ensure_labels
from logger_setup import setup_logger
from utils import extract_email_from_header


def append_csv_row(csv_path, row: dict[str, str]) -> None:
    file_exists = csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as csv_file:
        fieldnames = [
            "processed_at",
            "from_email",
            "subject",
            "category",
            "confidence",
            "message_id",
        ]
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def run() -> None:
    settings = load_settings()
    logger = setup_logger(settings.output_dir / settings.log_file_name)
    csv_path = settings.output_dir / settings.csv_file_name

    logger.info("Starting Gmail triage execution")

    try:
        gmail_client = GmailClient(
            credentials_path=settings.credentials_path,
            token_path=settings.token_path,
        )
    except Exception as exc:
        logger.exception("Could not initialize Gmail API client: %s", exc)
        raise

    label_registry = ensure_labels(
        gmail_client=gmail_client,
        label_pagos=settings.label_pagos,
        label_proveedores=settings.label_proveedores,
        label_consorcistas=settings.label_consorcistas,
        label_revisar_manual=settings.label_revisar_manual,
        label_procesado=settings.label_procesado,
    )
    logger.info("Label verification complete")

    classifier = RuleBasedClassifier()

    messages = gmail_client.list_messages(
        unread_only=settings.unread_only,
        max_results=settings.max_messages,
        exclude_label_id=label_registry.procesado,
    )
    logger.info("Messages fetched: %s", len(messages))

    for message_ref in messages:
        message_id = message_ref["id"]
        try:
            message = gmail_client.get_message(message_id)
            if label_registry.procesado in message.label_ids:
                logger.info("Skipping message %s (already processed)", message.message_id)
                continue

            result = classifier.classify(
                subject=message.subject,
                snippet=message.snippet,
                body=message.body,
            )

            category_label_id = label_registry.by_category(result.category)
            labels_to_add = [category_label_id, label_registry.procesado]

            gmail_client.modify_labels(message_id=message.message_id, add_label_ids=labels_to_add)

            from_email = extract_email_from_header(message.from_header)
            append_csv_row(
                csv_path,
                {
                    "processed_at": datetime.now(timezone.utc).isoformat(),
                    "from_email": from_email,
                    "subject": message.subject,
                    "category": result.category,
                    "confidence": result.confidence,
                    "message_id": message.message_id,
                },
            )

            logger.info(
                "Processed message_id=%s category=%s confidence=%s scores=%s",
                message.message_id,
                result.category,
                result.confidence,
                result.scores,
            )
        except Exception as exc:
            logger.exception("Error processing message %s: %s", message_id, exc)

    logger.info("Gmail triage execution finished")


if __name__ == "__main__":
    run()
