# Reglas del proyecto

- La base real (`datos/empleo.db`) nunca se borra ni se usa para probar. Antes de cambiarla, respaldo con `sqlite3 datos/empleo.db ".backup datos/respaldo-<fecha>.db"`.
- Las pruebas usan `TEST_DATABASE_URL` y fallan si falta o si apunta a la base real.
- Las migraciones no borran tablas ni columnas con datos; `downgrade` se niega.
- El servidor solo escucha en `127.0.0.1`; las escrituras exigen JSON y origen local.
- `datos/`, `.env` y los `.docx` tienen datos personales: nunca se suben.
- Estructura según la skill `estructura-flask`: rutas → servicio → modelos.
