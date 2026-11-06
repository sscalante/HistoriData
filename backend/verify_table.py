import sqlite3
conn = sqlite3.connect('database/historiografia.db')
cursor = conn.cursor()
cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='documento_entidad_validada'")
result = cursor.fetchone()
if result:
    print("Tabla creada exitosamente:")
    print(result[0])
else:
    print("Tabla no encontrada")
conn.close()