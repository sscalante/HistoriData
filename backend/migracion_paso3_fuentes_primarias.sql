-- ============================================
-- PASO 3: FUENTES PRIMARIAS (NUEVAS)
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
-- ALTER TABLE documentos ADD CONSTRAINT fk_documentos_fuente_primaria
-- FOREIGN KEY (fuente_primaria_id) REFERENCES fuentes_primarias(id) ON DELETE SET NULL;