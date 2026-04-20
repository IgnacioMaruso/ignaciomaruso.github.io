# Plataforma de Facturación y Expensas

Este repositorio contiene una base inicial para construir una plataforma de administración de consorcios enfocada en:

- Generación de facturas y expensas por edificio/unidad.
- Gestión de base de datos de consorcistas y correos electrónicos.
- Envío masivo automático de expensas a fin de mes.
- Operación multi-edificio (escenario inicial: 70 edificios).

## Alcance inicial (MVP)

1. **Modelo de datos** para edificios, unidades, consorcistas, liquidaciones y envíos.
2. **Proceso mensual** para generar destinatarios por edificio y registrar envíos.
3. **Plan funcional/técnico** para construir el producto por etapas.

## Estructura del repositorio

- `docs/arquitectura-mvp.md`: arquitectura recomendada y roadmap.
- `db/schema.sql`: esquema SQL base en PostgreSQL.
- `scripts/generar_envios_fin_de_mes.py`: script base para preparar los envíos del cierre mensual.

## Próximos pasos recomendados

1. Elegir stack final de backend (ej. FastAPI o Node.js).
2. Implementar autenticación y roles (admin, administrador de edificio, auditor).
3. Integrar proveedor de email transaccional (SES, SendGrid, Resend).
4. Automatizar corrida fin de mes con `cron` o scheduler en la nube.
