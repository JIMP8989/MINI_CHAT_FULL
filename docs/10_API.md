# 10 · Especificación API/IPC y contratos de datos

## FUSION-002 · Ordenación documental local

IPC rank_sources recibe folder, query, documents y operationId. Requiere una carpeta de disco con los dos GGUF identificados en source_ranking.rs. El usuario solicita la operación sin chat ni encoder residentes. Admite de dos a cuatro textos de hasta 2048 bytes por texto y una consulta de hasta 256 bytes. Cada modelo se verifica por tamaño y SHA-256 bajo reserva de lectura. El supervisor inicia y detiene cada proceso CPU por separado. La cancelación usa el identificador de la operación.

La respuesta es una permutación de índices de base cero. La interfaz rechaza omisiones, duplicados y posiciones inválidas. Solo reordena los textos seleccionados y vuelve a aplicar el presupuesto de vista previa. La operación no escribe en SQLite, no activa E5 y no decide si una afirmación está respaldada.

### MEM-009: contrato de memoria
- `memory_semantic_start` acredita canónico + v1/v2/v3 para activación ordinaria. `gate`: totales positivos/negativos, falsos rechazos y falsos admitidos. Sólo LAB fijado obtiene `rankings`, `diagnostics`, `prefix_contract` y `prospective_v3`; contrafactuales sin floor y k adaptativo nunca entran al prompt. Los scores son de fixtures sintéticos, no del historial del propietario. Fallo de calidad mantiene FTS5.
- `memory_extract` analiza declaraciones independientes delimitadas, aun junto a pregunta/saludo/estado efímero inequívocos. Límite tres hechos, privacidad del turno completo, sin reescribir evidencia ni fallback si se extrajo sólo un segmento. No inserta recuerdos aprobados.
- `memory_review` conserva diagnóstico crudo; en producto las clasificaciones de duplicado no idéntico sostenidas únicamente por GGUF se degradan a `uncertain`. No aplica cambios.

## MCF-MEM-004 — incremento de memoria (16/12/2026)

Snapshot añade candidates opcional; memory_extract devuelve candidates y stats (model_facts, accepted, rejected, fallback). Las nuevas operaciones IPC se documentan en la tabla vigente. No confundir borradores persistentes con recuerdos activos. [Evidencia y criterios](TRACEABILITY.md#mcf-mem-004--aprobación-durable-reversión-y-evaluación-ampliada-16122026).

 


**Actualización INT-003 (15/12/2026):** sin cambio de API. Al rechazo de save_chat el frontend puede intentar get_chat con el UUID de la misma instantánea. Sólo una concordancia exacta del título, roles, orden y texto completo demuestra que esa instantánea ya está en SQLite. Si no concuerda, conservar estado pendiente y requerir acción expresa; no repetir automáticamente la generación. El acuse perdido no equivale a fallo de commit ni esta lectura garantiza durabilidad de datos aún no escritos.

**Vigente 15/12/2026.** 27 comandos registrados en src-tauri/src/main.rs, invocados mediante IPC Tauri desde frontend/app.js. No HTTP público propio, shell, ni key/puerto del motor en UI. [openapi.yaml](openapi.yaml) documenta únicamente el subconjunto HTTP de llama-server b13171 utilizado, no IPC ni servidor comercial.

## IPC vigente
| Comando | Entrada | Resultado |
|---|---|---|
| physical_memory | ninguna | RAM/commit/CPU |
| scan_models | folder | Model[] metadata |
| load_model | folder,path,profile,operationId,onProgress | Ready |
| catalog_models | ninguna | CatalogEntry[] hasta 256; observaciones históricas |
| current_model | ninguna | Ready o null; sólo si se confirman health y listener del proceso propio |
| unload | ninguna | void |
| cancel | operationId | bool |
| chat | messages,maxTokens,temperature,onEvent,operationId,sampling,chatId,turnIndex | advertencia opcional y Channel |
| list_chats | ninguna | Chat[] hasta 100 |
| save_chat | chat | extensión idempotente |
| delete_chat | id | void |
| get_chat | id | Chat |
| search_chats | query,offset | Summary[] hasta 50 |
| backup_history | ninguna | ruta copia |
| list_backups | ninguna | nombres |
| import_backup | name | número importado |
| rename_chat | id,title | void |
| estimate_memory | folder,path,context | Estimate |
| estimate_hybrid_memory | folder,path,profile | HybridEstimate |
| gpu_memory | ninguna | GpuMemory[] |
| export_chat_json | id | string JSON v1 |
| import_chat_json | raw | Chat UUID nuevo |
| memory_get | ninguna | MemorySnapshot |
| memory_backup_create | ninguna | Nombre de copia JSON local de notas aprobadas |
| memory_backup_list | ninguna | Copias locales name/modified_epoch |
| memory_backup_preview | name | SHA-256 de copia, notas recuperables y conteos omitidos |
| memory_backup_restore | name,expectedSha256,ids | Inserción atómica de selección revisada; MemorySnapshot |
| memory_save | id,text,relevantOnly,category,importance,source | MemorySnapshot confirmado |
| memory_delete | id | MemorySnapshot confirmado |
| memory_clear | ninguna | MemorySnapshot vacío, pausado; conserva revocaciones conocidas para copias anteriores |
| memory_set_enabled | enabled | MemorySnapshot confirmado |
| memory_set_suggestions | enabled | MemorySnapshot confirmado |
| memory_suggestion_allowed | text | Comprueba privacidad, estado y digest de olvido antes de sugerencia literal |
| memory_claim_diagnostic | id,query,claim,value,operationId,claimFirst | Sólo LAB verificado: dos juicios JSON sobre nota aprobada, sin mutación; null = salida inválida, nunca abstención correcta |
| memory_lookup_typed | query | Consulta explícita de atributos reconocidos contra notas actuales aprobadas; estado y notas verificadas, sin generación ni mutación |
| memory_formal_assess | hypothesis | Verificación explícita de afirmación formal acotada; solo notas aprobadas actuales; resolución separada, estado Belnap e identidades de evidencia; no generación ni promoción |
| memory_lookup_diagnostic | query | Sólo perfil LAB verificado: evidencia por atributo actual aprobado; IDs y estado, sin respuesta, sin mutación ni cambio de recuperación |
| memory_search | query,category | primeros 64 resultados FTS5 ordenados |
| memory_similar | text,excludeId | candidatos similares (sin guardar) |
| memory_merge | keepId,removeId,text | MemorySnapshot confirmado, transacción |
| memory_recent_usage | ninguna | Recibos de usos recientes sin duplicar texto |
| memory_set_intelligent | enabled | Preferencia opt-in persistente |
| memory_extract | userText,operationId | Recibo candidates/statistics (stats); hasta tres declaraciones independientes y literales por turno (8192 bytes como máximo, 2048 por declaración), propuestas pendientes separadas; ninguna escritura de recuerdo activo |
| memory_review | id,expected,proposed,operationId,diagnosticModelOnly | Recomendación no vinculante, no escribe; origin distingue symbolic, gguf y gguf_verified; diagnosticModelOnly opcional, diagnóstico no mutante para medir el modelo sin reglas (usado en E2E aislado, no expuesto en UI) |
| memory_revise | id,expected,text,category,importance,relevantOnly | Revisión explícita atómica con texto anterior fuera del índice |
| memory_revisions | id | Versiones anteriores del recuerdo |
| memory_delete_revision | id | Elimina una versión anterior |
| memory_semantic_start | path,operationId,diagnosticHoldout | Evalúa GGUF local E5 en tres corpus; activación ordinaria exige gate canónico e independientes. diagnosticHoldout opcional, sólo fixture CI en LAB aislado, devuelve rankings y permite diagnóstico de ciclo de vida explícito (LAB_DIAGNOSTIC_ONLY), nunca aceptación |
| memory_semantic_stop | ninguna | Descarga encoder y elimina vectores, conserva notas |
| memory_semantic_status | ninguna | Nombre observado del encoder activo o null |
| memory_consolidation_candidates | ninguna | Grupos léxicos no destructivos para revisión |
| memory_candidate_approve | candidate,target,expected,text,category,importance,relevantOnly | Alta o revisión atómica; target y expected ambos presentes o ambos ausentes |
| memory_candidate_dismiss | id | Elimina propuesta pendiente sin incorporarla |
| memory_restore_revision | id,revisionId,expected | Restauración explícita y atómica de revisión |
| memory_review_neighbors | text,category,excludeId | Hasta ocho vecinos para revisión humana |
Ejemplo portable: {"version":1,"id":"00000000-0000-4000-8000-000000000001","title":"Ejemplo","messages":[{"role":"user","content":"Hola"}]}. JSON v1 con UUID nuevo al importar; máximo 2 MiB entrada, 1 MiB cuerpo persistido y 256 mensajes. Roles alternos user/assistant, system inicial opcional; último user antes de generar.

## Tipos y autoridad

| Tipo | Campos principales | Autoridad |
|---|---|---|
| Profile | context u32, gpu bool, layers u32, quant_kv bool | Rust valida 8192–32768; 0 capas CPU, GPU 1–128 según modelo |
| Ready | model, context, profile, sha256, declared_license nullable, catalog_persisted bool | consulta del proceso/nativo |
| Model | path/name/bytes/architecture/native_context/file_type/metadata_status y geometría opcional | GGUF; metadatos no certifican ejecución |
| CatalogEntry | id, model, folder, sha256, profile, last_result, updated | registro histórico SQLite, no Ready |
| Message | role y content string | validación backend; texto inerte |
| Chat/Summary | id UUID, title; messages para chat | SQLite fuente de verdad |
| Sampling | top_p (0,1], top_k 0–1000, min_p 0–1, repeat_penalty 0.5–2, seed u32 opcionales | valores ausentes conservan defaults upstream |
| MemoryReading/Estimate/HybridEstimate | bytes, fits_estimate, unidades, observado vs estimado | Win32/NVML/planner |
| Error | texto Rust recuperable o fallo motor | UI no inventa códigos, clasificar por contexto |

## Secuencia y fronteras

```mermaid
sequenceDiagram
    participant F as Frontend
    participant R as Rust
    participant L as llama-server
    participant S as SQLite
    F->>R: save_chat usuario
    R->>S: transacción
    S-->>F: confirmado vía IPC
    F->>R: chat UUID + Channel
    R->>L: plantilla, tokenize
    R-->>F: Budget real
    R->>L: POST stream
    L-->>R: SSE + usage + terminal
    R-->>F: Token/Reasoning/Metrics/Done
    R-->>F: retorno IPC
    F->>R: save_chat respuesta
    R->>S: transacción idempotente
    S-->>F: confirmado vía IPC
```

| Evento | Payload | Invariante |
|---|---|---|
| budget | prompt_tokens positivo, output_limit 1–4096 | único, antes de contenidos, exacto a solicitud y límite contextual |
| token / reasoning | string no vacío | sólo después de budget y antes de metrics; reasoning no se persiste como respuesta |
| metrics | ttft_ms nullable, elapsed_ms, completion_tokens, tokens_per_second nullable, decode_tokens_per_second nullable | único; cantidad dentro de budget, tiempos/tasas coherentes |
| done | finish_reason stop o length | después de metrics; no basta por sí solo |
| rechazo IPC | error string | nunca guardar respuesta como completa |

Rust emite los campos serde snake_case dentro del payload, invocaciones Tauri usan argumentos camelCase. Eventos desconocidos, inválidos u orden incorrecto se rechazan; tardíos después de terminal no mutan resultado; esperar retorno exitoso incluso si terminal ya llegó. Timeout de espera terminal 5s tras retorno. La UI agrupa pintura por frame sin reordenar protocolo. Cancelación por UUID; false indica que la operación no está activa, true recepción de solicitud, no fin confirmado.

HTTP upstream: /health para readiness, /props protegido para contexto/slots, /apply-template para texto de plantilla, /tokenize para IDs, /v1/chat/completions para SSE con include_usage. El backend exige identidad de listener y confirmación de autenticación previa. Máximo de mensajes y texto declarado en PRD; salida 1–4096, temperatura 0–2. No se presenta OpenAPI como endpoint de la app.
## MCF-BE-001 — estado del motor y recuperabilidad
`load_model` valida perfil, selección, contexto, SHA-256 observado y runtime antes de descargar el modelo anterior. Mantiene un único motor, sin iniciar dos pesos simultáneamente. Si falla la validación preliminar, el frontend consulta `current_model` para recuperar el estado confirmado; si falla el inicio después de descargar, no promete restaurar el anterior. `current_model` no devuelve credenciales, puerto ni rutas privadas. El rechazo local antes de generación por historial, parámetros, muestreo o presupuesto es recuperable; los fallos de contratos/transporte/streaming y la cancelación siguen descargando el motor. El frontend reconcilia el estado nativo sin guardar una respuesta parcial ni anunciar éxito. Verificación nativa de esta modificación pendiente de CI.

## Catálogo local persistente — MCF-BE-001
`catalog_models()` devuelve hasta 256 referencias históricas: id UUID, model (ruta/nombre/tamaño/geometría/licencia declarada/contexto/tipo GGUF), folder, sha256 observado, profile solicitado, last_result (ready/start_failed/cancelled) y updated. Nunca expone credenciales ni inicia procesos. La referencia no certifica la identidad actual del fichero: la UI explora nuevamente la carpeta; load_model repite admisión y huella. Ready añade `catalog_persisted: bool` informativo; si la escritura falla, el motor listo sigue disponible y la UI advierte. No persistir rutas de intentos rechazados antes de validación/huella; last_result describe el arranque observado, no estado activo.

## Estimación de placement híbrido y prevalidación tensorial
`estimate_hybrid_memory(folder,path,profile)` devuelve estimación F16 densa sólo tras comprobar el directorio de tensores del GGUF y observar exactamente una NVIDIA mediante NVML. Campos: host_estimate_bytes, gpu_weight_budget_bytes, gpu_kv_bytes, gpu_allowance_bytes, gpu_estimate_bytes, repeating_gpu_layers, available_ram_bytes, available_commit_bytes, available_vram_bytes, gpu_name, fits_estimate. Mantiene presupuesto host completo; permite todos los pesos fuera de bloques en GPU, suma últimos bloques de pesos en el layout conocido y KV F16 de capas repetidas estimadas. No es consumo físico ni garantiza carga, no se aplica a KV cuantizado, tipos parciales o geometrías no soportadas. `Model` añade tensor_layout_status, stored_tensor_bytes, stored_block_bytes, stored_nonblock_bytes tras selección; la exploración de carpeta continúa limitada a metadata. Registros antiguos siguen deserializándose con campos opcionales.

## MCF-INT-001 — contrato de recepción y confirmación
La fuente de verdad para los comandos es el registro Tauri y las firmas Rust. `tests/test_ipc_contract.py` comprueba la igualdad de los comandos registrados, firmas y tabla IPC vigente, así como que los nombres literales invocados en frontend existan. Es verificación estática, no prueba de serialización nativa.

La emisión actual de `engine::ChatEvent` consta de Budget único, cero o más Token/Reasoning, Metrics único y Done con motivo `stop` o `length`. Se exige presupuesto positivo, salida 1–4096, límite igual al solicitado y suma con margen 32 dentro del contexto confirmado. Metrics contiene conteo confirmado de salida dentro del presupuesto, tiempo no negativo, TTFT nulo o menor/igual a la duración, tasas finitas no negativas o nulas. Se rechazan eventos desconocidos, fragmentos no textuales/vacíos, eventos fuera de orden y métricas incoherentes. Los eventos tardíos tras un terminal se ignoran; el retorno IPC exitoso sigue siendo obligatorio. Un error de recepción no libera anticipadamente la exclusión de operación mientras el comando nativo siga activo. No se cambia el protocolo upstream ni se calculan tokens en JS.

Cancelación: solicitud UUID en vuelo desactiva duplicados; la confirmación tardía no cambia la fase de guardado o una operación sucesora. La consulta del historial no determina si un commit SQLite fue confirmado. Ante fallo de escritura no se presume que la transacción haya fallado o que se haya confirmado: conservar copia volátil, reintentar explícitamente o recuperar la última versión de SQLite. Sin outbox durable, la copia en memoria puede perderse tras cierre abrupto.

### MCF-KCP-001: ampliación aditiva de HybridEstimate
Campos nuevos: `suggested_gpu_layers` (u32 o null), `suggested_gpu_estimate_bytes` (u64 o null), `suggestion_reserve_bytes` (u64, 256 MiB). El cálculo usa el mismo snapshot RAM/commit/NVML que el perfil solicitado; máximo entre 2 y min(bloques+1,128) con margen adicional sobre el allowance existente. Null significa que no se estima un candidato con al menos una capa repetida bajo los supuestos F16; no significa que la GPU no funcione. No se modifica la firma IPC, ni se cambia contexto, KV, perfil actual o motor. El frontend sólo aplica la sugerencia por acción explícita, invalida el resultado si cambia el perfil/catalogo/estado del motor y requiere carga separada.

## MCF-KCP-002 / R3-HOTFIX-004 — confianza WHCP y reutilización de prompt

Evidencia física 14/12/2026, corrida 181452_4a6ae812, HEAD f858c05c: 61/61 pruebas focales Windows PASS (8+20+33), fuente, ambos GGUF, inventarios CPU/GPU y 153 objetos ELF SM61 PASS, GTX1050 enumerada (4095 MiB, 3361 libres según servidor), 6155 MiB RAM y 6467 MiB commit disponibles. Los 12 hashes de artefactos entregados coinciden con RESULTADOS. NVIDIA-SMI fue rechazado antes de ejecutar por la regla de nombre de firmante: Authenticode devolvió Valid, CN Microsoft Windows Hardware Compatibility Publisher, O Microsoft Corporation. No hubo nueva inferencia ni GPU acreditada. El CI completo de f858c05c [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49433978173) y [Quality](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49433978165) terminó SUCCESS; no se transfiere automáticamente al nuevo código.

Corrección: se admite firma Valid de NVIDIA Corporation o Microsoft Windows Hardware Compatibility Publisher con CN/O exactos, exige metadatos PE de proveedor y nombre del ejecutable, conserva ruta fija/rechazo de reparse points, registra SHA-256, tipo de firma, huella, versión y datos firmados; verifica SHA antes/después de verificación y antes de perfiles R3. No admite Microsoft genérico, firma inválida, coincidencia por substring ni otra utilidad renombrada. La documentación oficial explica que Get-AuthenticodeSignature prioriza la firma de catálogo cuando hay ambas: https://learn.microsoft.com/powershell/module/microsoft.powershell.security/get-authenticodesignature y https://learn.microsoft.com/windows-hardware/drivers/install/catalog-files. Se captura stderr del query NVIDIA y restringe PATH/cwd a directorios de sistema y utilidad; mantiene dispositivo y límites de recursos. La identidad PE del equipo aún debe observarse físicamente; no se desactiva seguridad. Ocho pruebas helper PASS, dos Windows SKIP en Linux, blobs locales verificados iguales a los publicados. CI integral exacto pendiente.

Transferencia propia de KoboldCpp: producción explicita CUDA0 para GPU y cache_prompt=true (ya era default upstream); sólo KV en RAM/VRAM del proceso/slot activo, cache-ram 0, no context shift ni caché persistente. R3 ofrece --cache-reuse opt-in: tras prueba fría near-limit se repite el mismo prompt en el mismo servidor; extrae cached_tokens de usage.prompt_tokens_details, valida rango y contradicciones, conserva usage total, mantiene métricas frías separadas y no inventa reutilización si no hay contador. No impone mejora ni se usa para rank de perfiles. Prueba fría sigue cache_prompt=false. Un warm fallido sin incidente de recursos se registra aparte; cualquier alerta del monitor mantiene fail-closed. Nuevos tests de contadores y plan pendientes del CI exacto. Contexto 8192 y 1 slot, protección RAM/VRAM/temperatura, 180s cortos/600s local near-limit sugerido, no recompilación/descarga/cambio de motor. NO-GO 0/8, última madurez 71.77%.

### Progreso de carga (MCF-KCP-005)
`onProgress` es un Channel Tauri por operación. Mensajes: `{operation_id,stage,bytes_read,bytes_total}`. Etapas: validating_model, hashing_model, verifying_runtime, switching_model, starting_engine, persisting_catalog. Los bytes sólo existen en hashing_model y representan lectura SHA-256, no carga del modelo ni offload. El resto son etapas indeterminadas. El receptor ignora UUID ajeno, etapas obsoletas, duplicados y cifras inválidas; al cancelar o terminar no se cambia el estado con eventos tardíos. Únicamente el retorno IPC exitoso Ready autoriza el envío. Se requiere Channel en todos los consumidores nativos, incluso pruebas de rechazo; no se añade un comando ni una dependencia.


### Contrato SSE interno y almacenamiento (MCF-KCP-006)

El servidor fijado debe responder `text/event-stream`, con objeto chat.completion.chunk e ID constante no vacío. Antes del finish: exactamente choice index 0, delta objeto, rol assistant cuando exista, texto/reasoning string o null, ninguna tool call. Sólo stop/length, sin texto en el terminal. Luego exactamente un evento choices vacío con usage: prompt de la tokenización previa, completion positivo dentro del presupuesto, total coherente si existe y cached dentro del prompt. Después sólo DONE; un fallo invalida la generación y no produce Done IPC. El frontend conserva su requisito de Done IPC más retorno exitoso. Telemetría opcional no se inventa. El probe real Python exige la misma forma; parser diagnóstico histórico no acredita contrato.

save_chat conserva el título existente en extensiones y reintentos; rename_chat es autoridad de cambios de título. Las filas defectuosas, no textuales, fuera del límite en bytes (ID 36, título 512, body 1 MiB) o con turnos inválidos se rechazan; no se corrigen silenciosamente. No cambia el esquema SQLite v1. En load_model, el archivo GGUF se reserva para lectura antes de validar y hash; Windows deniega nuevas aperturas para escritura y eliminación mientras el handle vive. Si la reserva falla, no se sustituye el motor anterior.


## Memoria personal local — MCF-MEM-002
`MemorySnapshot = {enabled, notes: [{id,text,relevant_only?,category?,importance?,source?}], suggestions?}`. Campos predeterminados omitidos para conservar contrato v1. Máximo 2000 notas / 524288 bytes UTF-8 totales / 1024 bytes por nota. Categorías general, preferencia, perfil, proyecto, hecho, instruccion, decision; importancia 1–5. `source` user/suggested/migrated. `memory_save` conserva metadatos omitidos; rechaza duplicado normalizado sin sobrescribir. Todos los cambios son transacciones SQLite. `memory_similar` propone coincidencias lexical Jaccard; `memory_merge` recibe texto final escrito/aprobado y elimina la segunda nota sólo dentro de una transacción confirmada. Búsqueda FTS5 acotada, no embeddings. Las sugerencias opt-in son borradores de preferencias/decisiones explícitas, jamás se persisten sin aprobación. El alta nueva con `source="suggested"` por regla requiere memoria activa y sugerencias habilitadas dentro de la transacción de escritura; una nota previamente aprobada mantiene su edición manual durante la pausa. Propuestas GGUF se aprueban por `memory_candidate_approve`.

Esquema v2 en archivo separado: migración de v1 dentro de transacción, preserva todas las notas incluso duplicados, UUID/alcance/estado; FTS5 content externo, rowid estable, triggers de sincronización, secure-delete de FTS y SQLite, trusted_schema OFF, foreign_keys ON y journal DELETE. No es borrado forense; no se eliminan datos ya guardados en chats/copias. La versión anterior de app rechaza v2. El borrado elimina referencias de uso y pausa/desactiva sugerencias; al editar el texto se invalidan los recibos previos de esa nota para no atribuir el contenido posterior a la respuesta antigua.

`chat` acepta chatId/turnIndex opcionales y devuelve null o advertencia de auditoría. `Budget` incluye memory_notes, memory_tokens (delta real entre plantillas tokenizadas), memory_candidates y memory_ids. Máximo 32 candidatas y 600 tokens de diferencia, siempre sujeto a contexto real, salida íntegra y margen 32. Se descarta sólo memoria de menor prioridad, con conteo de candidatas omitidas; no compacta historial. `memory_recent_usage` registra únicamente IDs/rank/fecha/operación y chat/turno opcionales tras generación completa, consulta hasta 128 registros recientes (retención 256 operaciones). No copia texto histórico. Fallo de registro se comunica sin perder una respuesta completada. No se afirma que el modelo obedeció o comprendió la memoria.
## MCF-MEM-003 — Memoria inteligente con revisión (16/12/2026)

Línea base comprobada: [9fa06c5a365b](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/9fa06c5a365b87ff83a25f8fab79e2dfef60cbc45986518d75ebda1c4c9f2e82), [Windows Candidate CI SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251878), [Dependency Audit SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251853). CI previa: Python 249 PASS/6 SKIP, JavaScript 125 PASS, Rust 89 PASS/2 ignored; inferencia real CPU, 8192, WebView2 y A/B/A. No confundir con el incremento siguiente.

Incremento IMPLEMENTED, validación CI/Windows y equipo físico pendientes. Persistencia SQLite schema 3, migración 1→2→3 y 2→3 transaccional; el ejecutable v2 debe rechazar schema 3, no abrir datos migrados con binarios antiguos. El usuario puede revisar, editar, rechazar y borrar. No se activa por defecto extracción GGUF ni recuperación densa. No hay descargas automáticas ni nuevas dependencias. 

Ver tabla IPC vigente. Snapshot añade intelligent? (omitido si falso). Propuestas: text/evidence/category/importance/confidence; no se guardan. Revisar usa ID y texto anterior exacto como condición optimista. El encoder E5 devuelve SHA256 y métricas baseline/híbrido sólo al superar el gate.

Fuentes primarias de MCF-MEM-003: [llama.cpp servidor, commit fijado 88405c1afe4557e6e90e078650d94d61a3a568aa](https://github.com/ggml-org/llama.cpp/blob/88405c1afe4557e6e90e078650d94d61a3a568aa/tools/server/README.md); [SQLite FTS5](https://www.sqlite.org/fts5.html); [multilingual-e5-small, prefijos y límites](https://huggingface.co/intfloat/multilingual-e5-small). Los endpoints y flags se contrastaron con la revisión del runtime bloqueada; no equivale a ensayo del encoder físico.
