import argparse
import os
import smtplib
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from email.message import EmailMessage


@dataclass
class GmailConfig:
    user: str
    app_password: str
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587


class DatabaseManager:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        with closing(self._connect()) as conn, conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS contacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS email_queue (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    recipient_email TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    body TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    error_message TEXT,
                    created_at TEXT NOT NULL,
                    sent_at TEXT
                )
                """
            )

    def add_contact(self, name: str, email: str) -> int:
        now = datetime.now(timezone.utc).isoformat()
        with closing(self._connect()) as conn, conn:
            cursor = conn.execute(
                "INSERT INTO contacts (name, email, created_at) VALUES (?, ?, ?)",
                (name, email, now),
            )
            return int(cursor.lastrowid)

    def queue_email(self, to_email: str, subject: str, body: str) -> int:
        now = datetime.now(timezone.utc).isoformat()
        with closing(self._connect()) as conn, conn:
            cursor = conn.execute(
                """
                INSERT INTO email_queue (recipient_email, subject, body, status, created_at)
                VALUES (?, ?, ?, 'pending', ?)
                """,
                (to_email, subject, body, now),
            )
            return int(cursor.lastrowid)

    def list_pending_emails(self) -> list[sqlite3.Row]:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT id, recipient_email, subject, body
                FROM email_queue
                WHERE status = 'pending'
                ORDER BY id ASC
                """
            ).fetchall()
            return list(rows)

    def update_email_status(self, email_id: int, status: str, error_message: str | None = None) -> None:
        sent_at = datetime.now(timezone.utc).isoformat() if status == "sent" else None
        with closing(self._connect()) as conn, conn:
            conn.execute(
                """
                UPDATE email_queue
                SET status = ?, error_message = ?, sent_at = ?
                WHERE id = ?
                """,
                (status, error_message, sent_at, email_id),
            )

    def list_queue(self) -> list[sqlite3.Row]:
        with closing(self._connect()) as conn:
            rows = conn.execute(
                """
                SELECT id, recipient_email, subject, status, error_message, created_at, sent_at
                FROM email_queue
                ORDER BY id DESC
                """
            ).fetchall()
            return list(rows)


class GmailSender:
    def __init__(self, config: GmailConfig) -> None:
        self.config = config

    def send(self, to_email: str, subject: str, body: str) -> None:
        msg = EmailMessage()
        msg["From"] = self.config.user
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.set_content(body)

        with smtplib.SMTP(self.config.smtp_host, self.config.smtp_port, timeout=30) as smtp:
            smtp.starttls()
            smtp.login(self.config.user, self.config.app_password)
            smtp.send_message(msg)


class EmailAutomationSystem:
    def __init__(self, db: DatabaseManager, sender: GmailSender) -> None:
        self.db = db
        self.sender = sender

    def send_pending_emails(self) -> tuple[int, int]:
        pending = self.db.list_pending_emails()
        sent, failed = 0, 0

        for row in pending:
            email_id = row["id"]
            try:
                self.sender.send(
                    to_email=row["recipient_email"],
                    subject=row["subject"],
                    body=row["body"],
                )
                self.db.update_email_status(email_id, "sent")
                sent += 1
            except Exception as exc:  # noqa: BLE001
                self.db.update_email_status(email_id, "failed", str(exc))
                failed += 1

        return sent, failed


def get_db_path() -> str:
    return os.getenv("MAILER_DB_PATH", "mailer.db")


def get_gmail_config() -> GmailConfig:
    user = os.getenv("GMAIL_USER")
    app_password = os.getenv("GMAIL_APP_PASSWORD")

    if not user or not app_password:
        raise ValueError(
            "Faltan variables de entorno. Definí GMAIL_USER y GMAIL_APP_PASSWORD para enviar correos."
        )

    return GmailConfig(user=user, app_password=app_password)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Sistema de base de datos + Gmail para envío automático de correos"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init-db", help="Crea tablas de contactos y cola de correos")

    add_contact = sub.add_parser("add-contact", help="Agrega un contacto a la base de datos")
    add_contact.add_argument("--name", required=True)
    add_contact.add_argument("--email", required=True)

    queue_mail = sub.add_parser("queue-mail", help="Encola un correo para envío automático")
    queue_mail.add_argument("--to", required=True)
    queue_mail.add_argument("--subject", required=True)
    queue_mail.add_argument("--body", required=True)

    sub.add_parser("send-pending", help="Envía todos los correos pendientes")
    sub.add_parser("list-queue", help="Lista toda la cola de correos")

    return parser


def main() -> None:
    args = build_parser().parse_args()
    db = DatabaseManager(get_db_path())

    if args.command == "init-db":
        db.init_db()
        print("Base de datos inicializada.")
        return

    if args.command == "add-contact":
        db.init_db()
        contact_id = db.add_contact(args.name, args.email)
        print(f"Contacto creado con ID {contact_id}.")
        return

    if args.command == "queue-mail":
        db.init_db()
        mail_id = db.queue_email(args.to, args.subject, args.body)
        print(f"Correo encolado con ID {mail_id}.")
        return

    if args.command == "list-queue":
        db.init_db()
        rows = db.list_queue()
        if not rows:
            print("No hay correos en cola.")
            return
        for row in rows:
            print(
                f"#{row['id']} | to={row['recipient_email']} | subject={row['subject']} | "
                f"status={row['status']} | error={row['error_message']}"
            )
        return

    if args.command == "send-pending":
        db.init_db()
        config = get_gmail_config()
        sender = GmailSender(config)
        automation = EmailAutomationSystem(db, sender)
        sent, failed = automation.send_pending_emails()
        print(f"Resultado envío: enviados={sent}, fallidos={failed}")
        return


if __name__ == "__main__":
    main()
