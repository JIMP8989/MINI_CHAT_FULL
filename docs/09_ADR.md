# ADR register
ADR-001 (propuesto/implementado en fuente): Rust/Tauri v2 IPC y HTML/JS/CSS local; no HTMX SSE directo ni CDN. Motivo: streaming POST no equivale a EventSource GET, y el Channel ya resuelve transporte.
ADR-002: llama-server como proceso aislable; no bindings adicionales; trade-off HTTP y ciclo de vida. Revisión obligatoria de Job Object.
ADR-003: contexto explícito, un slot, fit off, no context shift; /props confirma tamaño; preflight por plantilla/tokenizer.
ADR-004: SQLite local, sin servicios de datos ni clave de API de pago; datos no cifrados.
ADR-005: C# y Python solo herramientas; C/C++ herramienta de inspección y motor real upstream. Evitar cinco runtimes concurrentes.
ADR-006: publicación inicial como candidato sin afirmar pruebas físicas. Licencia MIT código propio; propietario aprueba aceptación final.
