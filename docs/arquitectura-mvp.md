# Arquitectura MVP — Facturación y Expensas

## Objetivo
Diseñar una plataforma que permita administrar **70 edificios**, liquidar expensas mensuales y enviar automáticamente el resumen a cada consorcista al cierre de mes.

## Módulos funcionales

1. **Edificios y unidades**
   - Alta/baja/modificación de edificios.
   - Alta de unidades funcionales por edificio.
2. **Consorcistas y contactos**
   - Titulares por unidad.
   - Múltiples emails por unidad (titular, administración, alternativo).
   - Validación de email principal y estado de consentimiento.
3. **Facturación y expensas**
   - Registro de conceptos (ordinarias, extraordinarias, fondo de reserva, etc.).
   - Liquidación por período (ej. 2026-04).
   - Estado: borrador, emitida, enviada, vencida, pagada.
4. **Envíos automáticos**
   - Proceso de fin de mes por edificio o lote de edificios.
   - Generación de comprobante PDF (siguiente iteración).
   - Registro de trazabilidad (pendiente, enviado, error, reintento).
5. **Reportes**
   - Cobranza por edificio y período.
   - Tasa de entrega de emails.
   - Morosidad por unidad.

## Diseño técnico sugerido

- **Backend API**: FastAPI (Python) o NestJS (Node.js).
- **Base de datos**: PostgreSQL.
- **Jobs programados**: Celery/Redis o cron + worker.
- **Frontend**: React/Next.js.
- **Email transaccional**: AWS SES / SendGrid / Resend.
- **Almacenamiento de PDFs**: S3 compatible.

## Flujo de fin de mes (automatizado)

1. Scheduler dispara job el último día de cada mes (o día hábil configurado).
2. El job recorre edificios activos.
3. Para cada edificio:
   - Busca liquidaciones en estado `emitida` del período.
   - Obtiene emails activos y validados por unidad.
   - Encola envío por cada destinatario.
4. Worker envía correo y registra resultado.
5. Panel muestra estado agregado por edificio: enviados/error/pendientes.

## Escalabilidad para 70 edificios

- Índices por `edificio_id`, `periodo`, `estado`.
- Jobs por lotes para evitar picos.
- Reintentos exponenciales para email.
- Idempotencia por clave única (`liquidacion_id`, `email`).

## Seguridad y cumplimiento

- Hash de contraseñas con Argon2/Bcrypt.
- Trazabilidad de auditoría (quién creó/modificó/liquidó).
- Control de acceso por rol.
- Políticas de backup diario y restauración verificada.

## Roadmap recomendado

### Fase 1 (2-4 semanas)
- Modelo de datos + API CRUD de edificios, unidades y contactos.
- Carga inicial de 70 edificios y base de emails.

### Fase 2 (3-5 semanas)
- Motor de liquidaciones mensuales.
- Estados de factura/expensa y reportes básicos.

### Fase 3 (2-4 semanas)
- Envío automático fin de mes + trazabilidad + reintentos.
- Panel de monitoreo de envíos.

### Fase 4 (2-3 semanas)
- Portal del consorcista (consulta de comprobantes, pagos, historial).
