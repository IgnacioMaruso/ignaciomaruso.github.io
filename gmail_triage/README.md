# Gmail Triage para Administración de Consorcios

Proyecto en Python para leer correos de Gmail, clasificarlos automáticamente en 4 categorías (`Pagos`, `Proveedores`, `Consorcistas`, `Revisar_manual`), aplicar etiquetas y guardar trazabilidad en log + CSV.

---

## 1) Crear el proyecto

Si partís de cero:

```bash
mkdir gmail_triage
cd gmail_triage
```

Copiá dentro los archivos de este repositorio.

---

## 2) Instalar dependencias

Recomendado con entorno virtual:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 3) Habilitar Gmail API

1. Entrá a [Google Cloud Console](https://console.cloud.google.com/).
2. Creá un proyecto nuevo (o usá uno existente).
3. Activá **Gmail API** desde `APIs & Services > Library`.
4. En `OAuth consent screen`, configurá la app (External o Internal).
5. Agregá tu usuario como test user si la app está en modo testing.

---

## 4) Generar `credentials.json` desde Google Cloud

1. Ir a `APIs & Services > Credentials`.
2. Click en `Create Credentials > OAuth client ID`.
3. Elegir tipo **Desktop app**.
4. Descargar el JSON y renombrarlo como `credentials.json`.

---

## 5) Dónde colocar `credentials.json`

Colocalo en la raíz del proyecto (`gmail_triage/credentials.json`) o indicá otra ruta en `.env` con `GMAIL_CREDENTIALS_PATH`.

---

## 6) Ejecutar por primera vez

1. Copiá el archivo de ejemplo:

```bash
cp .env.example .env
```

2. Ajustá valores de `.env` según tu entorno.

3. Ejecutá:

```bash
python main.py
```

---

## 7) Autorizar Gmail con OAuth

En la primera ejecución:

- Se abre el navegador para autorizar la cuenta.
- Al aprobar permisos, el script guarda `token.json`.
- En siguientes corridas reutiliza el token y refresca automáticamente cuando haga falta.

Permiso usado: `https://www.googleapis.com/auth/gmail.modify` (lee y etiqueta mensajes, no borra ni responde).

---

## 8) Probar que clasifica bien

Ejecutá tests:

```bash
pytest -q
```

Los tests de `tests/test_classifier.py` validan los casos solicitados para cada categoría.

---

## 9) Cambiar palabras clave

Editá `rules.py` en `DEFAULT_RULES.category_keywords`.

Cada clave del diccionario es una categoría y su valor es un `set` de términos.

---

## 10) Programarlo cada 5 minutos en Mac

### Opción A: `cron`

1. Obtener paths absolutos:

```bash
which python3
pwd
```

2. Editar crontab:

```bash
crontab -e
```

3. Agregar línea (ejemplo):

```cron
*/5 * * * * cd /ruta/completa/gmail_triage && /ruta/completa/gmail_triage/.venv/bin/python main.py >> /ruta/completa/gmail_triage/output/cron.log 2>&1
```

### Opción B: scheduler simple (loop)

Podés crear un wrapper que ejecute `main.run()` cada 300 segundos, pero para producción inicial se recomienda `cron` por simplicidad y robustez.

---

## Flujo funcional del script

1. Carga configuración desde `.env`.
2. Conecta a Gmail API con OAuth.
3. Verifica/crea etiquetas requeridas.
4. Busca mails en INBOX (`unread_only` configurable).
5. Excluye correos ya marcados con `Procesado_por_script`.
6. Clasifica por reglas (con salida de confianza `alta`, `media`, `baja`).
7. Aplica etiqueta de categoría + `Procesado_por_script`.
8. Registra resultado en:
   - `output/gmail_triage.log`
   - `output/processed_emails.csv`

---

## Estructura

```text
gmail_triage/
  main.py
  config.py
  gmail_client.py
  classifier.py
  rules.py
  labels.py
  logger_setup.py
  utils.py
  requirements.txt
  .env.example
  README.md
  /output/
  /tests/
    test_classifier.py
```

---

## Seguridad y control implementado

- No borra correos.
- No responde correos.
- No archiva correos.
- Solo lee, clasifica y agrega etiquetas.
- Lógica centralizada para extender acciones futuras sin romper comportamiento actual.
