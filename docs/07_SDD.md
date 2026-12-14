# Technical/System Design | RC03
WebView2 assets → IPC Tauri → Rust main/engine → llama-server HTTP loopback autenticado → GGUF. SQLite local. gguf.rs metadata-only; resources.rs Win32 RAM; storage.rs persistencia; stream.js sincronización terminal; Python/C#/C/C++ herramientas independientes. No servidor extra ni runtimes residentes.
## Ciclo de vida
selected→validate→admit→stop→start→health→props→auth→Ready. Enviar: guardar usuario→mutex→validar→plantilla→tokenizer→Budget→SSE→Channel→Done+retorno→guardar final. Startup 180s, connect 2s, preflight 30s, inferencia 900s, espera terminal posterior al retorno 5s. Cancelación preflight y stream. Un slot, fit off, context shift off. Identidad listener y Job Object pendientes.
## Datos
chats(id TEXT PK UUID,title TEXT NOT NULL,body TEXT JSON NOT NULL,updated INTEGER NOT NULL), user_version=1. 256 mensajes/1 MiB por chat guardado, listado hasta 100. SQLite parametrizado; plaintext. Sin migración nueva; backup app cerrada, multiinstancia/esquema futuro pendientes.
## Memoria
F16 KV densa aproximada = ceil(ctx/256)*256 × capas × headsKV × (dimK+dimV) × 2. No válida para todas arquitecturas ni buffers. GPU manual; CPU baseline, CUDA 12.x sm_61, Vulkan experimental. 8K–32K UI según metadata y recursos. No extrapolación ni reducción automática. DLL/runtime separados.
## Fronteras
Sin proxy/redirect, key/puerto no frontend, sin shell. Modelos locales no son confiables por extensión. PE/SHA externo no enforcement. Job Object, logs acotados, límites parser y autenticidad pendientes. Inventario completo en ARCHITECTURE_INVENTORY.md.

## RC04 — implementación incremental
process.rs usa Job Object al crear proceso con STARTUPINFOEX/PROC_THREAD_ATTRIBUTE_JOB_LIST; RAII OwnedHandle, KILL_ON_JOB_CLOSE, espera de ActiveProcesses; sin shell ni heredar handle. Entorno reducido (ruta runtime/System32/Windows, key local). instance.rs bloquea directorio de datos con File::try_lock (Rust ≥1.89). runtime_integrity.rs verifica inventario exacto, PE AMD64, SHA-256 contra runtime-manifest.json antes de lanzar. Referencia debe ser aprobada independientemente; no autentica proveedor ni elimina carrera TOCTOU. Storage v1 permanece, WAL FULL, BEGIN IMMEDIATE, guardado idempotente y append-only, rechazo de divergencia/versión desconocida. JSON HTTP ≤4 MiB, SSE acumulado ≤8 MiB, evento ≤1 MiB, texto ≤1 MiB. GGUF añade capas/embedding/heads KV/dimensiones K/V solo de arquitectura exacta, valores ausentes desconocidos. Métricas a partir del primer texto emitido y usage.completion_tokens opcional, tasa extremo a extremo no tasa de decodificación. No introducir otro motor.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Arquitectura de reconstrucción
DOM HTML/CSS/JS → IPC Tauri v2 → main.rs → mutex/operations → engine.rs → HTTP loopback autenticado → llama-server → GGUF. SQLite v1 independiente. Runtime: Rust, WebView2, C/C++ llama.cpp; rusqlite 0.41.0 bundled, Tokio, reqwest, serde, windows-sys, sha2. Rust 1.100.1 fijado; Cargo.lock SHA b8bd805aaf355a4ac17e3296b0fe13d8252890b2f1ba25fde1ff58ab39e27bad. CPU b13171 oficial fijado; GPU CUDA12 SM61 separado.
Datos: chats(id,title,body,updated), JSON cuerpo, 256 mensajes y 1 MiB. WAL FULL y transacciones IMMEDIATE; backup online, recuperación como copia; JSON v1 portable no modifica esquema. Historial fuera de Git. Preferencias/tema localStorage. No catálogo persistente aún.
Fronteras: UI no recibe key/puerto; Job Object y listener propio, lock instancia, integridad runtime exacta; no shell, CSP. No sandbox OS completo ni cifrado. Estimación CPU/F16 sólo geometría densa soportada, RAM y commit separados; GPU manual con VRAM observada. C/C++ inspector de cabecera, C# doctor, Python QA/ZIP y PowerShell operaciones no residentes. Árbol detallado en ARCHITECTURE_INVENTORY.md. Build upstream y datos no están en Git.

## Extensión aditiva de persistencia MCF-BE-001
`model_catalog_v1` en la misma SQLite, con migración aditiva transaccional en init. Columnas id/path únicos, metadata JSON acotada, SHA-256 observado, perfil solicitado JSON, resultado de arranque y fecha. Conserva tabla chats y user_version=1 (lector histórico compatible), crea la tabla versionada independiente, no reconstruye ni elimina historiales. Upsert por ruta explícitamente seleccionada, ID estable; cambio de identidad actualiza huella histórica. Máximo 256 referencias; al no poder guardar, se informa sin invalidar la carga del motor. Copia SQLite incluye catálogo si existe; import_backup mantiene semántica de importar sólo conversaciones, no reactiva ni copia rutas de un modelo ajeno. La UI permite consultar recientes y reexplorar, sin carga automática. Falta ejecución Windows, reinicio nativo y verificación física del rollback; no afirmar compatibilidad integral por el diseño.
