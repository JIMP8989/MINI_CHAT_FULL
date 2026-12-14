# API e IPC | RC03
| IPC | Entrada | Salida |
|---|---|---|
| physical_memory | ninguna | physical_total_bytes, physical_available_bytes, commit_available_bytes, logical_cpus |
| scan_models | folder | Model[] path,name,bytes,architecture,native_context,file_type,metadata_status |
| load_model | folder,path,profile{context,gpu,layers,quant_kv} | Ready{model,context,profile} |
| unload | ninguna | void |
| cancel | ninguna | void, señal |
| chat | messages,maxTokens,temperature,onEvent | Channel y void |
| list_chats | ninguna | Chat[] hasta 100 |
| save_chat | chat{id,title,messages} | void upsert |
| delete_chat | id UUID | void |
Message {role,content}; roles system inicial,user,assistant; último user. Ejemplo Budget: {"kind":"budget","data":{"prompt_tokens":120,"output_limit":1024}}. Token/Reasoning data string. Done: {"kind":"done","data":{"finish_reason":"stop"}}. Se requiere terminal y retorno exitoso; EOF/HTTP/error IPC no éxito. Errores string actuales, códigos estructurados futuros.
HTTP upstream, no API propia: GET /health público; GET /props bearer confirma n_ctx/total_slots; POST /apply-template; POST /tokenize; POST /v1/chat/completions SSE. Ver openapi.yaml (3.1); contrato ligado al build exacto. Cliente localhost sin proxy/redirect. No shell ni key/puerto expuesto a UI. Actualizar frontend y backend juntos si cambia contrato. Test G1/G2.

## RC04 — ampliación aditiva
Model añade block_count, embedding_length, attention_heads, kv_heads, key_length, value_length (u64 opcional; null si no disponible). ChatEvent Metrics {ttft_ms: u64|null, elapsed_ms:u64, completion_tokens:u64|null,tokens_per_second:f64|null}, emitido antes de Done. TTFT incluye primer texto/reasoning tras POST, no preflight; tasa usa tokens del servidor y tiempo desde POST hasta terminal, no velocidad pura de decode. Sin usage se indica desconocido. save_chat valida secuencia y solo permite extensión del historial exacto; reenvío idéntico es idempotente. No sobrescribe snapshots divergentes. load_model falla sin manifiesto de runtime válido. No se expone puerto ni API key.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## IPC vigente
| Comando | Entrada | Resultado |
|---|---|---|
| physical_memory | ninguna | RAM/commit/CPU |
| scan_models | folder | Model[] metadata |
| load_model | folder,path,profile,operationId | Ready |
| catalog_models | ninguna | CatalogEntry[] hasta 256; observaciones históricas |
| current_model | ninguna | Ready o null; sólo si se confirman health y listener del proceso propio |
| unload | ninguna | void |
| cancel | operationId | bool |
| chat | messages,maxTokens,temperature,onEvent,operationId,sampling | void y Channel |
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
Ejemplo portable: {"version":1,"id":"00000000-0000-4000-8000-000000000001","title":"Ejemplo","messages":[{"role":"user","content":"Hola"}]}. 2 MiB raw, 1 MiB cuerpo, 256 mensajes. Generación: entrada 512 KiB de texto, salida 1–4096, temperatura 0–2; 8192–32768 según metadata. Roles alternos, system inicial opcional. Done + retorno IPC obligatorios. Errores string, no registrar contenido privado. OpenAPI describe subset HTTP upstream, no servicio público ni IPC REST. https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md .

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
