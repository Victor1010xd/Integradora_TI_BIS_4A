-- Esquema "ml-distribucion" de la base "ml" (mismo diagrama de pgAdmin).
-- Es seguro ejecutarlo varias veces: solo crea lo que falte, no borra datos.
-- La app lo ejecuta sola al conectarse; también puedes correrlo en pgAdmin (Query Tool).

CREATE SCHEMA IF NOT EXISTS "ml-distribucion";

CREATE TABLE IF NOT EXISTS "ml-distribucion".usuarios (
    id_usuario  SERIAL PRIMARY KEY,
    nombres     VARCHAR(100) NOT NULL,
    apellido1   VARCHAR(100) NOT NULL,
    apellido2   VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS "ml-distribucion".vehiculos (
    id_vehiculo          SERIAL PRIMARY KEY,
    modelo               VARCHAR(50)  NOT NULL,
    marca                VARCHAR(50)  NOT NULL,
    matricula            VARCHAR(20)  NOT NULL,
    descripcion_vehiculo VARCHAR(255),
    id_usuario_fk        INTEGER NOT NULL
        REFERENCES "ml-distribucion".usuarios (id_usuario) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS "ml-distribucion".cajones (
    id_cajon       SERIAL PRIMARY KEY,
    nombre         VARCHAR(50) NOT NULL,
    hora_apertura  TIME NOT NULL,
    hora_cierre    TIME NOT NULL,
    id_vehiculo_fk INTEGER
        REFERENCES "ml-distribucion".vehiculos (id_vehiculo) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS "ml-distribucion".roles (
    id_rol          SERIAL PRIMARY KEY,
    rol             VARCHAR(20) NOT NULL CHECK (rol IN ('conductor', 'supervisor')),
    rol_descripcion VARCHAR(255),
    id_usuario_fk   INTEGER NOT NULL
        REFERENCES "ml-distribucion".usuarios (id_usuario) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS "ml-distribucion".contactos (
    id_contacto   SERIAL PRIMARY KEY,
    telefono      VARCHAR(10) NOT NULL,
    email         VARCHAR(150) NOT NULL,
    id_usuario_fk INTEGER NOT NULL
        REFERENCES "ml-distribucion".usuarios (id_usuario) ON DELETE CASCADE
);

-- Credenciales del inicio de sesión (la contraseña se guarda cifrada, nunca en texto plano).
CREATE TABLE IF NOT EXISTS "ml-distribucion".cuentas (
    id_cuenta     SERIAL PRIMARY KEY,
    id_usuario_fk INTEGER NOT NULL UNIQUE
        REFERENCES "ml-distribucion".usuarios (id_usuario) ON DELETE CASCADE,
    password_hash VARCHAR(256) NOT NULL
);

-- Columnas que usa la app y que no vienen en el diagrama:
--   usuarios.estatus  -> bloqueo manual del supervisor (habilitado / deshabilitado)
--   cajones.paquetes  -> paquetes entregados en el turno
ALTER TABLE "ml-distribucion".usuarios
    ADD COLUMN IF NOT EXISTS estatus VARCHAR(20) NOT NULL DEFAULT 'habilitado';
ALTER TABLE "ml-distribucion".cajones
    ADD COLUMN IF NOT EXISTS paquetes INTEGER NOT NULL DEFAULT 0;
