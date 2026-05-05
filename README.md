# Consorcio Estudio Magallanes - CRM

MVP de CRM web para administración de consorcios.

## Arquitectura (multi-equipo)
- **Frontend:** `index.html` (se puede publicar en GitHub Pages).
- **Backend:** API Node/Express (`backend.js`).
- **Base de datos:** PostgreSQL (tablas en `sql/schema.sql`).

Con esta arquitectura, la información queda en una base central y se puede usar desde varios equipos al mismo tiempo.

## Configuración rápida

### 1) Base de datos PostgreSQL
Crear una base (Supabase/Neon/Render/etc.) y ejecutar:

```sql
-- correr en PostgreSQL
\i sql/schema.sql
```

### 2) Backend
```bash
npm install
export DATABASE_URL="postgresql://USER:PASS@HOST:5432/DB"
npm start
```
API por defecto en `http://localhost:3000`.

### 3) Frontend
Abrí `index.html` en el navegador.
Al iniciar, pide la **URL de la API** (ej: `http://localhost:3000` o URL pública de Render).

## Deploy sugerido
- Frontend en GitHub Pages.
- Backend en Render/Railway/Fly.io.
- PostgreSQL en Supabase/Neon.

## Endpoints
- `GET /health`
- `GET /api/db`
- `POST /api/:table` (`edificios`, `unidades`, `inquilinos`, `reclamos`, `expensas`, `multas`)
