"""Keyword rules used by the rule-based classifier."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RuleSet:
    """Container with ordered keyword rules by category."""

    category_keywords: dict[str, set[str]]


DEFAULT_RULES = RuleSet(
    category_keywords={
        "Pagos": {
            "pago",
            "pagos",
            "transferencia",
            "comprobante",
            "comprobante de pago",
            "expensas abonadas",
            "deuda",
            "saldo",
            "vencimiento",
            "factura",
            "recibo",
            "alias",
            "cbu",
            "depósito",
            "deposito",
            "acreditación",
            "acreditacion",
            "liquidación",
            "liquidacion",
            "cobranza",
        },
        "Proveedores": {
            "presupuesto",
            "cotización",
            "cotizacion",
            "servicio técnico",
            "servicio tecnico",
            "reparación",
            "reparacion",
            "mantenimiento",
            "limpieza",
            "fumigación",
            "fumigacion",
            "ascensores",
            "electricidad",
            "plomería",
            "plomeria",
            "gas",
            "seguridad",
            "cámaras",
            "camaras",
            "pintura",
            "albañilería",
            "albanileria",
            "visita técnica",
            "visita tecnica",
            "instalación",
            "instalacion",
            "materiales",
            "proveedor",
            "trabajo realizado",
            "orden de trabajo",
        },
        "Consorcistas": {
            "reclamo",
            "consulta",
            "vecino",
            "propietario",
            "inquilino",
            "unidad",
            "departamento",
            "depto",
            "edificio",
            "administración",
            "administracion",
            "consorcio",
            "ruidos",
            "filtración",
            "filtracion",
            "humedad",
            "expensas",
            "reglamento",
            "convivencia",
            "solicitud",
            "portería",
            "porteria",
            "encargado",
        },
    }
)
