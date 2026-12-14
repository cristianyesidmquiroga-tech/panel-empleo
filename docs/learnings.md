# Aprendizajes

Errores que ya pasaron en este repo y cómo evitarlos. Una línea por caso, con fecha.

- 2026-12-14: en el Word, varios correos de una celda venían separados por `<w:br/>` y salían pegados → cada salto de línea y párrafo de la celda se lee como espacio.
- 2026-12-14: el modo batch de Alembic en SQLite copia y borra la tabla → las columnas nuevas se agregan con `op.add_column` directo.
- 2026-12-14: un servidor viejo de Flask sirvió la plantilla vieja con el JS nuevo y el panel quedó vacío → reiniciar el servidor después de cambiar plantillas.
