#!/usr/bin/env python3
"""Genera destinatarios de envíos de expensas para un período (YYYY-MM).

Uso:
  python scripts/generar_envios_fin_de_mes.py --periodo 2026-04

Este script imprime un resumen por edificio y puede exportar un CSV con
las liquidaciones emitidas y sus emails destino.
"""

from __future__ import annotations

import argparse
import csv
import os
from dataclasses import dataclass

import psycopg


@dataclass
class Destinatario:
    edificio_id: int
    edificio_nombre: str
    liquidacion_id: int
    unidad_identificador: str
    email: str


def obtener_destinatarios(conn: psycopg.Connection, periodo: str) -> list[Destinatario]:
    query = """
    SELECT
      e.id AS edificio_id,
      e.nombre AS edificio_nombre,
      l.id AS liquidacion_id,
      u.identificador AS unidad_identificador,
      em.email
    FROM liquidaciones l
    JOIN edificios e ON e.id = l.edificio_id
    JOIN unidades u ON u.id = l.unidad_id
    JOIN emails_unidad em ON em.unidad_id = u.id
    WHERE l.periodo = %(periodo)s
      AND l.estado = 'emitida'
      AND em.activo = TRUE
      AND em.validado = TRUE
      AND em.consentimiento_envio = TRUE
    ORDER BY e.id, u.identificador;
    """
    with conn.cursor() as cur:
        cur.execute(query, {"periodo": periodo})
        rows = cur.fetchall()

    return [Destinatario(*row) for row in rows]


def exportar_csv(destinatarios: list[Destinatario], output_path: str) -> None:
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "edificio_id",
            "edificio_nombre",
            "liquidacion_id",
            "unidad_identificador",
            "email",
        ])
        for d in destinatarios:
            writer.writerow([
                d.edificio_id,
                d.edificio_nombre,
                d.liquidacion_id,
                d.unidad_identificador,
                d.email,
            ])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--periodo", required=True, help="Formato YYYY-MM")
    parser.add_argument("--output", default="envios_fin_de_mes.csv")
    args = parser.parse_args()

    dsn = os.getenv("DATABASE_URL")
    if not dsn:
        raise SystemExit("Falta variable DATABASE_URL")

    with psycopg.connect(dsn) as conn:
        destinatarios = obtener_destinatarios(conn, args.periodo)

    if not destinatarios:
        print(f"Sin destinatarios para período {args.periodo}")
        return

    # Resumen por edificio
    resumen: dict[int, tuple[str, int]] = {}
    for d in destinatarios:
        nombre, cantidad = resumen.get(d.edificio_id, (d.edificio_nombre, 0))
        resumen[d.edificio_id] = (nombre, cantidad + 1)

    print(f"Período: {args.periodo}")
    print(f"Total de envíos a preparar: {len(destinatarios)}")
    print("Detalle por edificio:")
    for edificio_id, (nombre, cantidad) in resumen.items():
        print(f"- {edificio_id} | {nombre}: {cantidad} envío(s)")

    exportar_csv(destinatarios, args.output)
    print(f"CSV generado: {args.output}")


if __name__ == "__main__":
    main()
