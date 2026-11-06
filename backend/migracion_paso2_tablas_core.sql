-- ============================================
-- PASO 2: TABLAS CORE (existentes)
-- ============================================

-- Personas
CREATE TABLE personas (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    apellido VARCHAR(255),
    alias VARCHAR(255),
    fecha_nacimiento VARCHAR(50),
    fecha_muerte VARCHAR(50),
    nacionalidad VARCHAR(100),
    biografia TEXT,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_personas_nombre ON personas(nombre);

-- Lugares
CREATE TABLE lugares (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    tipo VARCHAR(100),
    pais VARCHAR(100),
    region VARCHAR(100),
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_lugares_nombre ON lugares(nombre);

-- Instituciones
CREATE TABLE instituciones (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    tipo VARCHAR(100),
    pais VARCHAR(100),
    fecha_fundacion VARCHAR(50),
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_instituciones_nombre ON instituciones(nombre);

-- Conceptos
CREATE TABLE conceptos (
    id SERIAL PRIMARY KEY,
    termino VARCHAR(255) NOT NULL,
    ambito VARCHAR(100),
    definicion TEXT,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_conceptos_termino ON conceptos(termino);

-- Eventos
CREATE TABLE eventos (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(255) NOT NULL,
    fecha_inicio VARCHAR(50),
    fecha_fin VARCHAR(50),
    tipo VARCHAR(100),
    descripcion TEXT,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_eventos_titulo ON eventos(titulo);

-- Cargos
CREATE TABLE cargos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    tipo VARCHAR(100),
    periodo VARCHAR(100),
    descripcion TEXT,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Fechas
CREATE TABLE fechas (
    id SERIAL PRIMARY KEY,
    texto VARCHAR(255) NOT NULL,
    fecha_inicio VARCHAR(50),
    fecha_fin VARCHAR(50),
    tipo VARCHAR(100),
    contexto TEXT,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Autores
CREATE TABLE autores (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    apellido VARCHAR(255),
    fecha_nacimiento VARCHAR(50),
    fecha_muerte VARCHAR(50),
    nacionalidad VARCHAR(100),
    biografia TEXT,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Citas
CREATE TABLE citas (
    id SERIAL PRIMARY KEY,
    texto TEXT NOT NULL,
    fuente_id INTEGER,
    pagina VARCHAR(50),
    contexto TEXT,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Etiquetas
CREATE TABLE etiquetas (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    color VARCHAR(20),
    descripcion TEXT,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Relaciones
CREATE TABLE relaciones (
    id SERIAL PRIMARY KEY,
    tipo_a VARCHAR(50) NOT NULL,
    id_a INTEGER NOT NULL,
    tipo_b VARCHAR(50) NOT NULL,
    id_b INTEGER NOT NULL,
    tipo_relacion VARCHAR(50) NOT NULL,
    peso INTEGER NOT NULL DEFAULT 1,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Notas
CREATE TABLE notas (
    id SERIAL PRIMARY KEY,
    texto TEXT NOT NULL,
    tipo VARCHAR(50),
    fuente_id INTEGER,
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Proyectos
CREATE TABLE proyectos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    tema VARCHAR(255),
    descripcion TEXT,
    fecha_inicio VARCHAR(50),
    fecha_fin VARCHAR(50),
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Fuentes (existing model)
CREATE TABLE fuentes (
    id SERIAL PRIMARY KEY,
    titulo VARCHAR(255) NOT NULL,
    subtitulo VARCHAR(255),
    autor VARCHAR(255),
    tipo VARCHAR(100),
    fecha VARCHAR(50),
    periodo VARCHAR(100),
    idioma VARCHAR(50),
    editorial VARCHAR(255),
    volumen VARCHAR(100),
    paginas VARCHAR(100),
    resumen TEXT,
    contenido TEXT,
    observaciones TEXT,
    notas TEXT,
    archivo VARCHAR(255),
    metadata_json TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Documentos
CREATE TABLE documentos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    ruta_archivo VARCHAR(500),
    contenido_texto TEXT NOT NULL DEFAULT '',
    contenido_markdown TEXT,
    tablas_json TEXT,
    procesado BOOLEAN NOT NULL DEFAULT FALSE,
    fecha_procesamiento TIMESTAMP WITH TIME ZONE,
    proyecto_id INTEGER REFERENCES proyectos(id) ON DELETE SET NULL,
    fuente_id INTEGER REFERENCES fuentes(id) ON DELETE SET NULL,
    fuente_primaria_id INTEGER REFERENCES fuentes_primarias(id) ON DELETE SET NULL,
    hash_sha256 VARCHAR(64),
    tamano_bytes INTEGER,
    formato VARCHAR(20),
    paginas INTEGER,
    requiere_ocr BOOLEAN NOT NULL DEFAULT FALSE,
    ocr_aplicado BOOLEAN NOT NULL DEFAULT FALSE,
    metodo_extraccion VARCHAR(50),
    confianza_extraccion VARCHAR(50),
    tiempo_procesamiento_ms INTEGER,
    num_entidades INTEGER,
    signatura VARCHAR(100),
    fondo VARCHAR(200),
    coleccion VARCHAR(200),
    serie VARCHAR(200),
    legajo VARCHAR(100),
    expediente VARCHAR(100),
    folio_inicio VARCHAR(50),
    folio_fin VARCHAR(50),
    repositorio VARCHAR(255),
    fecha_documento VARCHAR(100),
    lugar_expedicion VARCHAR(255),
    tipo_documental VARCHAR(100),
    idioma VARCHAR(50),
    soporte VARCHAR(100),
    creado TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_documentos_hash_sha256 ON documentos(hash_sha256);
CREATE INDEX ix_documentos_fuente_primaria_id ON documentos(fuente_primaria_id);

-- Entidades extraídas
CREATE TABLE entidades_extraidas (
    id SERIAL PRIMARY KEY,
    documento_id INTEGER REFERENCES documentos(id) ON DELETE SET NULL,
    tipo VARCHAR(50) NOT NULL,
    texto VARCHAR(500) NOT NULL,
    confianza DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    contexto TEXT,
    normalizado VARCHAR(500),
    frecuencia INTEGER NOT NULL DEFAULT 1,
    estrategias TEXT,
    metadata_json TEXT,
    segmento VARCHAR(255),
    entidad_curada_tipo VARCHAR(50),
    entidad_curada_id INTEGER,
    creado TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_entidades_extraidas_tipo ON entidades_extraidas(tipo);
CREATE INDEX ix_entidades_extraidas_documento_id ON entidades_extraidas(documento_id);

-- Association tables (existing)
CREATE TABLE fuente_persona (
    fuente_id INTEGER NOT NULL REFERENCES fuentes(id) ON DELETE CASCADE,
    persona_id INTEGER NOT NULL REFERENCES personas(id) ON DELETE CASCADE,
    PRIMARY KEY (fuente_id, persona_id)
);

CREATE TABLE fuente_lugar (
    fuente_id INTEGER NOT NULL REFERENCES fuentes(id) ON DELETE CASCADE,
    lugar_id INTEGER NOT NULL REFERENCES lugares(id) ON DELETE CASCADE,
    PRIMARY KEY (fuente_id, lugar_id)
);

CREATE TABLE fuente_institucion (
    fuente_id INTEGER NOT NULL REFERENCES fuentes(id) ON DELETE CASCADE,
    institucion_id INTEGER NOT NULL REFERENCES instituciones(id) ON DELETE CASCADE,
    PRIMARY KEY (fuente_id, institucion_id)
);

CREATE TABLE fuente_concepto (
    fuente_id INTEGER NOT NULL REFERENCES fuentes(id) ON DELETE CASCADE,
    concepto_id INTEGER NOT NULL REFERENCES conceptos(id) ON DELETE CASCADE,
    PRIMARY KEY (fuente_id, concepto_id)
);

CREATE TABLE fuente_etiqueta (
    fuente_id INTEGER NOT NULL REFERENCES fuentes(id) ON DELETE CASCADE,
    etiqueta_id INTEGER NOT NULL REFERENCES etiquetas(id) ON DELETE CASCADE,
    PRIMARY KEY (fuente_id, etiqueta_id)
);

CREATE TABLE fuente_autor (
    fuente_id INTEGER NOT NULL REFERENCES fuentes(id) ON DELETE CASCADE,
    autor_id INTEGER NOT NULL REFERENCES autores(id) ON DELETE CASCADE,
    PRIMARY KEY (fuente_id, autor_id)
);

CREATE TABLE evento_fuente (
    evento_id INTEGER NOT NULL REFERENCES eventos(id) ON DELETE CASCADE,
    fuente_id INTEGER NOT NULL REFERENCES fuentes(id) ON DELETE CASCADE,
    PRIMARY KEY (evento_id, fuente_id)
);

CREATE TABLE evento_lugar (
    evento_id INTEGER NOT NULL REFERENCES eventos(id) ON DELETE CASCADE,
    lugar_id INTEGER NOT NULL REFERENCES lugares(id) ON DELETE CASCADE,
    PRIMARY KEY (evento_id, lugar_id)
);

CREATE TABLE evento_persona (
    evento_id INTEGER NOT NULL REFERENCES eventos(id) ON DELETE CASCADE,
    persona_id INTEGER NOT NULL REFERENCES personas(id) ON DELETE CASCADE,
    PRIMARY KEY (evento_id, persona_id)
);