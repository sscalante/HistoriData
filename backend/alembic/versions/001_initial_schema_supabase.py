"""Initial schema for Supabase/PostgreSQL with fuentes_primarias and auth integration

Revision ID: 001
Revises: 
Create Date: 2026-10-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all tables for Supabase/PostgreSQL."""

    # ============================================
    # ENUM TYPES (PostgreSQL native enums)
    # ============================================
    op.execute("""
        CREATE TYPE tipo_fuente_primaria AS ENUM (
            'correspondencia', 'documento_administrativo', 'expediente_judicial',
            'prensa', 'fotografia', 'mapa', 'entrevista', 'testimonio_oral', 'otro'
        );
    """)
    op.execute("""
        CREATE TYPE nivel_registro AS ENUM (
            'documento_individual', 'conjunto_documental'
        );
    """)
    op.execute("""
        CREATE TYPE estado_registro AS ENUM (
            'borrador', 'pendiente_revision', 'revisado'
        );
    """)
    op.execute("""
        CREATE TYPE tipo_fragmento AS ENUM (
            'cita_textual', 'parafrasis'
        );
    """)
    op.execute("""
        CREATE TYPE tipo_relacion_fuente AS ENUM (
            'forma_parte_de', 'es_copia_de', 'responde_a', 'se_relaciona_con'
        );
    """)
    op.execute("""
        CREATE TYPE tipo_participacion AS ENUM (
            'autor', 'remitente', 'destinatario', 'persona_mencionada',
            'entidad_productora', 'entrevistador', 'entrevistado',
            'fotografo', 'persona_representada', 'otro'
        );
    """)
    op.execute("""
        CREATE TYPE estado_conservacion AS ENUM (
            'bueno', 'regular', 'malo', 'desconocido', 'no_aplica'
        );
    """)
    op.execute("""
        CREATE TYPE nivel_desconocido AS ENUM (
            'sin_completar', 'desconocido', 'no_aplica'
        );
    """)
    op.execute("""
        CREATE TYPE precision_fecha AS ENUM (
            'dia', 'mes', 'anio', 'intervalo', 'desconocida'
        );
    """)
    op.execute("""
        CREATE TYPE tipo_fecha AS ENUM (
            'exacta', 'aproximada', 'incierta'
        );
    """)
    op.execute("""
        CREATE TYPE origen_fecha AS ENUM (
            'explicito', 'inferido'
        );
    """)

    # ============================================
    # CORE TABLES (existing models)
    # ============================================

    # Personas
    op.create_table(
        'personas',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nombre', sa.String(255), nullable=False),
        sa.Column('apellido', sa.String(255), nullable=True),
        sa.Column('alias', sa.String(255), nullable=True),
        sa.Column('fecha_nacimiento', sa.String(50), nullable=True),
        sa.Column('fecha_muerte', sa.String(50), nullable=True),
        sa.Column('nacionalidad', sa.String(100), nullable=True),
        sa.Column('biografia', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_personas_nombre', 'personas', ['nombre'])

    # Lugares
    op.create_table(
        'lugares',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nombre', sa.String(255), nullable=False),
        sa.Column('tipo', sa.String(100), nullable=True),
        sa.Column('pais', sa.String(100), nullable=True),
        sa.Column('region', sa.String(100), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_lugares_nombre', 'lugares', ['nombre'])

    # Instituciones
    op.create_table(
        'instituciones',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nombre', sa.String(255), nullable=False),
        sa.Column('tipo', sa.String(100), nullable=True),
        sa.Column('pais', sa.String(100), nullable=True),
        sa.Column('fecha_fundacion', sa.String(50), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_instituciones_nombre', 'instituciones', ['nombre'])

    # Conceptos
    op.create_table(
        'conceptos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('termino', sa.String(255), nullable=False),
        sa.Column('ambito', sa.String(100), nullable=True),
        sa.Column('definicion', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_conceptos_termino', 'conceptos', ['termino'])

    # Eventos
    op.create_table(
        'eventos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('titulo', sa.String(255), nullable=False),
        sa.Column('fecha_inicio', sa.String(50), nullable=True),
        sa.Column('fecha_fin', sa.String(50), nullable=True),
        sa.Column('tipo', sa.String(100), nullable=True),
        sa.Column('descripcion', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_eventos_titulo', 'eventos', ['titulo'])

    # Cargos
    op.create_table(
        'cargos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nombre', sa.String(255), nullable=False),
        sa.Column('tipo', sa.String(100), nullable=True),
        sa.Column('periodo', sa.String(100), nullable=True),
        sa.Column('descripcion', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Fechas
    op.create_table(
        'fechas',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('texto', sa.String(255), nullable=False),
        sa.Column('fecha_inicio', sa.String(50), nullable=True),
        sa.Column('fecha_fin', sa.String(50), nullable=True),
        sa.Column('tipo', sa.String(100), nullable=True),
        sa.Column('contexto', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Autores
    op.create_table(
        'autores',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nombre', sa.String(255), nullable=False),
        sa.Column('apellido', sa.String(255), nullable=True),
        sa.Column('fecha_nacimiento', sa.String(50), nullable=True),
        sa.Column('fecha_muerte', sa.String(50), nullable=True),
        sa.Column('nacionalidad', sa.String(100), nullable=True),
        sa.Column('biografia', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Citas
    op.create_table(
        'citas',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('texto', sa.Text(), nullable=False),
        sa.Column('fuente_id', sa.Integer(), nullable=True),
        sa.Column('pagina', sa.String(50), nullable=True),
        sa.Column('contexto', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Etiquetas
    op.create_table(
        'etiquetas',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nombre', sa.String(100), nullable=False),
        sa.Column('color', sa.String(20), nullable=True),
        sa.Column('descripcion', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Relaciones
    op.create_table(
        'relaciones',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('tipo_a', sa.String(50), nullable=False),
        sa.Column('id_a', sa.Integer(), nullable=False),
        sa.Column('tipo_b', sa.String(50), nullable=False),
        sa.Column('id_b', sa.Integer(), nullable=False),
        sa.Column('tipo_relacion', sa.String(50), nullable=False),
        sa.Column('peso', sa.Integer(), nullable=False, default=1),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Notas
    op.create_table(
        'notas',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('texto', sa.Text(), nullable=False),
        sa.Column('tipo', sa.String(50), nullable=True),
        sa.Column('fuente_id', sa.Integer(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Proyectos
    op.create_table(
        'proyectos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nombre', sa.String(255), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=True),  # UUID from Supabase Auth
        sa.Column('tema', sa.String(255), nullable=True),
        sa.Column('descripcion', sa.Text(), nullable=True),
        sa.Column('fecha_inicio', sa.String(50), nullable=True),
        sa.Column('fecha_fin', sa.String(50), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Fuentes (existing model)
    op.create_table(
        'fuentes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('titulo', sa.String(255), nullable=False),
        sa.Column('subtitulo', sa.String(255), nullable=True),
        sa.Column('autor', sa.String(255), nullable=True),
        sa.Column('tipo', sa.String(100), nullable=True),
        sa.Column('fecha', sa.String(50), nullable=True),
        sa.Column('periodo', sa.String(100), nullable=True),
        sa.Column('idioma', sa.String(50), nullable=True),
        sa.Column('editorial', sa.String(255), nullable=True),
        sa.Column('volumen', sa.String(100), nullable=True),
        sa.Column('paginas', sa.String(100), nullable=True),
        sa.Column('resumen', sa.Text(), nullable=True),
        sa.Column('contenido', sa.Text(), nullable=True),
        sa.Column('observaciones', sa.Text(), nullable=True),
        sa.Column('notas', sa.Text(), nullable=True),
        sa.Column('archivo', sa.String(255), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # Documentos (existing model + fuente_primaria_id)
    op.create_table(
        'documentos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nombre', sa.String(255), nullable=False),
        sa.Column('ruta_archivo', sa.String(500), nullable=True),
        sa.Column('contenido_texto', sa.Text(), nullable=False, default=''),
        sa.Column('contenido_markdown', sa.Text(), nullable=True),
        sa.Column('tablas_json', sa.Text(), nullable=True),
        sa.Column('procesado', sa.Boolean(), nullable=False, default=False),
        sa.Column('fecha_procesamiento', sa.DateTime(), nullable=True),
        sa.Column('proyecto_id', sa.Integer(), nullable=True),
        sa.Column('fuente_id', sa.Integer(), nullable=True),
        sa.Column('fuente_primaria_id', sa.Integer(), nullable=True),
        sa.Column('user_id', sa.String(36), nullable=True),  # UUID from Supabase Auth
        sa.Column('hash_sha256', sa.String(64), nullable=True),
        sa.Column('tamano_bytes', sa.Integer(), nullable=True),
        sa.Column('formato', sa.String(20), nullable=True),
        sa.Column('paginas', sa.Integer(), nullable=True),
        sa.Column('requiere_ocr', sa.Boolean(), nullable=False, default=False),
        sa.Column('ocr_aplicado', sa.Boolean(), nullable=False, default=False),
        sa.Column('metodo_extraccion', sa.String(50), nullable=True),
        sa.Column('confianza_extraccion', sa.String(50), nullable=True),
        sa.Column('tiempo_procesamiento_ms', sa.Integer(), nullable=True),
        sa.Column('num_entidades', sa.Integer(), nullable=True),
        sa.Column('signatura', sa.String(100), nullable=True),
        sa.Column('fondo', sa.String(200), nullable=True),
        sa.Column('coleccion', sa.String(200), nullable=True),
        sa.Column('serie', sa.String(200), nullable=True),
        sa.Column('legajo', sa.String(100), nullable=True),
        sa.Column('expediente', sa.String(100), nullable=True),
        sa.Column('folio_inicio', sa.String(50), nullable=True),
        sa.Column('folio_fin', sa.String(50), nullable=True),
        sa.Column('repositorio', sa.String(255), nullable=True),
        sa.Column('fecha_documento', sa.String(100), nullable=True),
        sa.Column('lugar_expedicion', sa.String(255), nullable=True),
        sa.Column('tipo_documental', sa.String(100), nullable=True),
        sa.Column('idioma', sa.String(50), nullable=True),
        sa.Column('soporte', sa.String(100), nullable=True),
        sa.Column('creado', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['proyecto_id'], ['proyectos.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['fuente_id'], ['fuentes.id'], ondelete='SET NULL')
    )
    op.create_index('ix_documentos_hash_sha256', 'documentos', ['hash_sha256'])
    op.create_index('ix_documentos_fuente_primaria_id', 'documentos', ['fuente_primaria_id'])

    # Entidades extraídas
    op.create_table(
        'entidades_extraidas',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('documento_id', sa.Integer(), nullable=True),
        sa.Column('tipo', sa.String(50), nullable=False),
        sa.Column('texto', sa.String(500), nullable=False),
        sa.Column('confianza', sa.Float(), nullable=False, default=0.0),
        sa.Column('contexto', sa.Text(), nullable=True),
        sa.Column('normalizado', sa.String(500), nullable=True),
        sa.Column('frecuencia', sa.Integer(), nullable=False, default=1),
        sa.Column('estrategias', sa.Text(), nullable=True),
        sa.Column('metadata_json', sa.Text(), nullable=True),
        sa.Column('segmento', sa.String(255), nullable=True),
        sa.Column('entidad_curada_tipo', sa.String(50), nullable=True),
        sa.Column('entidad_curada_id', sa.Integer(), nullable=True),
        sa.Column('creado', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['documento_id'], ['documentos.id'], ondelete='SET NULL')
    )
    op.create_index('ix_entidades_extraidas_tipo', 'entidades_extraidas', ['tipo'])
    op.create_index('ix_entidades_extraidas_documento_id', 'entidades_extraidas', ['documento_id'])

    # Association tables (existing)
    op.create_table(
        'fuente_persona',
        sa.Column('fuente_id', sa.Integer(), nullable=False),
        sa.Column('persona_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['fuente_id'], ['fuentes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['persona_id'], ['personas.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_id', 'persona_id')
    )

    op.create_table(
        'fuente_lugar',
        sa.Column('fuente_id', sa.Integer(), nullable=False),
        sa.Column('lugar_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['fuente_id'], ['fuentes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['lugar_id'], ['lugares.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_id', 'lugar_id')
    )

    op.create_table(
        'fuente_institucion',
        sa.Column('fuente_id', sa.Integer(), nullable=False),
        sa.Column('institucion_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['fuente_id'], ['fuentes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['institucion_id'], ['instituciones.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_id', 'institucion_id')
    )

    op.create_table(
        'fuente_concepto',
        sa.Column('fuente_id', sa.Integer(), nullable=False),
        sa.Column('concepto_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['fuente_id'], ['fuentes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['concepto_id'], ['conceptos.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_id', 'concepto_id')
    )

    op.create_table(
        'fuente_etiqueta',
        sa.Column('fuente_id', sa.Integer(), nullable=False),
        sa.Column('etiqueta_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['fuente_id'], ['fuentes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['etiqueta_id'], ['etiquetas.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_id', 'etiqueta_id')
    )

    op.create_table(
        'fuente_autor',
        sa.Column('fuente_id', sa.Integer(), nullable=False),
        sa.Column('autor_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['fuente_id'], ['fuentes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['autor_id'], ['autores.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_id', 'autor_id')
    )

    op.create_table(
        'evento_fuente',
        sa.Column('evento_id', sa.Integer(), nullable=False),
        sa.Column('fuente_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['evento_id'], ['eventos.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['fuente_id'], ['fuentes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('evento_id', 'fuente_id')
    )

    op.create_table(
        'evento_lugar',
        sa.Column('evento_id', sa.Integer(), nullable=False),
        sa.Column('lugar_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['evento_id'], ['eventos.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['lugar_id'], ['lugares.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('evento_id', 'lugar_id')
    )

    op.create_table(
        'evento_persona',
        sa.Column('evento_id', sa.Integer(), nullable=False),
        sa.Column('persona_id', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['evento_id'], ['eventos.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['persona_id'], ['personas.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('evento_id', 'persona_id')
    )

    # ============================================
    # FUENTES PRIMARIAS TABLES (NEW)
    # ============================================

    # Fuentes Primarias (with user_id for RLS)
    op.create_table(
        'fuentes_primarias',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),  # UUID from Supabase Auth
        sa.Column('codigo_interno', sa.String(50), nullable=False),
        sa.Column('tipo_fuente', postgresql.ENUM(
            'correspondencia', 'documento_administrativo', 'expediente_judicial',
            'prensa', 'fotografia', 'mapa', 'entrevista', 'testimonio_oral', 'otro',
            name='tipo_fuente_primaria', create_type=False
        ), nullable=False),
        sa.Column('nivel_registro', postgresql.ENUM(
            'documento_individual', 'conjunto_documental',
            name='nivel_registro', create_type=False
        ), nullable=False, default='documento_individual'),
        sa.Column('titulo_original', sa.String(500), nullable=True),
        sa.Column('titulo_investigador', sa.String(500), nullable=True),
        sa.Column('descripcion_breve', sa.Text(), nullable=True),
        sa.Column('idiomas', sa.Text(), nullable=True),  # JSON array
        sa.Column('estado_registro', postgresql.ENUM(
            'borrador', 'pendiente_revision', 'revisado',
            name='estado_registro', create_type=False
        ), nullable=False, default='borrador'),
        # B. Localización
        sa.Column('archivo_repositorio', sa.String(500), nullable=True),
        sa.Column('fondo', sa.String(200), nullable=True),
        sa.Column('seccion', sa.String(200), nullable=True),
        sa.Column('serie', sa.String(200), nullable=True),
        sa.Column('caja', sa.String(100), nullable=True),
        sa.Column('expediente', sa.String(100), nullable=True),
        sa.Column('signatura', sa.String(100), nullable=True),
        sa.Column('folios', sa.String(100), nullable=True),
        sa.Column('url_consulta', sa.String(500), nullable=True),
        sa.Column('fecha_consulta', sa.String(50), nullable=True),
        sa.Column('autor_entidad_productora', sa.String(500), nullable=True),
        sa.Column('destinatarios', sa.Text(), nullable=True),
        sa.Column('fecha_produccion', sa.String(100), nullable=True),
        sa.Column('lugar_produccion', sa.String(255), nullable=True),
        sa.Column('soporte', sa.String(100), nullable=True),
        sa.Column('extension', sa.String(100), nullable=True),
        sa.Column('original_o_copia', sa.String(50), nullable=True),
        sa.Column('estado_conservacion', postgresql.ENUM(
            'bueno', 'regular', 'malo', 'desconocido', 'no_aplica',
            name='estado_conservacion', create_type=False
        ), nullable=True),
        sa.Column('legibilidad', sa.Text(), nullable=True),
        # C. Contenido
        sa.Column('resumen', sa.Text(), nullable=True),
        sa.Column('transcripcion', sa.Text(), nullable=True),
        sa.Column('version_modernizada', sa.Text(), nullable=True),
        sa.Column('fragmentos_destacados', sa.Text(), nullable=True),  # JSON array
        # D. Análisis
        sa.Column('preguntas_investigacion', sa.Text(), nullable=True),
        sa.Column('observaciones_criticas', sa.Text(), nullable=True),
        sa.Column('interpretacion_investigador', sa.Text(), nullable=True),
        sa.Column('limitaciones_fuente', sa.Text(), nullable=True),
        sa.Column('relaciones_otras_fuentes', sa.Text(), nullable=True),
        # E. Adjuntos
        sa.Column('adjuntos', sa.Text(), nullable=True),  # JSON array
        # Fecha con incertidumbre
        sa.Column('fecha_produccion_detalle', sa.Text(), nullable=True),  # JSON
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('codigo_interno')
    )
    op.create_index('ix_fuentes_primarias_user_id', 'fuentes_primarias', ['user_id'])
    op.create_index('ix_fuentes_primarias_codigo_interno', 'fuentes_primarias', ['codigo_interno'])
    op.create_index('ix_fuentes_primarias_estado_registro', 'fuentes_primarias', ['estado_registro'])
    op.create_index('ix_fuentes_primarias_tipo_fuente', 'fuentes_primarias', ['tipo_fuente'])

    # Fragmentos de fuente
    op.create_table(
        'fragmentos_fuente',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('fuente_primaria_id', sa.Integer(), nullable=False),
        sa.Column('texto', sa.Text(), nullable=False),
        sa.Column('tipo', postgresql.ENUM(
            'cita_textual', 'parafrasis',
            name='tipo_fragmento', create_type=False
        ), nullable=False, default='cita_textual'),
        sa.Column('localizacion', sa.String(200), nullable=True),
        sa.Column('temas', sa.Text(), nullable=True),  # JSON array
        sa.Column('nota_investigador', sa.Text(), nullable=True),
        sa.Column('adjunto_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['fuente_primaria_id'], ['fuentes_primarias.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['adjunto_id'], ['documentos.id'], ondelete='SET NULL')
    )
    op.create_index('ix_fragmentos_fuente_fuente_primaria_id', 'fragmentos_fuente', ['fuente_primaria_id'])

    # Association tables for fuentes_primarias
    op.create_table(
        'fuente_primaria_persona',
        sa.Column('fuente_primaria_id', sa.Integer(), nullable=False),
        sa.Column('persona_id', sa.Integer(), nullable=False),
        sa.Column('rol', postgresql.ENUM(
            'autor', 'remitente', 'destinatario', 'persona_mencionada',
            'entidad_productora', 'entrevistador', 'entrevistado',
            'fotografo', 'persona_representada', 'otro',
            name='tipo_participacion', create_type=False
        ), nullable=False),
        sa.Column('confirmacion', postgresql.ENUM(
            'sin_completar', 'desconocido', 'no_aplica',
            name='nivel_desconocido', create_type=False
        ), nullable=True, default='sin_completar'),
        sa.Column('nota_justificativa', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['fuente_primaria_id'], ['fuentes_primarias.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['persona_id'], ['personas.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_primaria_id', 'persona_id')
    )

    op.create_table(
        'fuente_primaria_lugar',
        sa.Column('fuente_primaria_id', sa.Integer(), nullable=False),
        sa.Column('lugar_id', sa.Integer(), nullable=False),
        sa.Column('rol', sa.String(100), nullable=True),
        sa.Column('confirmacion', postgresql.ENUM(
            'sin_completar', 'desconocido', 'no_aplica',
            name='nivel_desconocido', create_type=False
        ), nullable=True, default='sin_completar'),
        sa.Column('nota_justificativa', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['fuente_primaria_id'], ['fuentes_primarias.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['lugar_id'], ['lugares.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_primaria_id', 'lugar_id')
    )

    op.create_table(
        'fuente_primaria_institucion',
        sa.Column('fuente_primaria_id', sa.Integer(), nullable=False),
        sa.Column('institucion_id', sa.Integer(), nullable=False),
        sa.Column('rol', sa.String(100), nullable=True),
        sa.Column('confirmacion', postgresql.ENUM(
            'sin_completar', 'desconocido', 'no_aplica',
            name='nivel_desconocido', create_type=False
        ), nullable=True, default='sin_completar'),
        sa.Column('nota_justificativa', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['fuente_primaria_id'], ['fuentes_primarias.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['institucion_id'], ['instituciones.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_primaria_id', 'institucion_id')
    )

    op.create_table(
        'fuente_primaria_concepto',
        sa.Column('fuente_primaria_id', sa.Integer(), nullable=False),
        sa.Column('concepto_id', sa.Integer(), nullable=False),
        sa.Column('rol', sa.String(100), nullable=True),
        sa.ForeignKeyConstraint(['fuente_primaria_id'], ['fuentes_primarias.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['concepto_id'], ['conceptos.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_primaria_id', 'concepto_id')
    )

    # Relaciones entre fuentes primarias (autoreferencial)
    op.create_table(
        'fuente_primaria_relacion',
        sa.Column('fuente_origen_id', sa.Integer(), nullable=False),
        sa.Column('fuente_destino_id', sa.Integer(), nullable=False),
        sa.Column('tipo_relacion', postgresql.ENUM(
            'forma_parte_de', 'es_copia_de', 'responde_a', 'se_relaciona_con',
            name='tipo_relacion_fuente', create_type=False
        ), nullable=False),
        sa.Column('nota', sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(['fuente_origen_id'], ['fuentes_primarias.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['fuente_destino_id'], ['fuentes_primarias.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('fuente_origen_id', 'fuente_destino_id')
    )
    op.create_index('ix_fuente_primaria_relacion_origen', 'fuente_primaria_relacion', ['fuente_origen_id'])
    op.create_index('ix_fuente_primaria_relacion_destino', 'fuente_primaria_relacion', ['fuente_destino_id'])

    # Foreign keys for documentos -> fuentes_primarias
    op.create_foreign_key(
        'fk_documentos_fuente_primaria',
        'documentos', 'fuentes_primarias',
        ['fuente_primaria_id'], ['id'],
        ondelete='SET NULL'
    )

    # ============================================
    # RLS POLICIES (multi-tenant isolation via Supabase Auth)
    # ============================================
    op.execute("ALTER TABLE fuentes_primarias ENABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE fragmentos_fuente ENABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE documentos ENABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE proyectos ENABLE ROW LEVEL SECURITY;")
    op.execute("ALTER TABLE entidades_extraidas ENABLE ROW LEVEL SECURITY;")

    op.execute("""
        CREATE POLICY "own_fuentes_primarias" ON fuentes_primarias
          FOR ALL TO authenticated USING (user_id = auth.uid());
    """)
    op.execute("""
        CREATE POLICY "own_fragmentos" ON fragmentos_fuente
          FOR ALL TO authenticated USING (
            EXISTS (
              SELECT 1 FROM fuentes_primarias fp
              WHERE fp.id = fragmentos_fuente.fuente_primaria_id
                AND fp.user_id = auth.uid()
            )
          );
    """)
    op.execute("""
        CREATE POLICY "own_documentos_fuente_primaria" ON documentos
          FOR ALL TO authenticated USING (
            EXISTS (
              SELECT 1 FROM fuentes_primarias fp
              WHERE fp.id = documentos.fuente_primaria_id
                AND fp.user_id = auth.uid()
            )
          );
    """)
    op.execute("""
        CREATE POLICY "own_proyectos" ON proyectos
          FOR ALL TO authenticated USING (user_id = auth.uid());
    """)
    op.execute("""
        CREATE POLICY "own_entidades_extraidas" ON entidades_extraidas
          FOR ALL TO authenticated USING (
            EXISTS (
              SELECT 1 FROM documentos d
              WHERE d.id = entidades_extraidas.documento_id
                AND d.user_id = auth.uid()
            )
          );
    """)


def downgrade() -> None:
    """Drop all tables."""

    # Drop in reverse order (respecting foreign keys)
    op.drop_table('fuente_primaria_relacion')
    op.drop_table('fuente_primaria_concepto')
    op.drop_table('fuente_primaria_institucion')
    op.drop_table('fuente_primaria_lugar')
    op.drop_table('fuente_primaria_persona')
    op.drop_table('fragmentos_fuente')
    op.drop_table('fuentes_primarias')

    # Drop enums
    op.execute("DROP TYPE IF EXISTS tipo_relacion_fuente;")
    op.execute("DROP TYPE IF EXISTS tipo_participacion;")
    op.execute("DROP TYPE IF EXISTS estado_conservacion;")
    op.execute("DROP TYPE IF EXISTS nivel_desconocido;")
    op.execute("DROP TYPE IF EXISTS precision_fecha;")
    op.execute("DROP TYPE IF EXISTS tipo_fecha;")
    op.execute("DROP TYPE IF EXISTS origen_fecha;")
    op.execute("DROP TYPE IF EXISTS tipo_fragmento;")
    op.execute("DROP TYPE IF EXISTS estado_registro;")
    op.execute("DROP TYPE IF EXISTS nivel_registro;")
    op.execute("DROP TYPE IF EXISTS tipo_fuente_primaria;")

    # Drop association tables
    op.drop_table('fuente_primaria_concepto')
    op.drop_table('fuente_primaria_institucion')
    op.drop_table('fuente_primaria_lugar')
    op.drop_table('fuente_primaria_persona')
    op.drop_table('fragmentos_fuente')
    op.drop_table('fuentes_primarias')

    # Drop existing tables (reverse order)
    op.drop_table('evento_persona')
    op.drop_table('evento_lugar')
    op.drop_table('evento_fuente')
    op.drop_table('fuente_autor')
    op.drop_table('fuente_etiqueta')
    op.drop_table('fuente_concepto')
    op.drop_table('fuente_institucion')
    op.drop_table('fuente_lugar')
    op.drop_table('fuente_persona')
    op.drop_table('entidades_extraidas')
    op.drop_table('documentos')
    op.drop_table('fuentes')
    op.drop_table('proyectos')
    op.drop_table('notas')
    op.drop_table('relaciones')
    op.drop_table('etiquetas')
    op.drop_table('citas')
    op.drop_table('autores')
    op.drop_table('fechas')
    op.drop_table('cargos')
    op.drop_table('proyectos')
    op.drop_table('eventos')
    op.drop_table('conceptos')
    op.drop_table('instituciones')
    op.drop_table('lugares')
    op.drop_table('personas')