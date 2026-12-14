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
