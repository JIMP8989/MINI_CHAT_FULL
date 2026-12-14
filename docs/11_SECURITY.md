# Seguridad y cumplimiento | RC03
Referencia NIST SSDF 1.1: preparar, proteger, producir y responder. No certificación. Actor único propietario Windows; RBAC multiusuario no aplica. Capacidad IPC limitada, usuario normal sin admin en ejecución.
| Riesgo | Control actual | Pendiente |
|---|---|---|
| Contenido activo | textContent/CSP | pruebas E2E/Markdown |
| Runtime alterado | PE/SHA separado | autenticidad/enforcement |
| GGUF malformado | cabecera/metadata acotada | tensores/shards |
| Puerto no esperado | loopback/key/props | identidad PID |
| Hijo huérfano | kill_on_drop/cierre | Job Object |
| Agotamiento | límites/slot/contexto | presión real y tamaño previo parser |
| Pérdida de datos | SQLite y aviso | backup/restore, multiinstancia |
| Historial expuesto | datos locales | cifrado opcional, prueba red |
| Dependencias | CI lectura, no persistir credenciales | locks/pines/SBOM |
| Repo público | no pesos, chats, secretos, fuentes privadas | revisar diff y artefactos |
No publicar prompts, claves, rutas personales ni logs privados. Reasoning no persistido. Borrado SQLite no garantiza borrado forense. Sin telemetría propia, verificar tráfico de plataforma. Incidente: detener, aislar artefacto, preservar evidencia sin datos sensibles, revisar referencia y notificar propietario. No ejecutar binarios sospechosos. Licencias de GGUF por modelo; CUDA/WebView2 componentes gratuitos propietarios. No certificación ISO/privacidad ni sandbox OS.

## RC04 — controles incorporados
Job Object con asociación en creación, no asignación tardía; cierre normal verifica procesos activos. Instancia única cooperativa por datos. Verificación obligatoria SHA/PE/inventario del runtime; se exige manifiesto revisado, sin prometer autenticidad del proveedor ni sandbox frente a usuario local. Límites de respuestas antes de JSON/SSE parser; mantener puerto/key privados, no proxy/redirect. SQLite rechaza versiones futuras y sobrescritura divergente; WAL FULL no es backup ni cifrado. Restan identidad listener/PID, autenticación de release, carrera de archivos, SBOM/locks, red y crash físico.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Amenazas, activos y controles vigentes
Activos: historial, runtime, key local, disponibilidad y cadena de entrega. Fronteras DOM/IPC, Rust/loopback, motor/GGUF, SQLite, CI/proveedor.
| Riesgo | Control | Residual |
|---|---|---|
| Dependencia vulnerable | SQLite corregido, lock y cargo-deny | audit HEAD |
| Licencias | permisos delimitados y notices | revisión distribución |
| Binario alterado | atestación CPU, inventario exacto | entorno limpio |
| GGUF malformado | parser y auditor tensorial opcional | carga real |
| Texto activo | CSP y textContent | E2E |
| Huérfano/colisión | Job Object, PID y lock | crash físico |
| Pérdida datos | WAL FULL, transacciones, backup, import como copia | recuperación física |
| Privacidad | local, sin shell ni telemetría propia | tráfico y permisos SO |
Usuario local único; no RBAC empresarial, no sandbox completo ni cifrado. NIST SSDF 1.1 prácticas pertinentes: preparar, proteger, producir y responder; sin certificación. https://csrc.nist.gov/pubs/sp/800/218/final . Registrar evidencia sin secretos, evitar datos reales, conservar originales. No ignorar advisory para obtener PASS.
