"""Utilities to ensure Gmail labels exist and are mapped to IDs."""

from __future__ import annotations

from dataclasses import dataclass

from gmail_client import GmailClient


@dataclass(frozen=True)
class LabelRegistry:
    pagos: str
    proveedores: str
    consorcistas: str
    revisar_manual: str
    procesado: str

    def by_category(self, category: str) -> str:
        mapping = {
            "Pagos": self.pagos,
            "Proveedores": self.proveedores,
            "Consorcistas": self.consorcistas,
            "Revisar_manual": self.revisar_manual,
        }
        return mapping[category]


def ensure_labels(
    gmail_client: GmailClient,
    label_pagos: str,
    label_proveedores: str,
    label_consorcistas: str,
    label_revisar_manual: str,
    label_procesado: str,
) -> LabelRegistry:
    """Ensure mandatory labels exist and return their IDs."""
    existing = gmail_client.list_labels()

    def get_or_create(name: str) -> str:
        if name in existing:
            return existing[name]
        created_id = gmail_client.create_label(name)
        existing[name] = created_id
        return created_id

    return LabelRegistry(
        pagos=get_or_create(label_pagos),
        proveedores=get_or_create(label_proveedores),
        consorcistas=get_or_create(label_consorcistas),
        revisar_manual=get_or_create(label_revisar_manual),
        procesado=get_or_create(label_procesado),
    )
