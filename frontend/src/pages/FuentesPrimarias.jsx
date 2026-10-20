import { useState, useEffect, useCallback, useRef } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import {
  getEntities, createEntity, updateEntity, deleteEntity,
  uploadDocument, deleteDocumento,
} from '../api/client';
import {
  FileText, Save, CheckCircle, AlertCircle, X, Plus, Trash2,
  ChevronLeft, ChevronRight, Search, Paperclip, Calendar,
  Users, MapPin, Building2, Tag, Link2, ArrowUpRight,
  RotateCcw, Eye, Download, FileQuestion, MessageSquare,
  HelpCircle, Info, Loader2,
} from 'lucide-react';

const TIPOS_FUENTE = [
  { value: 'correspondencia', label: 'Correspondencia' },
  { value: 'documento_administrativo', label: 'Documento administrativo' },
  { value: 'expediente_judicial', label: 'Expediente judicial' },
  { value: 'prensa', label: 'Prensa' },
  { value: 'fotografia', label: 'Fotografía' },
  { value: 'mapa', label: 'Mapa' },
  { value: 'entrevista', label: 'Entrevista' },
  { value: 'testimonio_oral', label: 'Testimonio oral' },
  { value: 'otro', label: 'Otro' },
];

const NIVELES_REGISTRO = [
  { value: 'documento_individual', label: 'Documento individual' },
  { value: 'conjunto_documental', label: 'Conjunto documental' },
];

const ESTADOS_REGISTRO = [
  { value: 'borrador', label: 'Borrador', color: 'bg-slate-100 text-slate-700' },
  { value: 'pendiente_revision', label: 'Pendiente de revisión', color: 'bg-amber-100 text-amber-700' },
  { value: 'revisado', label: 'Revisado', color: 'bg-green-100 text-green-700' },
];

const TIPOS_FRAGMENTO = [
  { value: 'cita_textual', label: 'Cita textual' },
  { value: 'parafrasis', label: 'Paráfrasis' },
];

const TIPOS_RELACION = [
  { value: 'forma_parte_de', label: 'Forma parte de' },
  { value: 'es_copia_de', label: 'Es copia de' },
  { value: 'responde_a', label: 'Responde a' },
  { value: 'se_relaciona_con', label: 'Se relaciona con' },
];

const TIPOS_PARTICIPACION = [
  { value: 'autor', label: 'Autor' },
  { value: 'remitente', label: 'Remitente' },
  { value: 'destinatario', label: 'Destinatario' },
  { value: 'persona_mencionada', label: 'Persona mencionada' },
  { value: 'entidad_productora', label: 'Entidad productora' },
  { value: 'entrevistador', label: 'Entrevistador' },
  { value: 'entrevistado', label: 'Entrevistado' },
  { value: 'fotografo', label: 'Fotógrafo' },
  { value: 'persona_representada', label: 'Persona representada' },
  { value: 'otro', label: 'Otro' },
];

const ESTADOS_CONSERVACION = [
  { value: 'bueno', label: 'Bueno' },
  { value: 'regular', label: 'Regular' },
  { value: 'malo', label: 'Malo' },
  { value: 'desconocido', label: 'Desconocido' },
  { value: 'no_aplica', label: 'No aplica' },
];

const NIVELES_DESCONOCIDO = [
  { value: 'sin_completar', label: 'Sin completar' },
  { value: 'desconocido', label: 'Desconocido' },
  { value: 'no_aplica', label: 'No aplica' },
];

const PRECISION_FECHA = [
  { value: 'dia', label: 'Día' },
  { value: 'mes', label: 'Mes' },
  { value: 'anio', label: 'Año' },
  { value: 'intervalo', label: 'Intervalo' },
  { value: 'desconocida', label: 'Desconocida' },
];

const TIPOS_FECHA = [
  { value: 'exacta', label: 'Exacta' },
  { value: 'aproximada', label: 'Aproximada' },
  { value: 'incierta', label: 'Incierta' },
];

const ORIGENES_FECHA = [
  { value: 'explicito', label: 'Explícito en la fuente' },
  { value: 'inferido', label: 'Inferido' },
];

const TABS = [
  { key: 'identificacion', label: 'A. Identificación', icon: FileText },
  { key: 'localizacion', label: 'B. Localización', icon: MapPin },
  { key: 'contenido', label: 'C. Contenido', icon: FileText },
  { key: 'analisis', label: 'D. Análisis', icon: MessageSquare },
  { key: 'adjuntos', label: 'E. Adjuntos', icon: Paperclip },
];

const CAMPOS_CONDICIONALES = {
  correspondencia: ['remitente', 'destinatario', 'lugar_envio'],
  prensa: ['publicacion', 'numero', 'edicion', 'seccion', 'pagina'],
  entrevista: ['entrevistador', 'entrevistado', 'fecha_entrevista', 'duracion', 'consentimiento', 'restricciones'],
  fotografia: ['fotografo', 'fecha_captura', 'personas_representadas', 'descripcion_visual'],
  expediente_judicial: ['entidad_productora', 'asunto', 'fechas_extremas'],
};

const inputCls = 'w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-amber-400';
const labelCls = 'block text-xs text-slate-600 mb-1';
const helpCls = 'text-xs text-slate-400 mt-0.5';

export default function FuentesPrimariasPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const [fuentes, setFuentes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState(null);
  const [formDirty, setFormDirty] = useState(false);

  // Form state
  const [activeTab, setActiveTab] = useState(0);
  const [form, setForm] = useState({
    tipo_fuente: '',
    nivel_registro: 'documento_individual',
    titulo_original: '',
    titulo_investigador: '',
    descripcion_breve: '',
    idiomas: [],
    estado_registro: 'borrador',
    archivo_repositorio: '',
    fondo: '',
    seccion: '',
    serie: '',
    caja: '',
    expediente: '',
    signatura: '',
    folios: '',
    url_consulta: '',
    fecha_consulta: '',
    autor_entidad_productora: '',
    destinatarios: '',
    fecha_produccion: '',
    lugar_produccion: '',
    soporte: '',
    extension: '',
    original_o_copia: '',
    estado_conservacion: '',
    legibilidad: '',
    resumen: '',
    transcripcion: '',
    version_modernizada: '',
    fragmentos_destacados: [],
    preguntas_investigacion: '',
    observaciones_criticas: '',
    interpretacion_investigador: '',
    limitaciones_fuente: '',
    relaciones_otras_fuentes: '',
    adjuntos: [],
    fecha_produccion_detalle: null,
    participantes: [],
    fragmentos: [],
    relaciones: [],
  });

  // Search/filters
  const [search, setSearch] = useState(searchParams.get('search') || '');
  const [filterTipo, setFilterTipo] = useState(searchParams.get('tipo') || '');
  const [filterEstado, setFilterEstado] = useState(searchParams.get('estado') || '');
  const [filterFechaDesde, setFilterFechaDesde] = useState(searchParams.get('fecha_desde') || '');
  const [filterFechaHasta, setFilterFechaHasta] = useState(searchParams.get('fecha_hasta') || '');

  // Autocomplete
  const [autocompleteResults, setAutocompleteResults] = useState([]);
  const [autocompleteType, setAutocompleteType] = useState('');
  const [autocompleteTarget, setAutocompleteTarget] = useState(null);
  const [showAutocomplete, setShowAutocomplete] = useState(false);

  // Fuentes para relacionar
  const [fuentesRelacion, setFuentesRelacion] = useState([]);
  const [showFuentesRelacion, setShowFuentesRelacion] = useState(false);
  const [relacionTarget, setRelacionTarget] = useState(null);

  // Upload
  const [uploading, setUploading] = useState(false);

  // Fecha detalle modal
  const [fechaDetalleModal, setFechaDetalleModal] = useState(false);

  const fetchFuentes = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = { page, per_page: 20 };
      if (search) params.search = search;
      if (filterTipo) params.tipo = filterTipo;
      if (filterEstado) params.estado = filterEstado;
      if (filterFechaDesde) params.fecha_desde = filterFechaDesde;
      if (filterFechaHasta) params.fecha_hasta = filterFechaHasta;

      const response = await fetch(`/api/fuentes-primarias?${new URLSearchParams(params)}`);
      if (!response.ok) throw new Error('Error al cargar fuentes');
      const data = await response.json();
      setFuentes(Array.isArray(data) ? data : data.items || []);
      // TODO: handle pagination from response headers
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [page, search, filterTipo, filterEstado, filterFechaDesde, filterFechaHasta]);

  useEffect(() => { fetchFuentes(); }, [fetchFuentes]);

  const resetForm = () => {
    setEditing(null);
    setActiveTab(0);
    setForm({
      tipo_fuente: '',
      nivel_registro: 'documento_individual',
      titulo_original: '',
      titulo_investigador: '',
      descripcion_breve: '',
      idiomas: [],
      estado_registro: 'borrador',
      archivo_repositorio: '',
      fondo: '',
      seccion: '',
      serie: '',
      caja: '',
      expediente: '',
      signatura: '',
      folios: '',
      url_consulta: '',
      fecha_consulta: '',
      autor_entidad_productora: '',
      destinatarios: '',
      fecha_produccion: '',
      lugar_produccion: '',
      soporte: '',
      extension: '',
      original_o_copia: '',
      estado_conservacion: '',
      legibilidad: '',
      resumen: '',
      transcripcion: '',
      version_modernizada: '',
      fragmentos_destacados: [],
      preguntas_investigacion: '',
      observaciones_criticas: '',
      interpretacion_investigador: '',
      limitaciones_fuente: '',
      relaciones_otras_fuentes: '',
      adjuntos: [],
      fecha_produccion_detalle: null,
      participantes: [],
      fragmentos: [],
      relaciones: [],
    });
    setFormDirty(false);
  };

  const handleChange = (field, value) => {
    setForm(prev => ({ ...prev, [field]: value }));
    setFormDirty(true);
  };

  const handleArrayChange = (field, index, value) => {
    setForm(prev => {
      const arr = [...(prev[field] || [])];
      arr[index] = value;
      return { ...prev, [field]: arr };
    });
    setFormDirty(true);
  };

  const handleArrayAdd = (field, item = {}) => {
    setForm(prev => ({ ...prev, [field]: [...(prev[field] || []), item] }));
    setFormDirty(true);
  };

  const handleArrayRemove = (field, index) => {
    setForm(prev => {
      const arr = [...(prev[field] || [])];
      arr.splice(index, 1);
      return { ...prev, [field]: arr };
    });
    setFormDirty(true);
  };

  const loadForEdit = async (fuente) => {
    try {
      const response = await fetch(`/api/fuentes-primarias/${fuente.id}`);
      if (!response.ok) throw new Error('Error al cargar fuente');
      const data = await response.json();
      setEditing(data);
      setForm({
        tipo_fuente: data.tipo_fuente || '',
        nivel_registro: data.nivel_registro || 'documento_individual',
        titulo_original: data.titulo_original || '',
        titulo_investigador: data.titulo_investigador || '',
        descripcion_breve: data.descripcion_breve || '',
        idiomas: data.idiomas || [],
        estado_registro: data.estado_registro || 'borrador',
        archivo_repositorio: data.archivo_repositorio || '',
        fondo: data.fondo || '',
        seccion: data.seccion || '',
        serie: data.serie || '',
        caja: data.caja || '',
        expediente: data.expediente || '',
        signatura: data.signatura || '',
        folios: data.folios || '',
        url_consulta: data.url_consulta || '',
        fecha_consulta: data.fecha_consulta || '',
        autor_entidad_productora: data.autor_entidad_productora || '',
        destinatarios: data.destinatarios || '',
        fecha_produccion: data.fecha_produccion || '',
        lugar_produccion: data.lugar_produccion || '',
        soporte: data.soporte || '',
        extension: data.extension || '',
        original_o_copia: data.original_o_copia || '',
        estado_conservacion: data.estado_conservacion || '',
        legibilidad: data.legibilidad || '',
        resumen: data.resumen || '',
        transcripcion: data.transcripcion || '',
        version_modernizada: data.version_modernizada || '',
        fragmentos_destacados: data.fragmentos_destacados || [],
        preguntas_investigacion: data.preguntas_investigacion || '',
        observaciones_criticas: data.observaciones_criticas || '',
        interpretacion_investigador: data.interpretacion_investigador || '',
        limitaciones_fuente: data.limitaciones_fuente || '',
        relaciones_otras_fuentes: data.relaciones_otras_fuentes || '',
        adjuntos: data.adjuntos || [],
        fecha_produccion_detalle: data.fecha_produccion_detalle || null,
        participantes: data.participantes || [],
        fragmentos: data.fragmentos || [],
        relaciones: data.relaciones || [],
      });
      setActiveTab(0);
      setShowForm(true);
      setFormDirty(false);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleSave = async (finalEstado = null) => {
    const estado = finalEstado || form.estado_registro;
    const payload = { ...form, estado_registro: estado };

    // Validaciones
    if (estado === 'borrador') {
      if (!payload.titulo_original && !payload.titulo_investigador && !payload.descripcion_breve) {
        setError('Para guardar un borrador se requiere al menos un título o descripción');
        return;
      }
    }
    if (estado === 'revisado') {
      if (!payload.archivo_repositorio && !(payload.fecha_produccion_detalle && payload.fecha_produccion_detalle.expresion_original)) {
        setError('Para marcar como revisado se requiere procedencia/localización o indicación explícita de fecha desconocida');
        return;
      }
    }

    try {
      if (editing) {
        await updateEntity('fuentes-primarias', editing.id, payload);
      } else {
        await createEntity('fuentes-primarias', payload);
      }
      resetForm();
      setShowForm(false);
      fetchFuentes();
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm('¿Eliminar esta fuente primaria?')) return;
    try {
      await deleteEntity('fuentes-primarias', id);
      fetchFuentes();
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
  };

  // Autocomplete
  const handleAutocompleteSearch = async (query, type, target) => {
    if (query.length < 2) { setAutocompleteResults([]); return; }
    setAutocompleteType(type);
    setAutocompleteTarget(target);
    try {
      const response = await fetch(`/api/fuentes-primarias/buscar/entidades?q=${encodeURIComponent(query)}&tipo=${type}&limit=10`);
      const data = await response.json();
      setAutocompleteResults(data);
      setShowAutocomplete(true);
    } catch (err) { console.error(err); }
  };

  const selectAutocomplete = (item) => {
    if (autocompleteTarget && autocompleteTarget.type === 'participante') {
      const idx = autocompleteTarget.index;
      setForm(prev => {
        const arr = [...(prev.participantes || [])];
        arr[idx] = { ...arr[idx], entidad_id: item.id, entidad_tipo: autocompleteType, nombre_completo: item.nombre };
        return { ...prev, participantes: arr };
      });
    }
    setAutocompleteResults([]);
    setShowAutocomplete(false);
  };

  // Buscar fuentes para relacionar
  const handleBuscarFuentesRelacion = async (query, target) => {
    if (query.length < 2) { setFuentesRelacion([]); return; }
    setRelacionTarget(target);
    try {
      const response = await fetch(`/api/fuentes-primarias/buscar/fuentes?q=${encodeURIComponent(query)}&excluir_id=${editing?.id || 0}&limit=10`);
      const data = await response.json();
      setFuentesRelacion(data);
      setShowFuentesRelacion(true);
    } catch (err) { console.error(err); }
  };

  const selectFuenteRelacion = (fuente) => {
    if (relacionTarget) {
      handleArrayAdd('relaciones', {
        fuente_destino_id: fuente.id,
        tipo_relacion: 'se_relaciona_con',
        nota: '',
        fuente_destino_codigo: fuente.codigo,
        fuente_destino_titulo: fuente.titulo,
      });
    }
    setFuentesRelacion([]);
    setShowFuentesRelacion(false);
  };

  const handleFechaDetalle = () => {
    setFechaDetalleModal(true);
  };

  const handleCloseFechaDetalle = () => {
    setFechaDetalleModal(false);
  };

  // Adjuntos
  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file || !editing) return;
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('archivo', file);
      formData.append('descripcion', '');
      formData.append('autoria_credito', '');
      formData.append('condiciones_uso', '');
      formData.append('restricciones_acceso', '');
      const response = await fetch(`/api/fuentes-primarias/${editing.id}/adjuntos`, {
        method: 'POST',
        body: formData,
      });
      if (!response.ok) throw new Error('Error al subir archivo');
      const data = await response.json();
      setForm(prev => ({ ...prev, adjuntos: [...(prev.adjuntos || []), data] }));
      setFormDirty(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const handleDeleteAdjunto = async (docId) => {
    if (!editing) return;
    try {
      await deleteDocumento(docId);
      setForm(prev => ({ ...prev, adjuntos: (prev.adjuntos || []).filter(a => a.id !== docId) }));
      setFormDirty(true);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
  };

  const getConditionalFields = () => {
    return CAMPOS_CONDICIONALES[form.tipo_fuente] || [];
  };

  const canSaveDraft = () => {
    return form.tipo_fuente && (form.titulo_original || form.titulo_investigador || form.descripcion_breve);
  };

  const canMarkReviewed = () => {
    return canSaveDraft() && (form.archivo_repositorio || (form.fecha_produccion_detalle && form.fecha_produccion_detalle.expresion_original));
  };

  if (showForm) {
    return (
      <div className="fixed inset-0 bg-black/50 flex items-start justify-center z-50 p-4 overflow-y-auto" onClick={() => { if (formDirty && !confirm('Hay cambios sin guardar. ¿Cerrar?')) return; setShowForm(false); resetForm(); }}>
        <div className="bg-white rounded-xl shadow-xl w-full max-w-5xl max-h-[95vh] flex flex-col" onClick={e => e.stopPropagation()}>
          {/* Header */}
          <div className="flex items-center justify-between p-4 border-b border-slate-200 sticky top-0 bg-white z-10">
            <div>
              <h3 className="font-semibold text-slate-800">{editing ? 'Editar' : 'Nueva'} fuente primaria</h3>
              <p className="text-xs text-slate-500">{editing?.codigo_interno || 'Código se genera al guardar'}</p>
            </div>
            <div className="flex items-center gap-2">
              <button onClick={resetForm} className="p-1 hover:bg-slate-100 rounded" title="Cerrar"><X className="w-4 h-4" /></button>
            </div>
          </div>

          {/* Tabs */}
          <div className="flex gap-1 bg-slate-50 p-1 border-b border-slate-200 sticky top-[56px] bg-white z-10 overflow-x-auto">
            {TABS.map((tab, i) => (
              <button
                key={tab.key}
                onClick={() => setActiveTab(i)}
                className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium transition-colors whitespace-nowrap ${
                  activeTab === i ? 'bg-white text-slate-800 shadow-sm' : 'text-slate-500 hover:text-slate-700'
                }`}
              >
                <tab.icon className="w-3.5 h-3.5" />
                {tab.label}
              </button>
            ))}
          </div>

          {/* Form content */}
          <form onSubmit={e => { e.preventDefault(); handleSave(); }} className="flex-1 overflow-y-auto p-4 space-y-6">
            {activeTab === 0 && <TabIdentificacion form={form} onChange={handleChange} onArrayChange={handleArrayChange} onArrayAdd={handleArrayAdd} onArrayRemove={handleArrayRemove} handleAutocompleteSearch={handleAutocompleteSearch} autocompleteResults={autocompleteResults} showAutocomplete={showAutocomplete} selectAutocomplete={selectAutocomplete} />}
            {activeTab === 1 && <TabLocalizacion form={form} onChange={handleChange} handleFechaDetalle={handleFechaDetalle} />}
            {activeTab === 2 && <TabContenido form={form} onChange={handleChange} onArrayChange={handleArrayChange} onArrayAdd={handleArrayAdd} onArrayRemove={handleArrayRemove} handleAutocompleteSearch={handleAutocompleteSearch} autocompleteResults={autocompleteResults} showAutocomplete={showAutocomplete} selectAutocomplete={selectAutocomplete} autocompleteTarget={autocompleteTarget} />}
            {activeTab === 3 && <TabAnalisis form={form} onChange={handleChange} onArrayChange={handleArrayChange} onArrayAdd={handleArrayAdd} onArrayRemove={handleArrayRemove} handleBuscarFuentesRelacion={handleBuscarFuentesRelacion} fuentesRelacion={fuentesRelacion} showFuentesRelacion={showFuentesRelacion} selectFuenteRelacion={selectFuenteRelacion} relacionTarget={relacionTarget} />}
            {activeTab === 4 && <TabAdjuntos form={form} onChange={handleChange} editing={editing} uploading={uploading} handleUpload={handleUpload} handleDeleteAdjunto={handleDeleteAdjunto} />}

            {/* Conditional fields */}
            {getConditionalFields().length > 0 && (
              <div className="bg-amber-50 border border-amber-200 rounded-xl p-4">
                <h4 className="font-medium text-amber-800 mb-3 flex items-center gap-2"><Info className="w-4 h-4" />Campos específicos para {TIPOS_FUENTE.find(t => t.value === form.tipo_fuente)?.label}</h4>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {getConditionalFields().map(field => (
                    <div key={field}>
                      <label className={labelCls}>{field.replace(/_/g, ' ')}</label>
                      <input value={form[field] || ''} onChange={e => handleChange(field, e.target.value)} className={inputCls} placeholder={`Campo específico para ${TIPOS_FUENTE.find(t => t.value === form.tipo_fuente)?.label}`} />
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Actions */}
            <div className="flex flex-wrap items-center justify-between gap-3 pt-4 border-t border-slate-200 sticky bottom-0 bg-white">
              <div className="flex items-center gap-3">
                {formDirty && <span className="text-xs text-amber-600 flex items-center gap-1"><AlertCircle className="w-3 h-3" />Cambios sin guardar</span>}
              </div>
              <div className="flex gap-2">
                <button type="button" onClick={() => { if (formDirty && !confirm('Hay cambios sin guardar. ¿Cancelar?')) return; setShowForm(false); resetForm(); }} className="px-4 py-2 border border-slate-200 rounded-lg text-sm text-slate-600 hover:bg-slate-50">Cancelar</button>
                <button type="submit" disabled={!canSaveDraft()} className="px-4 py-2 bg-slate-900 hover:bg-slate-700 text-white rounded-lg text-sm disabled:opacity-50">Guardar borrador</button>
                {canMarkReviewed() && <button type="button" onClick={() => handleSave('revisado')} className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg text-sm flex items-center gap-1"><CheckCircle className="w-4 h-4" />Marcar como revisado</button>}
                {(editing && form.estado_registro === 'revisado') && <button type="button" onClick={() => handleSave('pendiente_revision')} className="px-4 py-2 bg-amber-600 hover:bg-amber-700 text-white rounded-lg text-sm">Marcar pendiente revisión</button>}
              </div>
            </div>
</form>
        {fechaDetalleModal && form.fecha_produccion_detalle && (
          <FechaDetalleModal
            fecha={form.fecha_produccion_detalle}
            onChange={handleChange}
            onClose={handleCloseFechaDetalle}
          />
        )}
      </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 flex items-center gap-2"><FileText className="w-6 h-6 text-amber-600" />Fuentes Primarias</h2>
          <p className="text-slate-500 mt-1">Registro y sistematización manual de fuentes primarias de investigación histórica</p>
        </div>
        <button onClick={() => { resetForm(); setShowForm(true); }} className="flex items-center gap-2 px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white rounded-xl text-sm font-medium"><Plus className="w-4 h-4" />Nueva fuente</button>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl border border-slate-200 p-4">
        <div className="flex flex-wrap items-center gap-3">
          <div className="relative flex-1 min-w-[250px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input value={search} onChange={e => { setSearch(e.target.value); setPage(1); }} placeholder="Buscar por código, título, descripción..." className="pl-9 pr-3 py-2 border border-slate-200 rounded-lg text-sm w-full focus:outline-none focus:ring-2 focus:ring-amber-400" />
          </div>
          <select value={filterTipo} onChange={e => { setFilterTipo(e.target.value); setPage(1); }} className="px-3 py-2 border border-slate-200 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-400">
            <option value="">Todos los tipos</option>
            {TIPOS_FUENTE.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
          </select>
          <select value={filterEstado} onChange={e => { setFilterEstado(e.target.value); setPage(1); }} className="px-3 py-2 border border-slate-200 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-400">
            <option value="">Todos los estados</option>
            {ESTADOS_REGISTRO.map(e => <option key={e.value} value={e.value}>{e.label}</option>)}
          </select>
          <input type="date" value={filterFechaDesde} onChange={e => { setFilterFechaDesde(e.target.value); setPage(1); }} className="px-3 py-2 border border-slate-200 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-400" placeholder="Fecha desde" />
          <input type="date" value={filterFechaHasta} onChange={e => { setFilterFechaHasta(e.target.value); setPage(1); }} className="px-3 py-2 border border-slate-200 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-amber-400" placeholder="Fecha hasta" />
          <button onClick={fetchFuentes} disabled={loading} className="px-4 py-2 bg-amber-500 hover:bg-amber-600 text-white rounded-xl text-sm font-medium transition-colors disabled:opacity-50">
            {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : 'Filtrar'}
          </button>
        </div>
      </div>

      {error && <div className="p-3 rounded-xl bg-red-50 text-red-600 border border-red-200 text-sm flex items-center gap-2"><AlertCircle className="w-4 h-4" />{error}<button onClick={() => setError(null)} className="ml-auto text-sm hover:underline">Cerrar</button></div>}

      {/* List */}
      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        {loading ? (
          <div className="p-12 text-center text-slate-500"><Loader2 className="w-8 h-8 mx-auto mb-2 animate-spin text-slate-400" />Cargando...</div>
        ) : fuentes.length === 0 ? (
          <div className="text-center py-12 text-slate-400"><FileText className="w-10 h-10 mx-auto mb-2 text-slate-300" /><p>No hay fuentes primarias registradas</p><p className="text-xs mt-1">Haz clic en "Nueva fuente" para comenzar</p></div>
        ) : (
          <>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-slate-50 border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Código</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Títulos</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Tipo</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Estado</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Fecha producción</th>
                    <th className="px-4 py-3 text-left font-medium text-slate-500">Actualizado</th>
                    <th className="px-4 py-3 text-right font-medium text-slate-500">Acciones</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {fuentes.map((f) => (
                    <tr key={f.id} className="hover:bg-slate-50 transition-colors">
                      <td className="px-4 py-3 font-mono text-slate-700">{f.codigo_interno}</td>
                      <td className="px-4 py-3">
                        <p className="font-medium text-slate-800 truncate max-w-xs">{f.titulo_investigador || f.titulo_original || '—'}</p>
                        {f.titulo_original && f.titulo_investigador && f.titulo_original !== f.titulo_investigador && <p className="text-xs text-slate-400 truncate max-w-xs">Orig: {f.titulo_original}</p>}
                      </td>
                      <td className="px-4 py-3"><span className="px-2 py-0.5 bg-slate-100 text-slate-600 rounded text-xs">{TIPOS_FUENTE.find(t => t.value === f.tipo_fuente)?.label || f.tipo_fuente}</span></td>
                      <td className="px-4 py-3"><span className={`px-2 py-0.5 rounded-full text-xs font-medium ${ESTADOS_REGISTRO.find(e => e.value === f.estado_registro)?.color || 'bg-slate-100 text-slate-600'}`}>{ESTADOS_REGISTRO.find(e => e.value === f.estado_registro)?.label || f.estado_registro}</span></td>
                      <td className="px-4 py-3 text-slate-500 text-xs">{f.fecha_produccion || '—'}</td>
                      <td className="px-4 py-3 text-slate-400 text-xs">{f.updated_at ? new Date(f.updated_at).toLocaleDateString() : '-'}</td>
                      <td className="px-4 py-3 text-right">
                        <button onClick={() => loadForEdit(f)} className="p-1.5 text-amber-500 hover:text-amber-600 hover:bg-amber-50 rounded-lg transition-colors" title="Editar"><FileText className="w-4 h-4" /></button>
                        <button onClick={() => handleDelete(f.id)} className="p-1.5 text-red-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors ml-1" title="Eliminar"><Trash2 className="w-4 h-4" /></button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="px-4 py-2 bg-slate-50 text-xs text-slate-400 border-t border-slate-200 flex items-center justify-between">
              <span>{fuentes.length} fuente{fuentes.length !== 1 ? 's' : ''} en esta página</span>
              <div className="flex gap-2">
                <button disabled={page <= 1} onClick={() => setPage(p => p - 1)} className="px-3 py-1.5 text-sm border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-30">Anterior</button>
                <span className="px-2 text-sm text-slate-500">Página {page}</span>
                <button disabled={fuentes.length < 20} onClick={() => setPage(p => p + 1)} className="px-3 py-1.5 text-sm border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-30">Siguiente</button>
              </div>
            </div>
          </>
        )}
      </div>

      {/* Autocomplete dropdown */}
      {showAutocomplete && autocompleteResults.length > 0 && (
        <div className="fixed z-50 bg-white border border-slate-200 rounded-lg shadow-lg max-h-60 overflow-auto">
          {autocompleteResults.map(item => (
            <button key={item.id} onClick={() => selectAutocomplete(item)} className="w-full px-3 py-2 text-left hover:bg-slate-100 text-sm border-b border-slate-100 last:border-0">
              {item.nombre_completo || item.nombre}
            </button>
          ))}
        </div>
      )}

      {/* Fuentes para relacionar dropdown */}
      {showFuentesRelacion && fuentesRelacion.length > 0 && (
        <div className="fixed z-50 bg-white border border-slate-200 rounded-lg shadow-lg max-h-60 overflow-auto">
          {fuentesRelacion.map(f => (
            <button key={f.id} onClick={() => selectFuenteRelacion(f)} className="w-full px-3 py-2 text-left hover:bg-slate-100 text-sm border-b border-slate-100 last:border-0">
              <span className="font-medium">{f.codigo}</span> - {f.titulo}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

function TabIdentificacion({ form, onChange, onArrayChange, onArrayAdd, onArrayRemove, handleAutocompleteSearch, autocompleteResults, showAutocomplete, selectAutocomplete }) {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label className={labelCls}>Tipo de fuente <span className="text-red-500">*</span></label>
          <select value={form.tipo_fuente} onChange={e => onChange('tipo_fuente', e.target.value)} className={inputCls}>
            <option value="">Seleccionar tipo...</option>
            {TIPOS_FUENTE.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
          </select>
          <p className={helpCls}>Clasificación general de la fuente</p>
        </div>
        <div>
          <label className={labelCls}>Nivel del registro</label>
          <select value={form.nivel_registro} onChange={e => onChange('nivel_registro', e.target.value)} className={inputCls}>
            {NIVELES_REGISTRO.map(n => <option key={n.value} value={n.value}>{n.label}</option>)}
          </select>
        </div>
      </div>

      <div>
        <label className={labelCls}>Título original <span className="text-red-500">*</span></label>
        <input value={form.titulo_original} onChange={e => onChange('titulo_original', e.target.value)} className={inputCls} placeholder="Título tal como aparece en la fuente" />
        <p className={helpCls}>Título que figura en el documento original</p>
      </div>

      <div>
        <label className={labelCls}>Título asignado por el investigador</label>
        <input value={form.titulo_investigador} onChange={e => onChange('titulo_investigador', e.target.value)} className={inputCls} placeholder="Título descriptivo para identificación interna" />
        <p className={helpCls}>Título alternativo para facilitar la localización en la investigación</p>
      </div>

      <div>
        <label className={labelCls}>Descripción breve <span className="text-red-500">*</span></label>
        <textarea value={form.descripcion_breve} onChange={e => onChange('descripcion_breve', e.target.value)} rows={3} className={inputCls} placeholder="Resumen identificatorio de la fuente" />
        <p className={helpCls}>Descripción que permita identificar la fuente sin leer el contenido completo</p>
      </div>

      <div>
        <label className={labelCls}>Idioma(s)</label>
        <div className="flex flex-wrap gap-2">
          {form.idiomas.map((idioma, i) => (
            <span key={i} className="flex items-center gap-1 px-2 py-1 bg-slate-100 rounded-lg text-sm">
              {idioma}
              <button type="button" onClick={() => onArrayRemove('idiomas', i)} className="text-slate-400 hover:text-red-500"><X className="w-3 h-3" /></button>
            </span>
          ))}
          <input type="text" placeholder="Agregar idioma..." onKeyDown={e => { if (e.key === 'Enter' && e.target.value.trim()) { onArrayAdd('idiomas', e.target.value.trim()); e.target.value = ''; }} } className="px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-amber-400" />
        </div>
      </div>

      <div>
        <label className={labelCls}>Estado del registro</label>
        <div className="flex flex-wrap gap-2">
          {ESTADOS_REGISTRO.map(e => (
            <label key={e.value} className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm border-2 cursor-pointer transition-colors ${form.estado_registro === e.value ? 'border-amber-500 bg-amber-50' : 'border-slate-200 hover:border-amber-300'}`}>
              <input type="radio" name="estado_registro" value={e.value} checked={form.estado_registro === e.value} onChange={e => onChange('estado_registro', e.target.value)} className="sr-only" />
              <span className={`px-2 py-0.5 rounded text-xs font-medium ${e.color}`}>{e.label}</span>
            </label>
          ))}
        </div>
      </div>
    </div>
  );
}

function TabLocalizacion({ form, onChange }) {
  return (
    <div className="space-y-6">
      <h4 className="font-medium text-slate-700 border-b border-slate-200 pb-2">Archivo / Repositorio</h4>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div><label className={labelCls}>Archivo, repositorio o institución</label><input value={form.archivo_repositorio} onChange={e => onChange('archivo_repositorio', e.target.value)} className={inputCls} placeholder="Ej: Archivo General de Indias" /></div>
        <div><label className={labelCls}>Fondo</label><input value={form.fondo} onChange={e => onChange('fondo', e.target.value)} className={inputCls} /></div>
        <div><label className={labelCls}>Sección</label><input value={form.seccion} onChange={e => onChange('seccion', e.target.value)} className={inputCls} /></div>
        <div><label className={labelCls}>Serie</label><input value={form.serie} onChange={e => onChange('serie', e.target.value)} className={inputCls} /></div>
        <div><label className={labelCls}>Caja</label><input value={form.caja} onChange={e => onChange('caja', e.target.value)} className={inputCls} /></div>
        <div><label className={labelCls}>Expediente</label><input value={form.expediente} onChange={e => onChange('expediente', e.target.value)} className={inputCls} /></div>
        <div><label className={labelCls}>Signatura</label><input value={form.signatura} onChange={e => onChange('signatura', e.target.value)} className={inputCls} /></div>
        <div><label className={labelCls}>Folios / Páginas</label><input value={form.folios} onChange={e => onChange('folios', e.target.value)} className={inputCls} placeholder="Ej: fol. 12r-15v" /></div>
      </div>

      <h4 className="font-medium text-slate-700 border-b border-slate-200 pb-2 mt-6">Acceso y consulta</h4>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div><label className={labelCls}>URL de consulta</label><input type="url" value={form.url_consulta} onChange={e => onChange('url_consulta', e.target.value)} className={inputCls} placeholder="https://..." /></div>
        <div><label className={labelCls}>Fecha de consulta</label><input type="date" value={form.fecha_consulta} onChange={e => onChange('fecha_consulta', e.target.value)} className={inputCls} /></div>
      </div>

      <h4 className="font-medium text-slate-700 border-b border-slate-200 pb-2 mt-6">Producción</h4>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="sm:col-span-2"><label className={labelCls}>Autor o entidad productora</label><input value={form.autor_entidad_productora} onChange={e => onChange('autor_entidad_productora', e.target.value)} className={inputCls} placeholder="Persona o institución que produjo la fuente" /></div>
        <div className="sm:col-span-2"><label className={labelCls}>Destinatarios</label><textarea value={form.destinatarios} onChange={e => onChange('destinatarios', e.target.value)} rows={2} className={inputCls} placeholder="Persona(s) o institución(es) destinatarias" /></div>
        <div>
          <label className={labelCls}>Fecha de producción</label>
          <div className="relative">
            <Calendar className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input type="text" value={form.fecha_produccion} onChange={e => onChange('fecha_produccion', e.target.value)} className="pl-9 pr-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-amber-400" placeholder="Ej: 15 de marzo de 1810" />
          </div>
          <button type="button" onClick={() => handleFechaDetalle()} className="mt-1 text-xs text-amber-600 hover:underline">Detalle de fecha con incertidumbre</button>
        </div>
        <div><label className={labelCls}>Lugar de producción</label><input value={form.lugar_produccion} onChange={e => onChange('lugar_produccion', e.target.value)} className={inputCls} /></div>
      </div>

      <h4 className="font-medium text-slate-700 border-b border-slate-200 pb-2 mt-6">Características físicas</h4>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div><label className={labelCls}>Soporte</label><input value={form.soporte} onChange={e => onChange('soporte', e.target.value)} className={inputCls} placeholder="Papel, pergamino, digital..." /></div>
        <div><label className={labelCls}>Extensión</label><input value={form.extension} onChange={e => onChange('extension', e.target.value)} className={inputCls} placeholder="Nº folios, dimensiones..." /></div>
        <div><label className={labelCls}>Original / Copia</label><select value={form.original_o_copia} onChange={e => onChange('original_o_copia', e.target.value)} className={inputCls}><option value="">—</option><option value="original">Original</option><option value="copia">Copia</option><option value="transcripcion">Transcripción</option></select></div>
        <div><label className={labelCls}>Estado de conservación</label><select value={form.estado_conservacion} onChange={e => onChange('estado_conservacion', e.target.value)} className={inputCls}><option value="">—</option>{ESTADOS_CONSERVACION.map(e => <option key={e.value} value={e.value}>{e.label}</option>)}</select></div>
      </div>
      <div><label className={labelCls}>Legibilidad</label><textarea value={form.legibilidad} onChange={e => onChange('legibilidad', e.target.value)} rows={2} className={inputCls} placeholder="Observaciones sobre legibilidad, daños, manchas, etc." /></div>
    </div>
  );
}

function TabContenido({ form, onChange, onArrayChange, onArrayAdd, onArrayRemove, handleAutocompleteSearch, autocompleteResults, showAutocomplete, selectAutocomplete, autocompleteTarget }) {
  return (
    <div className="space-y-6">
      <div><label className={labelCls}>Resumen</label><textarea value={form.resumen} onChange={e => onChange('resumen', e.target.value)} rows={4} className={inputCls} placeholder="Síntesis del contenido de la fuente" /></div>
      <div><label className={labelCls}>Transcripción</label><textarea value={form.transcripcion} onChange={e => onChange('transcripcion', e.target.value)} rows={8} className={inputCls + ' font-mono text-xs'} placeholder="Transcripción completa o parcial..." /></div>
      <div><label className={labelCls}>Versión modernizada (opcional)</label><textarea value={form.version_modernizada} onChange={e => onChange('version_modernizada', e.target.value)} rows={6} className={inputCls} placeholder="Versión con ortografía/gramática actualizada para lectura" /></div>

      <div>
        <label className={labelCls}>Fragmentos destacados</label>
        <div className="space-y-2">
          {form.fragmentos_destacados.map((frag, i) => (
            <div key={i} className="flex gap-2">
              <textarea value={frag} onChange={e => onArrayChange('fragmentos_destacados', i, e.target.value)} rows={2} className={inputCls + ' flex-1'} placeholder="Fragmento destacado..." />
              <button type="button" onClick={() => onArrayRemove('fragmentos_destacados', i)} className="p-2 text-red-400 hover:bg-red-50 rounded-lg"><Trash2 className="w-4 h-4" /></button>
            </div>
          ))}
          <button type="button" onClick={() => onArrayAdd('fragmentos_destacados', '')} className="text-sm text-amber-600 hover:underline flex items-center gap-1"><Plus className="w-4 h-4" />Añadir fragmento</button>
        </div>
      </div>

      <div>
        <h4 className="font-medium text-slate-700 mb-3">Personas, lugares, instituciones y temas mencionados</h4>
        <ParticipantesList
          participantes={form.participantes}
          onChange={onArrayChange}
          onAdd={onArrayAdd}
          onRemove={onArrayRemove}
          handleAutocompleteSearch={handleAutocompleteSearch}
          autocompleteResults={autocompleteResults}
          showAutocomplete={showAutocomplete}
          selectAutocomplete={selectAutocomplete}
          autocompleteTarget={autocompleteTarget}
        />
      </div>

      <div>
        <h4 className="font-medium text-slate-700 mb-3">Fragmentos / Citas</h4>
        <FragmentosList
          fragmentos={form.fragmentos}
          onChange={onArrayChange}
          onAdd={onArrayAdd}
          onRemove={onArrayRemove}
        />
      </div>
    </div>
  );
}

function TabAnalisis({ form, onChange, onArrayChange, onArrayAdd, onArrayRemove, handleBuscarFuentesRelacion, fuentesRelacion, showFuentesRelacion, selectFuenteRelacion, relacionTarget }) {
  return (
    <div className="space-y-6">
      <div><label className={labelCls}>Preguntas de investigación relacionadas</label><textarea value={form.preguntas_investigacion} onChange={e => onChange('preguntas_investigacion', e.target.value)} rows={3} className={inputCls} placeholder="¿Qué preguntas de investigación ayuda a responder esta fuente?" /></div>
      <div><label className={labelCls}>Observaciones críticas</label><textarea value={form.observaciones_criticas} onChange={e => onChange('observaciones_criticas', e.target.value)} rows={3} className={inputCls} placeholder="Problemas de fiabilidad, sesgos, lagunas..." /></div>
      <div><label className={labelCls}>Interpretación del investigador</label><textarea value={form.interpretacion_investigador} onChange={e => onChange('interpretacion_investigador', e.target.value)} rows={4} className={inputCls} placeholder="Lectura e interpretación personal del contenido" /></div>
      <div><label className={labelCls}>Limitaciones de la fuente</label><textarea value={form.limitaciones_fuente} onChange={e => onChange('limitaciones_fuente', e.target.value)} rows={3} className={inputCls} placeholder="Qué NO nos dice la fuente, qué es ambiguo..." /></div>
      <div><label className={labelCls}>Relaciones con otras fuentes (texto libre)</label><textarea value={form.relaciones_otras_fuentes} onChange={e => onChange('relaciones_otras_fuentes', e.target.value)} rows={3} className={inputCls} placeholder="Referencias a otras fuentes no formalizadas en la pestaña de relaciones" /></div>

      <div>
        <h4 className="font-medium text-slate-700 mb-3">Relaciones formales con otras fuentes primarias</h4>
        <RelacionesList
          relaciones={form.relaciones}
          onChange={onArrayChange}
          onAdd={onArrayAdd}
          onRemove={onArrayRemove}
          handleBuscarFuentesRelacion={handleBuscarFuentesRelacion}
          fuentesRelacion={fuentesRelacion}
          showFuentesRelacion={showFuentesRelacion}
          selectFuenteRelacion={selectFuenteRelacion}
          relacionTarget={relacionTarget}
        />
      </div>
    </div>
  );
}

function TabAdjuntos({ form, onChange, editing, uploading, handleUpload, handleDeleteAdjunto }) {
  return (
    <div className="space-y-6">
      <div>
        <label className={labelCls}>Subir adjunto</label>
        <div className="border-2 border-dashed border-slate-300 rounded-xl p-6 text-center hover:border-amber-400 transition-colors">
          <input type="file" id="adjunto-upload" onChange={handleUpload} className="hidden" accept=".pdf,.jpg,.jpeg,.png,.tiff,.tif,.mp3,.wav,.mp4,.doc,.docx,.txt" />
          <label htmlFor="adjunto-upload" className="cursor-pointer">
            <FileQuestion className="w-10 h-10 text-slate-300 mx-auto mb-2" />
            <p className="text-slate-600">Haz clic o arrastra un archivo (PDF, imagen, audio, video, documento)</p>
            <p className="text-xs text-slate-400 mt-1">Máx. 50MB</p>
          </label>
        </div>
      </div>

      {form.adjuntos.length > 0 && (
        <div>
          <h4 className="font-medium text-slate-700 mb-3">Adjuntos ({form.adjuntos.length})</h4>
          <div className="space-y-2">
            {form.adjuntos.map((adj, i) => (
              <div key={adj.id || i} className="flex items-center gap-3 p-3 bg-slate-50 rounded-lg border border-slate-100">
                <div className="w-10 h-10 rounded-lg bg-amber-100 text-amber-600 flex items-center justify-center shrink-0">
                  <FileText className="w-5 h-5" />
                </div>
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-slate-800 truncate">{adj.nombre_archivo}</p>
                  <p className="text-xs text-slate-400">{adj.formato?.toUpperCase()} · {adj.tamano_bytes ? (adj.tamano_bytes / 1024).toFixed(1) + ' KB' : ''}</p>
                  {adj.descripcion && <p className="text-xs text-slate-500 mt-0.5">{adj.descripcion}</p>}
                </div>
                <div className="flex items-center gap-1 shrink-0">
                  {adj.preview_url && <a href={adj.preview_url} target="_blank" rel="noopener noreferrer" className="p-1.5 text-slate-400 hover:text-amber-600" title="Ver"><Eye className="w-4 h-4" /></a>}
                  <a href={`/api/documentos/${adj.id}`} className="p-1.5 text-slate-400 hover:text-amber-600" title="Descargar"><Download className="w-4 h-4" /></a>
                  <button onClick={() => handleDeleteAdjunto(adj.id)} className="p-1.5 text-red-400 hover:text-red-600" title="Eliminar"><Trash2 className="w-4 h-4" /></button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function ParticipantesList({ participantes, onChange, onAdd, onRemove, handleAutocompleteSearch, autocompleteResults, showAutocomplete, selectAutocomplete, autocompleteTarget }) {
  return (
    <div className="space-y-3">
      {participantes.map((p, i) => (
        <div key={i} className="flex flex-wrap items-center gap-2 bg-slate-50 rounded-lg p-3 border border-slate-100 relative">
          <select value={p.entidad_tipo} onChange={e => onChange('participantes', i, { ...p, entidad_tipo: e.target.value })} className="px-2 py-1.5 border border-slate-200 rounded text-sm bg-white">
            <option value="persona">Persona</option>
            <option value="lugar">Lugar</option>
            <option value="institucion">Institución</option>
            <option value="concepto">Tema/Concepto</option>
          </select>
          <div className="relative flex-1 min-w-[150px]">
            <input
              type="text"
              value={p.nombre_completo || ''}
              onChange={e => {
                const val = e.target.value;
                onChange('participantes', i, { ...p, nombre_completo: val });
                handleAutocompleteSearch(val, p.entidad_tipo, { type: 'participante', index: i });
              }}
              onFocus={e => {
                const val = e.target.value;
                handleAutocompleteSearch(val, p.entidad_tipo, { type: 'participante', index: i });
              }}
              className="w-full px-2 py-1.5 border border-slate-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-amber-400 pr-8"
              placeholder="Buscar o escribir nombre..."
              autoComplete="off"
            />
            {showAutocomplete && autocompleteTarget?.type === 'participante' && autocompleteTarget?.index === i && autocompleteResults.length > 0 && (
              <div className="absolute z-50 top-full left-0 right-0 mt-1 bg-white border border-slate-200 rounded-lg shadow-lg max-h-48 overflow-auto">
                {autocompleteResults.map(item => (
                  <button key={item.id} onClick={() => selectAutocomplete(item)} className="w-full px-3 py-2 text-left hover:bg-slate-100 text-sm border-b border-slate-100 last:border-0">
                    {item.nombre_completo || item.nombre}
                  </button>
                ))}
              </div>
            )}
          </div>
          <select value={p.rol} onChange={e => onChange('participantes', i, { ...p, rol: e.target.value })} className="px-2 py-1.5 border border-slate-200 rounded text-sm bg-white min-w-[140px]">
            {TIPOS_PARTICIPACION.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
          </select>
          <select value={p.confirmacion} onChange={e => onChange('participantes', i, { ...p, confirmacion: e.target.value })} className="px-2 py-1.5 border border-slate-200 rounded text-sm bg-white min-w-[130px]">
            {NIVELES_DESCONOCIDO.map(n => <option key={n.value} value={n.value}>{n.label}</option>)}
          </select>
          <input type="text" value={p.nota_justificativa || ''} onChange={e => onChange('participantes', i, { ...p, nota_justificativa: e.target.value })} placeholder="Nota justificativa" className="flex-1 min-w-[120px] px-2 py-1.5 border border-slate-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-amber-400" />
          <button onClick={() => onRemove('participantes', i)} className="p-1.5 text-red-400 hover:bg-red-50 rounded"><Trash2 className="w-4 h-4" /></button>
        </div>
      ))}
      <button type="button" onClick={() => onAdd('participantes', { entidad_tipo: 'persona', rol: 'persona_mencionada', confirmacion: 'sin_completar' })} className="text-sm text-amber-600 hover:underline flex items-center gap-1"><Plus className="w-4 h-4" />Añadir participante</button>
    </div>
  );
}

function FragmentosList({ fragmentos, onChange, onAdd, onRemove }) {
  return (
    <div className="space-y-3">
      {fragmentos.map((f, i) => (
        <div key={i} className="bg-slate-50 rounded-lg p-3 border border-slate-100">
          <div className="flex gap-2 mb-2">
            <select value={f.tipo} onChange={e => onChange('fragmentos', i, { ...f, tipo: e.target.value })} className="px-2 py-1.5 border border-slate-200 rounded text-sm bg-white">
              {TIPOS_FRAGMENTO.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
            </select>
            <input type="text" value={f.localizacion || ''} onChange={e => onChange('fragmentos', i, { ...f, localizacion: e.target.value })} placeholder="Folio, página, marca temporal..." className="px-2 py-1.5 border border-slate-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-amber-400" />
          </div>
          <textarea value={f.texto} onChange={e => onChange('fragmentos', i, { ...f, texto: e.target.value })} rows={2} className={inputCls + ' font-mono text-xs'} placeholder="Texto del fragmento..." />
          <div className="flex gap-2 mt-2">
            <input type="text" value={(f.temas || []).join(', ')} onChange={e => onChange('fragmentos', i, { ...f, temas: e.target.value.split(',').map(s => s.trim()).filter(Boolean) })} placeholder="Temas (separados por comas)" className="flex-1 px-2 py-1.5 border border-slate-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-amber-400" />
            <input type="text" value={f.nota_investigador || ''} onChange={e => onChange('fragmentos', i, { ...f, nota_investigador: e.target.value })} placeholder="Nota del investigador" className="flex-1 px-2 py-1.5 border border-slate-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-amber-400" />
            <button onClick={() => onRemove('fragmentos', i)} className="p-1.5 text-red-400 hover:bg-red-50 rounded"><Trash2 className="w-4 h-4" /></button>
          </div>
        </div>
      ))}
      <button type="button" onClick={() => onAdd('fragmentos', { tipo: 'cita_textual', localizacion: '', texto: '', temas: [], nota_investigador: '', adjunto_id: null })} className="text-sm text-amber-600 hover:underline flex items-center gap-1"><Plus className="w-4 h-4" />Añadir fragmento</button>
    </div>
  );
}

function RelacionesList({ relaciones, onChange, onAdd, onRemove, handleBuscarFuentesRelacion, fuentesRelacion, showFuentesRelacion, selectFuenteRelacion, relacionTarget }) {
  return (
    <div className="space-y-3">
      {relaciones.map((r, i) => (
        <div key={i} className="flex flex-wrap items-center gap-2 bg-slate-50 rounded-lg p-3 border border-slate-100 relative">
          <div className="relative flex-1 min-w-[200px]">
            <input
              type="text"
              value={r.fuente_destino_titulo || ''}
              onChange={e => {
                const val = e.target.value;
                onChange('relaciones', i, { ...r, fuente_destino_titulo: val });
                handleBuscarFuentesRelacion(val, i);
              }}
              onFocus={e => {
                const val = e.target.value;
                handleBuscarFuentesRelacion(val, i);
              }}
              className="w-full px-2 py-1.5 border border-slate-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-amber-400 pr-8"
              placeholder="Buscar fuente destino (código o título)..."
              autoComplete="off"
            />
            {showFuentesRelacion && relacionTarget === i && fuentesRelacion.length > 0 && (
              <div className="absolute z-50 top-full left-0 right-0 mt-1 bg-white border border-slate-200 rounded-lg shadow-lg max-h-48 overflow-auto">
                {fuentesRelacion.map(f => (
                  <button key={f.id} onClick={() => selectFuenteRelacion(f)} className="w-full px-3 py-2 text-left hover:bg-slate-100 text-sm border-b border-slate-100 last:border-0">
                    <span className="font-medium">{f.codigo}</span> - {f.titulo}
                  </button>
                ))}
              </div>
            )}
          </div>
          {r.fuente_destino_codigo && <span className="px-2 py-0.5 bg-amber-100 text-amber-700 rounded text-xs font-mono">{r.fuente_destino_codigo}</span>}
          <select value={r.tipo_relacion} onChange={e => onChange('relaciones', i, { ...r, tipo_relacion: e.target.value })} className="px-2 py-1.5 border border-slate-200 rounded text-sm bg-white min-w-[150px]">
            {TIPOS_RELACION.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
          </select>
          <input type="text" value={r.nota || ''} onChange={e => onChange('relaciones', i, { ...r, nota: e.target.value })} placeholder="Nota sobre la relación" className="flex-1 min-w-[120px] px-2 py-1.5 border border-slate-200 rounded text-sm focus:outline-none focus:ring-2 focus:ring-amber-400" />
          <button onClick={() => onRemove('relaciones', i)} className="p-1.5 text-red-400 hover:bg-red-50 rounded"><Trash2 className="w-4 h-4" /></button>
        </div>
      ))}
      <button type="button" onClick={() => onAdd('relaciones', { tipo_relacion: 'se_relaciona_con' })} className="text-sm text-amber-600 hover:underline flex items-center gap-1"><Plus className="w-4 h-4" />Añadir relación</button>
    </div>
  );
}

function FechaDetalleModal({ fecha, onChange, onClose }) {
  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-xl shadow-xl w-full max-w-lg">
        <div className="flex items-center justify-between p-4 border-b border-slate-200">
          <h3 className="font-semibold text-slate-800">Detalle de fecha con incertidumbre</h3>
          <button onClick={onClose} className="p-1 hover:bg-slate-100 rounded"><X className="w-4 h-4" /></button>
        </div>
        <div className="p-4 space-y-4 max-h-[70vh] overflow-auto">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div className="sm:col-span-2"><label className={labelCls}>Expresión original <span className="text-red-500">*</span></label><input value={fecha.expresion_original || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, expresion_original: e.target.value })} className={inputCls} placeholder="Ej: hacia 1850, mediados del siglo XVI" /></div>
            <div><label className={labelCls}>Año inicio</label><input type="number" value={fecha.anio_inicio || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, anio_inicio: e.target.value ? parseInt(e.target.value) : null })} className={inputCls} placeholder="1850" /></div>
            <div><label className={labelCls}>Mes inicio</label><input type="number" min="1" max="12" value={fecha.mes_inicio || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, mes_inicio: e.target.value ? parseInt(e.target.value) : null })} className={inputCls} placeholder="1-12" /></div>
            <div><label className={labelCls}>Día inicio</label><input type="number" min="1" max="31" value={fecha.dia_inicio || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, dia_inicio: e.target.value ? parseInt(e.target.value) : null })} className={inputCls} placeholder="1-31" /></div>
            <div><label className={labelCls}>Año fin</label><input type="number" value={fecha.anio_fin || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, anio_fin: e.target.value ? parseInt(e.target.value) : null })} className={inputCls} placeholder="1855" /></div>
            <div><label className={labelCls}>Mes fin</label><input type="number" min="1" max="12" value={fecha.mes_fin || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, mes_fin: e.target.value ? parseInt(e.target.value) : null })} className={inputCls} placeholder="1-12" /></div>
            <div><label className={labelCls}>Día fin</label><input type="number" min="1" max="31" value={fecha.dia_fin || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, dia_fin: e.target.value ? parseInt(e.target.value) : null })} className={inputCls} placeholder="1-31" /></div>
            <div><label className={labelCls}>Precisión</label><select value={fecha.precision || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, precision: e.target.value })} className={inputCls}><option value="">—</option>{PRECISION_FECHA.map(p => <option key={p.value} value={p.value}>{p.label}</option>)}</select></div>
            <div><label className={labelCls}>Calificación</label><select value={fecha.tipo_fecha || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, tipo_fecha: e.target.value })} className={inputCls}><option value="">—</option>{TIPOS_FECHA.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}</select></div>
            <div><label className={labelCls}>Procedencia</label><select value={fecha.origen || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, origen: e.target.value })} className={inputCls}><option value="">—</option>{ORIGENES_FECHA.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}</select></div>
          </div>
          <div><label className={labelCls}>Nota justificativa</label><textarea value={fecha.nota_justificativa || ''} onChange={e => onChange('fecha_produccion_detalle', { ...fecha, nota_justificativa: e.target.value })} rows={2} className={inputCls} placeholder="Justificación de la datación, fuentes consultadas..." /></div>
        </div>
        <div className="p-4 border-t border-slate-200 flex justify-end gap-2">
          <button onClick={onClose} className="px-4 py-2 border border-slate-200 rounded-lg text-sm text-slate-600 hover:bg-slate-50">Cerrar</button>
          <button onClick={() => { onChange('fecha_produccion_detalle', null); onClose(); }} className="px-4 py-2 text-red-600 hover:bg-red-50 rounded-lg text-sm">Eliminar detalle</button>
        </div>
      </div>
    </div>
  );
}