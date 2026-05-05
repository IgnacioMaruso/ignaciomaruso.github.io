CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS edificios (
  id TEXT PRIMARY KEY,
  nombre TEXT NOT NULL,
  direccion TEXT,
  observaciones TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS unidades (
  id TEXT PRIMARY KEY,
  edificio_id TEXT REFERENCES edificios(id) ON DELETE CASCADE,
  piso TEXT,
  departamento TEXT,
  identificador TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS inquilinos (
  id TEXT PRIMARY KEY,
  unidad_id TEXT REFERENCES unidades(id) ON DELETE CASCADE,
  nombre TEXT,
  apellido TEXT,
  telefono TEXT,
  email TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS reclamos (
  id TEXT PRIMARY KEY,
  edificio_id TEXT REFERENCES edificios(id) ON DELETE SET NULL,
  unidad_id TEXT REFERENCES unidades(id) ON DELETE SET NULL,
  categoria TEXT,
  canal TEXT,
  estado TEXT,
  descripcion TEXT,
  fecha DATE,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS expensas (
  id TEXT PRIMARY KEY,
  unidad_id TEXT REFERENCES unidades(id) ON DELETE SET NULL,
  edificio_id TEXT REFERENCES edificios(id) ON DELETE SET NULL,
  periodo TEXT,
  monto NUMERIC(12,2) DEFAULT 0,
  estado TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS multas (
  id TEXT PRIMARY KEY,
  unidad_id TEXT REFERENCES unidades(id) ON DELETE SET NULL,
  edificio_id TEXT REFERENCES edificios(id) ON DELETE SET NULL,
  periodo TEXT,
  monto NUMERIC(12,2) DEFAULT 0,
  estado TEXT,
  motivo TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);
