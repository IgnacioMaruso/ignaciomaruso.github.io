# Sistema automático de base de datos + Gmail

Este proyecto implementa un sistema simple para:

1. Guardar una base de datos local (`SQLite`) con contactos y correos pendientes.
2. Conectarse con Gmail vía SMTP.
3. Encolar correos y enviarlos automáticamente en lote.

## Requisitos

- Python 3.10+
- Cuenta de Gmail con **App Password** habilitado

> Nota: Gmail ya no permite autenticación simple con usuario/clave normal para apps externas. Se recomienda usar App Password con 2FA.

## Configuración

1. Exportá estas variables de entorno:

```bash
export GMAIL_USER="tu_correo@gmail.com"
export GMAIL_APP_PASSWORD="tu_app_password"
```

2. (Opcional) Elegí el archivo de base de datos:

```bash
export MAILER_DB_PATH="mailer.db"
```

## Uso

### 1) Crear/actualizar esquema

```bash
python mailer_system.py init-db
```

### 2) Agregar contacto

```bash
python mailer_system.py add-contact --name "Juan" --email "juan@email.com"
```

### 3) Encolar correo para un contacto

```bash
python mailer_system.py queue-mail --to "juan@email.com" --subject "Hola" --body "Este es un mensaje automático"
```

### 4) Enviar todos los pendientes

```bash
python mailer_system.py send-pending
```

### 5) Ver cola actual

```bash
python mailer_system.py list-queue
```

## Flujo recomendado

- Tu app principal inserta correos en `email_queue`.
- Un cron job (cada 1-5 min) ejecuta `send-pending`.
- El sistema marca como `sent` o `failed` con mensaje de error.

Ejemplo de cron (cada 2 minutos):

```bash
*/2 * * * * cd /ruta/al/proyecto && /usr/bin/python3 mailer_system.py send-pending >> mailer.log 2>&1
```

## Seguridad

- No subas tus credenciales a Git.
- Usá variables de entorno.
- Si querés escalar, migrá a OAuth2 o proveedor transaccional (SendGrid, SES, etc.).
