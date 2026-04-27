from __future__ import annotations


def suggest_reply(message: dict) -> str:
    subject = message.get("subject", "")
    sender = message.get("sender", "")
    return (
        f"Hola {sender},\n\n"
        f"Gracias por el correo sobre '{subject}'.\n"
        "Lo revisé y te confirmo avances hoy.\n\n"
        "Saludos."
    )
