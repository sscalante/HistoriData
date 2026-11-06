"""SQL completo para Supabase/PostgreSQL - Generado manualmente desde modelos"""

-- ============================================
-- ENUM TYPES (PostgreSQL native enums)
-- ============================================

CREATE TYPE tipo_fuente_primaria AS ENUM (
    'correspondencia', 'documento_administrativo', 'expediente_judicial',
    'prensa', 'fotografia', 'mapa', 'entrevista', 'testimonio_oral', 'otro'
);

CREATE TYPE nivel_registro AS ENUM (
    'documento_individual', 'conjunto_documental'
);

CREATE TYPE estado_registro AS ENUM (
    'borrador', 'pendiente_revision', 'revisado'
);

CREATE TYPE tipo_fragmento AS ENUM (
    'cita_textual', 'parafrasis'
);

CREATE TYPE tipo_relacion_fuente AS ENUM (
    'forma_parte_de', 'es_copia_de', 'responde_a', 'se_relaciona_con'
);

CREATE TYPE tipo_participacion AS ENUM (
    'autor', 'remitente', 'destinatario', 'persona_mencionada',
    'entidad_productora', 'entrevistador', 'entrevistado',
    'fotografo', 'persona_representada', 'otro'
);

CREATE TYPE estado_conservacion AS ENUM (
    'bueno', 'regular', 'malo', 'desconocido', 'no_aplica'
);

CREATE TYPE nivel_desconocido AS ENUM (
    'sin_completar', 'desconocido', 'no_aplica'
);

CREATE TYPE precision_fecha AS ENUM (
    'dia', 'mes', 'anio', 'intervalo', 'desconocida'
);

CREATE TYPE tipo_fecha AS ENUM (
    'exacta', 'aproximada', 'incierta'
);

CREATE TYPE origen_fecha AS ENUM (
    'explicito', 'inferido'
);

-- ============================================
-- CORE TABLES (existing models)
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

-- Documentos (existing model + fuente_primaria_id)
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

-- ============================================
-- FUENTES PRIMARIAS TABLES (NEW)
-- ============================================

-- Fuentes Primarias (with user_id for RLS)
CREATE TABLE fuentes_primarias (
    id SERIAL PRIMARY KEY,
    user_id UUID NOT NULL,
    codigo_interno VARCHAR(50) NOT NULL UNIQUE,
    tipo_fuente tipo_fuente_primaria NOT NULL,
    nivel_registro nivel_registro NOT NULL DEFAULT 'documento_individual',
    titulo_original VARCHAR(500),
    titulo_investigador VARCHAR(500),
    descripcion_breve TEXT,
    idiomas TEXT,  -- JSON array
    estado_registro estado_registro NOT NULL DEFAULT 'borrador',
    -- B. Localización
    archivo_repositorio VARCHAR(500),
    fondo VARCHAR(200),
    seccion VARCHAR(200),
    serie VARCHAR(200),
    caja VARCHAR(100),
    expediente VARCHAR(100),
    signatura VARCHAR(100),
    folios VARCHAR(100),
    url_consulta VARCHAR(500),
    fecha_consulta VARCHAR(50),
    autor_entidad_productora VARCHAR(500),
    destinatarios TEXT,
    fecha_produccion VARCHAR(100),
    lugar_produccion VARCHAR(255),
    soporte VARCHAR(100),
    extension VARCHAR(100),
    original_o_copia VARCHAR(50),
    estado_conservacion estado_conservacion,
    legibilidad TEXT,
    -- C. Contenido
    resumen TEXT,
    transcripcion TEXT,
    version_modernizada TEXT,
    fragmentos_destacados TEXT,  -- JSON array
    -- D. Análisis
    preguntas_investigacion TEXT,
    observaciones_criticas TEXT,
    interpretacion_investigador TEXT,
    limitaciones_fuente TEXT,
    relaciones_otras_fuentes TEXT,
    -- E. Adjuntos
    adjuntos TEXT,  -- JSON array
    -- Fecha con incertidumbre
    fecha_produccion_detalle TEXT,  -- JSON
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_fuentes_primarias_user_id ON fuentes_primarias(user_id);
CREATE INDEX ix_fuentes_primarias_codigo_interno ON fuentes_primarias(codigo_interno);
CREATE INDEX ix_fuentes_primarias_estado_registro ON fuentes_primarias(estado_registro);
CREATE INDEX ix_fuentes_primarias_tipo_fuente ON fuentes_primarias(tipo_fuente);

-- Fragmentos de fuente
CREATE TABLE fragmentos_fuente (
    id SERIAL PRIMARY KEY,
    fuente_primaria_id INTEGER NOT NULL REFERENCES fuentes_primarias(id) ON DELETE CASCADE,
    texto TEXT NOT NULL,
    tipo tipo_fragmento NOT NULL DEFAULT 'cita_textual',
    localizacion VARCHAR(200),
    temas TEXT,  -- JSON array
    nota_investigador TEXT,
    adjunto_id INTEGER REFERENCES documentos(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
CREATE INDEX ix_fragmentos_fuente_fuente_primaria_id ON fragmentos_fuente(fuente_primaria_id);

-- Association tables for fuentes_primarias
CREATE TABLE fuente_primaria_persona (
    fuente_primaria_id INTEGER NOT NULL REFERENCES fuentes_primarias(id) ON DELETE CASCADE,
    persona_id INTEGER NOT NULL REFERENCES personas(id) ON DELETE CASCADE,
    rol tipo_participacion NOT NULL,
    confirmacion nivel_desconocido DEFAULT 'sin_completar',
    nota_justificativa TEXT,
    PRIMARY KEY (fuente_primaria_id, persona_id)
);

CREATE TABLE fuente_primaria_lugar (
    fuente_primaria_id INTEGER NOT NULL REFERENCES fuentes_primarias(id) ON DELETE CASCADE,
    lugar_id INTEGER NOT NULL REFERENCES lugares(id) ON DELETE CASCADE,
    rol VARCHAR(100),
    confirmacion nivel_desconocido DEFAULT 'sin_completar',
    nota_justificativa TEXT,
    PRIMARY KEY (fuente_primaria_id, lugar_id)
);

CREATE TABLE fuente_primaria_institucion (
    fuente_primaria_id INTEGER NOT NULL REFERENCES fuentes_primarias(id) ON DELETE CASCADE,
    institucion_id INTEGER NOT NULL REFERENCES instituciones(id) ON DELETE CASCADE,
    rol VARCHAR(100),
    confirmacion nivel_desconocido DEFAULT 'sin_completar',
    nota_justificativa TEXT,
    PRIMARY KEY (fuente_primaria_id, institucion_id)
);

CREATE TABLE fuente_primaria_concepto (
    fuente_primaria_id INTEGER NOT NULL REFERENCES fuentes_primarias(id) ON DELETE CASCADE,
    concepto_id INTEGER NOT NULL REFERENCES conceptos(id) ON DELETE CASCADE,
    rol VARCHAR(100),
    PRIMARY KEY (fuente_primaria_id, concepto_id)
);

-- Relaciones entre fuentes primarias (autoreferencial)
CREATE TABLE fuente_primaria_relacion (
    fuente_origen_id INTEGER NOT NULL REFERENCES fuentes_primarias(id) ON DELETE CASCADE,
    fuente_destino_id INTEGER NOT NULL REFERENCES fuentes_primarias(id) ON DELETE CASCADE,
    tipo_relacion tipo_relacion_fuente NOT NULL,
    nota TEXT,
    PRIMARY KEY (fuente_origen_id, fuente_destino_id)
);
CREATE INDEX ix_fuente_primaria_relacion_origen ON fuente_primaria_relacion(fuente_origen_id);
CREATE INDEX ix_fuente_primaria_relacion_destino ON fuente_primaria_relacion(fuente_destino_id);

-- Foreign keys for documentos -> fuentes_primarias (already defined in CREATE TABLE)

-- ============================================
-- RLS POLICIES (aplicar después de crear tablas)
-- ============================================

-- Habilitar RLS en tablas principales
ALTER TABLE fuentes_primarias ENABLE ROW LEVEL SECURITY;
ALTER TABLE fragmentos_fuente ENABLE ROW LEVEL SECURITY;
ALTER TABLE documentos ENABLE ROW LEVEL SECURITY;

-- Políticas para fuentes_primarias
CREATE POLICY "own_fuentes_primarias" ON fuentes_primarias
  FOR ALL TO authenticated USING (user_id = auth.uid());

-- Políticas para fragmentos_fuente
CREATE POLICY "own_fragmentos" ON fragmentos_fuente
  FOR ALL TO authenticated USING (
    EXISTS (
      SELECT 1 FROM fuentes_primarias fp
      WHERE fp.id = fragmentos_fuente.fuente_primaria_id
      AND fp.user_id = auth.uid()
    )
  );

-- Políticas para documentos de fuentes_primarias
CREATE POLICY "own_documentos_fuente_primaria" ON documentos
  FOR ALL TO authenticated USING (
    EXISTS (
      SELECT 1 FROM fuentes_primarias fp
      WHERE fp.id = documentos.fuente_primaria_id
      AND fp.user_id = auth.uid()
    )
  );