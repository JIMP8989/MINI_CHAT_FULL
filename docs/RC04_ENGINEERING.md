# RC04 — revisión de fuentes y transferencia de ingeniería
Fecha: 2026-12-13. Producto independiente: MINI CHAT FULL. Referencias consultadas, no vendor ni copia indiscriminada de fuentes. No se atribuye licencia ni pin no comprobados.
| Referencia | Resultado de revisión | Decisión RC04 |
|---|---|---|
| https://github.com/armanisadeghi/matrx-local/blob/main/docs/local-llm-inference-integration.md | guía sidecar consultada | conservar un llama-server separado, CPU/GPU explícitos |
| https://github.com/benitomartin/tauri-app-bundle | app de referencia localizada | no reemplazar frontend ni duplicar runtime |
| https://github.com/legioncodeinc/vibe-coding-tools | repo localizado; ruta de ejemplo concreta no verificada | preferir contrato oficial Tauri y pruebas existentes |
| https://v2.tauri.app/develop/calling-frontend/ | Channel tipado | mantener Done y retorno IPC; añadir Metrics |
| https://docs.rs/llamastash/latest/llamastash/util/process_control/index.html | documentación 0.12.1 describe backend Windows futuro, no prueba universal de Job Object | no copiar como implementación acreditada |
| https://docs.rs/crate/aphrody-proc/latest | primitivas declaradas de supervisión | no incorporar dependencia general con otras capacidades; usar API Win32 concreta |
| https://learn.microsoft.com/windows/win32/api/processthreadsapi/nf-processthreadsapi-updateprocthreadattribute | JOB_LIST en creación | process.rs: CreateProcessW + KILL_ON_JOB_CLOSE, RAII, sin ventana ni shell |
| https://learn.microsoft.com/windows/win32/procthread/job-objects | gestión árbol de procesos | TerminateJobObject y comprobar ActiveProcesses; ensayo físico pendiente |
| https://github.com/MSkill1/zynkbot | repo localizado; ruta exacta no validada | conservar rusqlite |
| https://github.com/fritzprix/libr-agent | agente de referencia localizado | no importar agentes ni ORM |
| https://github.com/ahmadrrrtx/xr/commit/b16e9af | commit no recuperado en consulta | no copiar |
| https://www.sqlite.org/pragma.html | WAL + synchronous FULL | preservar esquema v1, transacción inmediata y verificación |
| https://github.com/lga2011/llama.cpp_sm61 | no recuperado | no confiar en script o binario no revisado |
| https://github.com/ggml-org/llama.cpp/issues/25909 | petición histórica cerrada; usuario reporta builds sin sm_61 | no generalizar a toda release; verificar paquete exacto |
| https://github.com/unslothai/llama.cpp/pull/34 | PR no recuperado; referencia indirecta en issue Unsloth #7127 | no descargar ni sustituir upstream |
| https://docs.nvidia.com/cuda/archive/13.0.1/cuda-toolkit-release-notes/index.html | retirada de compilación offline/bibliotecas Pascal en CUDA13 | CUDA12.x y sm_61; cuobjdump para evidencia estática |
| https://github.com/ecto/vcad | implementación concreta no verificada | sin transferencia |
| https://github.com/adoslabsproject-gif/Liara-toolkit/blob/main/ARCHITECTURE.md | arquitectura in-process localizada | alternativa descartada para preservar sidecar |
| https://github.com/ggml-org/llama.cpp/blob/master/tools/server/server-task.cpp | include_usage y chunk de uso | métricas a partir de usage, no contar chunks |
| https://doc.rust-lang.org/std/fs/struct.File.html | File::try_lock estable desde 1.89 | instancia única por directorio de datos |
| https://git-scm.com/docs/git-init | object-format SHA-256 | checkout exacto con formato correspondiente |
## Auditoría del material suministrado
No reemplazar código existente por ejemplos. El ejemplo CREATE_SUSPENDED no reanuda el hilo; JOB_LIST evita esa ruta. El ejemplo SSE marca Done en EOF y omite error HTTP/JSON; se conserva rechazo de EOF. El ejemplo JS llama Done aunque retorno sea false y expone puerto/key; mantener IPC. El parser GGUF adjunto no admite arrays y no limita allocations; conservar lector acotado y ampliar geometría de arquitectura exacta. El estimador adjunto supone embedding completo en KV y scratch arbitrario; conservar cálculo F16 con heads KV y dimensiones explícitas, no usar para auto-fit. No normalizar DB sin migración: mantener esquema v1, no borrar historial. No copiar binarios de forks, no cambiar externalBin sin resolver paquetes CPU/GPU.
## Pruebas y límites
Los cambios se construyen en la rama candidata. Checkout y pruebas Python/SDLC/JS confirmadas por Actions en c60d8940, 419ca7a y 0a0240d. En 419ca7a se observó paso Rust tests success, build en curso; eso no demuestra crash físico de propietario ni inferencia. No atribuir estado de un commit a otro. G0–G7 abiertos hasta evidencia específica. R17/R18 siguen PARTIAL: prueba física, autenticidad, carrera local, lockfiles, y verificación de binarios/driver exactos pendientes.
