-- Esquema base PostgreSQL para plataforma de facturación y expensas.

CREATE TABLE edificios (
  id BIGSERIAL PRIMARY KEY,
  nombre VARCHAR(150) NOT NULL,
  codigo VARCHAR(30) UNIQUE NOT NULL,
  direccion TEXT NOT NULL,
  activo BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE unidades (
  id BIGSERIAL PRIMARY KEY,
  edificio_id BIGINT NOT NULL REFERENCES edificios(id),
  identificador VARCHAR(50) NOT NULL,
  coeficiente NUMERIC(10,6) NOT NULL DEFAULT 0,
  activa BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
  UNIQUE (edificio_id, identificador)
);

CREATE TABLE consorcistas (
  id BIGSERIAL PRIMARY KEY,
  nombre VARCHAR(120) NOT NULL,
  apellido VARCHAR(120) NOT NULL,
  documento VARCHAR(30),
  telefono VARCHAR(30),
  activo BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE unidad_consorcista (
  id BIGSERIAL PRIMARY KEY,
  unidad_id BIGINT NOT NULL REFERENCES unidades(id),
  consorcista_id BIGINT NOT NULL REFERENCES consorcistas(id),
  es_titular BOOLEAN NOT NULL DEFAULT TRUE,
  desde DATE NOT NULL DEFAULT CURRENT_DATE,
  hasta DATE,
  UNIQUE (unidad_id, consorcista_id, desde)
);

CREATE TABLE emails_unidad (
  id BIGSERIAL PRIMARY KEY,
  unidad_id BIGINT NOT NULL REFERENCES unidades(id),
  email VARCHAR(255) NOT NULL,
  nombre_contacto VARCHAR(120),
  principal BOOLEAN NOT NULL DEFAULT FALSE,
  validado BOOLEAN NOT NULL DEFAULT FALSE,
  consentimiento_envio BOOLEAN NOT NULL DEFAULT TRUE,
  activo BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
  UNIQUE (unidad_id, email)
);

CREATE TABLE liquidaciones (
  id BIGSERIAL PRIMARY KEY,
  edificio_id BIGINT NOT NULL REFERENCES edificios(id),
  unidad_id BIGINT NOT NULL REFERENCES unidades(id),
  periodo CHAR(7) NOT NULL, -- formato YYYY-MM
  fecha_emision DATE NOT NULL,
  fecha_vencimiento DATE,
  total NUMERIC(14,2) NOT NULL,
  moneda CHAR(3) NOT NULL DEFAULT 'ARS',
  estado VARCHAR(20) NOT NULL DEFAULT 'borrador',
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
  CHECK (estado IN ('borrador', 'emitida', 'enviada', 'vencida', 'pagada')),
  UNIQUE (unidad_id, periodo)
);

CREATE TABLE items_liquidacion (
  id BIGSERIAL PRIMARY KEY,
  liquidacion_id BIGINT NOT NULL REFERENCES liquidaciones(id) ON DELETE CASCADE,
  concepto VARCHAR(200) NOT NULL,
  monto NUMERIC(14,2) NOT NULL,
  orden SMALLINT NOT NULL DEFAULT 1
);

CREATE TABLE envios_expensa (
  id BIGSERIAL PRIMARY KEY,
  liquidacion_id BIGINT NOT NULL REFERENCES liquidaciones(id) ON DELETE CASCADE,
  email VARCHAR(255) NOT NULL,
  estado VARCHAR(20) NOT NULL DEFAULT 'pendiente',
  intento SMALLINT NOT NULL DEFAULT 0,
  ultimo_error TEXT,
  proveedor_id VARCHAR(120),
  enviado_en TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMP NOT NULL DEFAULT NOW(),
  CHECK (estado IN ('pendiente', 'enviado', 'error', 'reintentando')),
  UNIQUE (liquidacion_id, email)
);

CREATE INDEX idx_unidades_edificio ON unidades(edificio_id);
CREATE INDEX idx_emails_unidad_activo ON emails_unidad(unidad_id, activo, validado);
CREATE INDEX idx_liquidaciones_periodo_estado ON liquidaciones(periodo, estado);
CREATE INDEX idx_liquidaciones_edificio ON liquidaciones(edificio_id);
CREATE INDEX idx_envios_estado ON envios_expensa(estado, created_at);
