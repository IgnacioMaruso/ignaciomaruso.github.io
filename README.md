# Mail Assistant (Outlook + Python + PowerShell)

Starter kit para un asistente de correo laboral que:
- lee correos de Outlook/Microsoft 365,
- prioriza y clasifica,
- genera resumen diario,
- sugiere borradores de respuesta.

## 1) Requisitos
- Python 3.11+
- Cuenta Microsoft 365
- App registrada en Microsoft Entra ID con permisos:
  - `Mail.Read`
  - `Mail.ReadWrite` (opcional)
  - `Mail.Send` (opcional)

## 2) Configuración rápida
```bash
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Completar `.env` con credenciales de Graph y usuario objetivo (`MAILBOX_USER`).

## 3) Ejecutar
```bash
python -m app.main
```

Salida esperada:
- Base SQLite `assistant.db`
- Digest en `out/digest_diario.md`
- Logs en tabla `run_events`

## 4) Programar en Windows (PowerShell)
Usar `scripts/run_daily.ps1` desde Task Scheduler:
- 08:30 resumen matinal
- 13:00 resumen intermedio
- 17:30 resumen cierre

Ejemplo de acción:
- Program/script: `powershell.exe`
- Argumentos: `-ExecutionPolicy Bypass -File C:\ruta\mail-assistant\scripts\run_daily.ps1`

## 5) Próximos pasos recomendados
1. Cambiar `summarize.py` para usar tu proveedor LLM corporativo.
2. Agregar envío del digest por Teams webhook o correo.
3. Persistir trazabilidad de acciones (enviar, descartar, responder).
4. Añadir dashboard simple (Streamlit/FastAPI).

## 6) Seguridad
- No guardar contenido sensible si no es necesario.
- Enmascarar PII antes de enviar a LLM.
- Usar secretos en Vault/Azure Key Vault en producción.
