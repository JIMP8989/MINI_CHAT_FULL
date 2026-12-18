# 03 · PRD — Requisitos de producto

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

El usuario puede verificar una afirmación literal contra notas actuales aprobadas, ver soporte/refutación/conflicto/insuficiencia y gestionar notas. No se promete respuesta abierta verificada ni reconocimiento universal.


## MCF-MEM-004 — incremento de memoria (16/12/2026)

Los borradores GGUF no son recuerdos: máximo 30, expiración de siete días, aprobación o descarte explícitos. Revisión de dato vigente muestra comparación y permite restaurar versiones; el archivado no sustituye el borrado. Encoder opcional sujeto a calidad; cero descargas obligatorias. [Evidencia y criterios](TRACEABILITY.md#mcf-mem-004--aprobación-durable-reversión-y-evaluación-ampliada-16122026).

 


## MCF-MEM-003 — Memoria inteligente con revisión (16/12/2026)

Línea base comprobada: [9fa06c5a365b](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/9fa06c5a365b87ff83a25f8fab79e2dfef60cbc45986518d75ebda1c4c9f2e82), [Windows Candidate CI SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251878), [Dependency Audit SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251853). CI previa: Python 249 PASS/6 SKIP, JavaScript 125 PASS, Rust 89 PASS/2 ignored; inferencia real CPU, 8192, WebView2 y A/B/A. No confundir con el incremento siguiente.

Incremento IMPLEMENTED, validación CI/Windows y equipo físico pendientes. Persistencia SQLite schema 3, migración 1→2→3 y 2→3 transaccional; el ejecutable v2 debe rechazar schema 3, no abrir datos migrados con binarios antiguos. El usuario puede revisar, editar, rechazar y borrar. No se activa por defecto extracción GGUF ni recuperación densa. No hay descargas automáticas ni nuevas dependencias. 
Criterios: sólo hechos con evidencia del usuario, consentimiento explícito; revisión antigua inaccesible para recuperación, borrable; propuesta de consolidación no aplica sola; rechazo vectorial por similitud y gate MRR≥0.55, Recall≥0.75, MRR por familias ≥0.45, mínimo 8/10 rechazos negativos; mejora sobre FTS5. No certificación universal.


**MCF-MEM-002 (R05/R07/R10/R13): memoria SQLite normalizada y FTS5, 2000 notas/512 KiB, prioridad, categorías, dedup conservador, fusión explícita, sugerencias revisables, trazabilidad de usos y presupuesto real de hasta 600 tokens. No extracción LLM automática ni semántica vectorial hasta aprobación/evaluación.**


**Vigente 14/12/2026.** MINI CHAT FULL, aplicación local Windows x64 0.1.0; independiente de NEXUSAGENT. Tauri v2 y WebView2, HTML/CSS/JS, Rust, SQLite y llama.cpp. C/C++ upstream y herramienta de cabecera; Python, PowerShell, Node, C# y CMake de ingeniería.

## 1. Requisitos y criterios de salida

| ID | Prioridad | Condición de producto | Gate principal |
|---|---|---|---|
| R01 | P0 | explorar GGUF, metadata, referencia persistente y revalidación explícita | G1 |
| R02 | P0 | único motor, slot y operación; alternancia A/B/A y cierre confirmado | G5 |
| R03 | P0 | contexto real >=8192 y coherente con metadata y /props | G2 |
| R04 | P0 | SSE Unicode, Budget/Token/Reasoning/Metrics/Done e IPC exitoso | G1 |
| R05 | P0 | plantilla y tokenización reales; entrada + salida + 32 <= ventana | G2 |
| R06 | P0 | cancelar y reintentar por UUID sin guardar parcial ni duplicar | G4 |
| R07 | P0 | conversaciones Unicode, persistencia append-only, recuperación y reinicio | G4 |
| R08 | P0 | inferencia local desconectada, sin nube, ejecución de herramientas ni telemetría propia | G6 |
| R09 | P0 | CPU AVX2 independiente y perfil CUDA12/SM61 acreditado físicamente | G3 |
| R10 | P0 | teclado, foco, estados comprensibles, reflow/zoom, tema, copiado | G4 |
| R11 | P1 | RAM/commit y VRAM observada con unidades y desconocido explícito | G3 |
| R12 | P1 | inventario PE/SHA exacto y procedencia antes de ejecutar | G6 |
| R13 | P1 | buscar título/cuerpo, paginar y abrir por ID estable | G4 |
| R14 | P1 | TTFT, uso, tasa extremo a extremo y decode reportada, sin estimar tokens por caracteres | G3 |
| R15 | P1 | ZIP verificable, instalación en nueva ruta, rollback no destructivo | G6 |
| R16 | P1 | Markdown inerte, JSON v1 y copias no destructivas | G4 |
| R17 | P0 | cierre normal y abrupto, crash de motor, sin huérfanos propios | G5 |
| R18 | P0 | locks, audit, SBOM, runtime atestado y licencia revisada | G6 |
| R19 | P1 | presupuesto CPU/híbrido conservador, no reducción automática de 8K | G3 |

IDs y pesos se conservan. Estado por requisito y evidencia en requirements.json y TRACEABILITY.md. No se crean requisitos por número de checks.

## 2. Alcance y entregables

MVP local: exploración y recientes GGUF, modelo único, configuración contextual/muestreo, conversación real multivuelta, cancelación y reintento, variantes y edición en copia, historial/búsqueda, memoria personal editable y borrable independiente del GGUF, backup/restauración como nuevos registros, Markdown/JSON explícito, tema, zoom y diagnóstico. Candidato CPU portable, GPU opcional preparada separadamente. Prohibidos Electron, Docker, WSL, Ollama, PostgreSQL, APIs de pago, RAG, agentes, OCR, voz, LAN/multiusuario, fine-tuning, instalación/descarga autónoma y nube obligatoria.

## 3. NFR, métricas y restricciones

| NFR | Criterio de aceptación |
|---|---|
| Confiabilidad | terminal + IPC exitosos + confirmación SQLite; si falla, no afirmar guardado |
| Contexto | 8192 mínimo, 1 slot, 32 reserva; salida 1–4096, contexto seleccionado dentro de 8192–32768 y metadata |
| Privacidad | historial plain SQLite local; sin afirmar cifrado ni borrado forense; copy/export voluntario |
| Seguridad | capacidad IPC mínima, CSP, runtime verificado, sin shell y sin key en UI |
| Rendimiento | mínimo tres repeticiones CPU/GPU idénticas, TTFT, duración, usage, memoria y temperatura; metas a ratificar |
| UX | tareas esenciales sin asistencia, teclado y foco; WCAG 2.2 AA aplicable como objetivo, no certificación |
| Distribución | WebView2 prerrequisito; portable, no instalador silencioso; staging en nueva carpeta |

Metas históricas exploratorias (no SLA): UI+orquestador idle <=150 MiB, P95 arranque <=3 s (10 repeticiones), TTFT P50 <=5 s modelo pequeño/prompt 128 tokens. Revisarlas contra hardware real antes de fijar aceptación. No se han medido en equipo objetivo. Ningún nombre de modelo garantiza rendimiento. Diferenciar prueba CI, física y aceptación humana. Cierre sólo mediante G0–G7.


## MCF-MEM-001 — criterios de aceptación complementarios
Conserva R03/R05, R07/R10/R13/R16. Mostrar memoria personal, estado y límites; guardar/editar/pausar/eliminar/restablecer notas en almacenamiento SQLite separado. Nueva conversación, alternancia A/B/A y reapertura mantienen la misma instantánea confirmada. El borrado debe impedir nueva inserción automática sin alterar chats previos. Incluir notas activas antes de contar la plantilla real; nunca bajar contexto de 8192. Generación (temperatura, salida, Top P/K, Min P, repetición y semilla) accesible desde el encabezado. Verificar zoom nativo 200% y todos los resultados en Windows antes de aceptar. No extracción automática.

### Aceptación focal de recuperación
R05/R07/R10/R13: nota Siempre o Por coincidencia; alcance reversible, antiguo valor Siempre, búsqueda de notas, preparación desde mensaje explícito del usuario, límites en bytes y contador de notas seleccionadas. No extracción semántica, automática ni memoria infinita. R12/R15/R17: preparar sesión LAB identificada por SHA+HEAD sin cuenta específica y preservar datos, distinto de PhysicalFull.
