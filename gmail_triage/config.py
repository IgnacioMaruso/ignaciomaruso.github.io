"""Configuration loader for Gmail triage project."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    token_path: Path
    credentials_path: Path
    label_pagos: str
    label_proveedores: str
    label_consorcistas: str
    label_revisar_manual: str
    label_procesado: str
    max_messages: int
    unread_only: bool
    output_dir: Path
    log_file_name: str
    csv_file_name: str

    @property
    def labels_map(self) -> dict[str, str]:
        """Return canonical category -> Gmail label name mapping."""
        return {
            "Pagos": self.label_pagos,
            "Proveedores": self.label_proveedores,
            "Consorcistas": self.label_consorcistas,
            "Revisar_manual": self.label_revisar_manual,
        }


def _as_bool(value: str, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def load_settings(dotenv_path: str | None = None) -> Settings:
    """Load configuration from .env file and environment variables."""
    if dotenv_path:
        load_dotenv(dotenv_path=dotenv_path)
    else:
        load_dotenv()

    token_path = Path(os.getenv("GMAIL_TOKEN_PATH", "token.json"))
    credentials_path = Path(os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json"))
    output_dir = Path(os.getenv("OUTPUT_DIR", "output"))

    settings = Settings(
        token_path=token_path,
        credentials_path=credentials_path,
        label_pagos=os.getenv("LABEL_PAGOS", "Pagos"),
        label_proveedores=os.getenv("LABEL_PROVEEDORES", "Proveedores"),
        label_consorcistas=os.getenv("LABEL_CONSORCISTAS", "Consorcistas"),
        label_revisar_manual=os.getenv("LABEL_REVISAR_MANUAL", "Revisar_manual"),
        label_procesado=os.getenv("LABEL_PROCESADO", "Procesado_por_script"),
        max_messages=int(os.getenv("MAX_MESSAGES_PER_RUN", "25")),
        unread_only=_as_bool(os.getenv("UNREAD_ONLY", "true"), default=True),
        output_dir=output_dir,
        log_file_name=os.getenv("LOG_FILE_NAME", "gmail_triage.log"),
        csv_file_name=os.getenv("CSV_FILE_NAME", "processed_emails.csv"),
    )

    settings.output_dir.mkdir(parents=True, exist_ok=True)
    return settings
