-- ============================================
-- PASO 1: ENUM TYPES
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

-- Verificar que se crearon
SELECT typname FROM pg_type WHERE typname IN (
    'tipo_fuente_primaria', 'nivel_registro', 'estado_registro',
    'tipo_fragmento', 'tipo_relacion_fuente', 'tipo_participacion',
    'estado_conservacion', 'nivel_desconocido', 'precision_fecha',
    'tipo_fecha', 'origen_fecha'
);