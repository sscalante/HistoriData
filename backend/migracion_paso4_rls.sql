-- ============================================
-- PASO 4: RLS POLICIES (ejecutar DESPUÉS de crear tablas)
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

-- Verificar políticas creadas
SELECT schemaname, tablename, policyname, permissive, roles, cmd, qual
FROM pg_policies
WHERE tablename IN ('fuentes_primarias', 'fragmentos_fuente', 'documentos')
ORDER BY tablename, policyname;