# 15 · Changelog — corte vigente

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

N01: núcleo formal, consulta IPC/UI, persistencia aditiva v6, retención de revocaciones tras clear, RRF robusto, contratos neuronales LAB y campaña incremental. Sin aceptación comercial ni inferencia nueva.


## MCF-MEM-004 — incremento de memoria (16/12/2026)

Añade borradores v4, aprobaciones idempotentes, revisión restaurable, filtro de datos sensibles y benchmark 200. Ajusta búsqueda híbrida para rechazar candidatos vectoriales débiles y endurece puerta exacta/paráfrasis/sinónimos/abstención. CI nueva pendiente. [Evidencia y criterios](TRACEABILITY.md#mcf-mem-004--aprobación-durable-reversión-y-evaluación-ampliada-16122026).

 


## INT-003 / RFC019 + MCF-DIR-PHYSICAL-CLOSE-001 — 15/12/2026
- Corregida ambigüedad de acuse perdido mediante readback SQLite exacto (sin repetir escritura automática); rechaza divergencia y preserva pendiente. Añadidas 9 pruebas JS y 3 checks nativos de compatibilidad IPC real; RFC019 sigue abierto.
- Protección de rutas de certificación contra symlink/reparse y reutilización del helper en R3; añadidos 6 casos Python. 325 PASS locales tras reconciliar Mega, 3 SKIP, 0 FAIL finales; CI exacta del incremento y pruebas físicas pendientes.
- Revalidación de CI de entrada e1bce9b, 372 PASS con candidato CPU, auditoría/SBOM y 49/49 capturas MATCH. Sin cambio de madurez: 71.77%, 0/8, NO-GO.


## MCF-DIR-PHYSICAL-CLOSE-001 · Mega: preparación integrada

Amplía el maestro existente con selección explícita del primer Python 3.11+ x64 válido; regresiones aisladas, catálogo GGUF, descarga opcional de fixtures exclusivamente faltantes, adquisición Actions por CI exacta y hashes exterior/interior, ensamblaje original reutilizado, build escritorio locked/offline opcional si falta candidato exacto, comparación pasiva con binarios canónicos y entrega de inventario formal accionable. Continúa actividades independientes, preserva errores, no activa la aplicación, no altera la campaña formal, no modifica producto ni dependencias. Ver CERTIFICATION_PHYSICAL y QA. La nueva revisión requiere su propia CI y evidencia física.

## MCF-DIR-PHYSICAL-CLOSE-001 · corrección de arranque aislado

CI Windows [49607604362](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49607604362), job 152767762565, FALLÓ en Certification plan: Python `-I` excluye la carpeta del script y `campaign.py` no incluía los módulos hermanos al reconstruir sys.path. Reproducción local exacta, corrección mínima de la ruta canónica y regresión subprocess de Plan/CI con `-I -B` y directorio externo. No se elimina el aislamiento ni se modifica el producto. CI del nuevo SHA y pruebas físicas requieren verificación propia.

## MCF-DIR-PHYSICAL-CLOSE-001 · automatización física de entrada

Ampliado el maestro existente con Readiness/LocalR3, Python concreto y delegación auténtica a R3 si se cumplen prerrequisitos. El inventario completo se contrasta con recibos previamente revisados, se registra SHA de diagnóstico y se conserva la semántica formal de PhysicalFull. No se cambia motor, aplicación productiva, locks, esquema SQLite ni marco de certificación. Sin GO comercial, nueva CI exacta y pruebas físicas pendientes.


## MCF-DIR-PHYSICAL-CLOSE-001 · reconciliación documental (15/12/2026)

- Conciliada CI exacta de MCF-UX-002 (354 PASS, 0 FAIL, 2 Rust ignored) con trazabilidad y artefactos originales.
- Registradas ubicaciones canónicas del operador y separación obligatoria de evidencias históricas, diagnóstico y recibos de certificación; procedimiento de sincronización main no destructivo.
- Sólo documentación; no se modifica runtime, frontend/backend, locks, pruebas, dependencias, datos ni configuración Windows. Nuevo SHA sujeto a su propia CI. Sin incremento de madurez ni aceptación de gates; 71.77%, 0/8, NO-GO.

## MCF-UX-002 · Experiencia conversacional local — 15/12/2026

Se conserva OBSIDIAN PREMIUM; se reorganizan Biblioteca/Archivos/Carga/Ajustes, conversación y acciones por mensaje, temas, escalado, foco y estado distinguible. Selección de GGUF por lista filtrable, admite pegar rutas Windows entre comillas y Unicode; no inicia carga por seleccionar. Progreso nativo sólo cuantitativo durante hash, indeterminado durante otras etapas; presupuesto y métricas se reinician al cambiar conversación/modelo/turno; sin números ficticios. Sin dependencias residentes, permisos IPC ni cambios al motor.

**CI exacta de entrada MCF-KCP-006:** `b4c59a32193145e2c4edacd2592eb240912b18469bca78c2a7d9923c70764bef`, [Candidate 49593958302](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958302) (job 152718723185) y [Quality 49593958294](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958294) SUCCESS. 180 Python + 87 JS + 78 Rust + 1 CTest = **346 PASS**, 0 FAIL, 2 Rust ignored; WebView2 103/161/14 checks PASS (solapados), CPU GGUF 8192, instalación y reinicio PASS. [ZIP CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958302/artifacts/16905454623) interno: 31,422,314 bytes, 61 archivos, SHA-256 `211d23ec6f1ccf1350ff13813f03523d3efed4f041fea02f3adf2b210b77cebb`. [Capturas nativas de esa revisión](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958302/artifacts/16906289540). No trasladar esta evidencia al nuevo SHA.

**Regresión local del incremento:** 95 JS PASS, 177 Python PASS / 3 SKIP Windows (180 ejecutadas), 0 FAIL. Los fixtures de DOM no equivalen a WebView2 ni IA real. La suite WebDriver existente se amplía para navegar las secciones, comprobar foco, filtrado sin cambio de identidad, progreso/contexto y ausencia de métricas obsoletas; el recorrido físico CPU/GPU comparte verificaciones de catálogo y presupuesto. La CI exacta de MCF-UX-002 se verificó posteriormente: 354 PASS, E2E 108/171/15 y CPU 8192 en el SHA `3b1e9f1eb85c842c4356ae523addcb004aa9775c503012263a6c180743d3f6b4`; consultar la evidencia de trazabilidad. **71.77% (2225/3100), 0/8 gates, NO-GO.** Mantener candidatos previos como evidencia histórica; exigir CI exacta de cualquier revisión posterior y aceptación física/humana.

## MCF-KCP-006 · 15/12/2026

- Contrato SSE estricto fijado al runtime: MIME, identidad, eventos ordenados, finish/usage/DONE, texto visible, presupuesto observado, límites. Prueba común de 30 casos Rust/Python. No cambia ChatEvent ni IPC público.
- SQLite: lectura acotada por bytes, tablas ordinarias, trusted_schema OFF, validación de registros; título explícito no se revierte por snapshot anterior.
- GGUF: reserva de lectura Windows durante validación, fingerprint, inicio y vida útil del motor. No acredita autenticidad ni sustituye hash.
- Materialización exacta y opcional de los 400 originales en EVIDENCIAS, recibo final, aislamiento, no ejecución. Se conservan licencias y 12 entradas de vendor.
- Pruebas locales y estado/limitaciones: ver TRACEABILITY.md. Candidato exacto pendiente del nuevo SHA.

## MCF-KCP-005 · 15/12/2026

- **Admisión de un solo GGUF:** el loader fijado puede abrir shards automáticamente (split.count UINT16). El contrato de identidad MCF sólo cubre un archivo; se rechazan split.count/no/tensors.count y general.type explícitamente distinto de model antes de sustituir motor. Los estimadores comparten admisión seleccionada; catálogo muestra motivo. No inferir tipo embedding/rerank por nombre: la compatibilidad de arquitectura continúa bajo autoridad del runtime. Un archivo auténtico independiente sin general.type sigue admitiéndose si satisface contratos. Una política estricta rechaza incluso metadatos split de un único shard; soporte multifichero requiere identidad y capacidad de la familia completa.
- **Canal Tauri de carga:** seis etapas nativas, UUID por operación, progreso SHA-256 observado y acotado (cada max(64 MiB, tamaño/100) o final); sólo bytes leídos, no porcentaje GPU/carga. No anunciar modelo listo hasta retorno IPC Ready. Ignorar mensajes obsoletos, inválidos o duplicados; preservar cancelación. Se actualizan todos los consumidores nativos, pruebas y contrato. La interfaz sigue mostrando la etapa aunque sea indeterminada.
- **Intake upstream:** se fijan ZIP aportado y manifiesto por SHA-256, 33 repositorios/revisiones, 365 fuentes/config y 35 licencias, 10,804,396 bytes de originales. Se comprueban SHA-256, Git blob SHA-1, ruta, tipo, tamaño, totalidad y ausencia de duplicados/extras; no extraer ni ejecutar código del ZIP. Disposiciones por repositorio indican política de reutilización, no revisión funcional de todos los archivos. Se mantiene vendor de 12 entradas de campañas anteriores. No se altera licencia ni lock de runtime, ni se añaden dependencias residentes.

Regresión local MCF-KCP-005: **173 Python PASS / 3 SKIP**, 87 JavaScript PASS, SDLC 16 familias/19 requisitos PASS; auditoría del ZIP original 400/400 MATCH. Rust/Windows y E2E nativo modificados pendientes de CI del nuevo SHA. Madurez conservada 71.77% (2225/3100), 0/8 gates, NO-GO.

## MCF-KCP-004 — incremento de integración

MCF-KCP-004 conecta dos extracciones adicionales de fuentes revisadas a los flujos existentes: Lemonade `check_regression` / `bench_models` / `THRESHOLDS` originales (sólo funciones puras), y el generador `_write_gguf` original de llama.cpp para fixtures hostiles. El manifiesto de 12 entradas preserva licencias, origen y SHA-256. Sin nuevas dependencias.

- R3 ahora contrasta el log nativo y la telemetría JSONL con el recibo antes de que el gate de Lemonade declare PASS: capas, buffers CUDA0, actividad durante generación, RAM/commit, VRAM, identidad del dispositivo, picos y archivos runtime; exige hashes de los tres artefactos para evidencia anterior. Mismo parser compartido con medición física; log limitado a 32 MiB y telemetría a 8 MiB. No es autenticación independiente ni atribución VRAM exclusiva al proceso.
- Se comprueba que tokens reales / duración equivalgan a la tasa extremo a extremo; muestras de diferente cardinalidad no son comparables. Decodificación desconocida produce PARTIAL, no PASS completo.
- Contra baseline explícito y compatible de tres muestras frías, Lemonade alerta caída de tasa decode ≥5% (WARN) o ≥15% (CRITICAL), TTFT +10% (WARN), y Chimera conserva su comparación de medianas. No confundir TTFT y velocidad prefill. Sin métrica disponible se abstiene; cambio de inventario de binarios excluye la comparación.
- Los adversarios GGUF originales: rango 1,000,000, producto de dimensiones que desborda uint64 y offset uint64 máximo, se ejecutan contra el auditor MCF con stdlib. También se alinean límites de nombre tensorial con Rust (menos de 64 bytes UTF-8, sin NUL).

No se cambian motor, binarios, interfaz, drivers, modelos, esquema SQLite, permisos ni campaña física canónica. El usuario obtendrá el análisis adicional sin recompilar servidores.

Regresión local del incremento MCF-KCP-004: 168 Python ejecutadas (165 PASS, 3 SKIP dependientes de Windows), 83 JS PASS; SDLC 16 familias / 19 requisitos PASS. Sin Windows/CUDA físico ni CI del nuevo commit acreditados todavía. Madurez 71.77%, gates 0/8, NO-GO.


## MCF-KCP-003 · corte de transferencia

Último CI exacto de entrada: `f23c5ae85806e25309bceda44746a962e9594e58649d05a0f9686185856d85b9`, [candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49439948127) y [quality](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49439948180) SUCCESS. 147 Python + 83 JS + 69 Rust + 1 CTest = 300 PASS, 2 Rust ignored; desktop, CPU auténtico 8192, instalación y reinicio PASS. El nuevo incremento importa código upstream con hashes/licencias y añade revisión secundaria R3 automática y de resultados existentes. Ver REUSE_ENGINEERING.md y CERTIFICATION_PHYSICAL.md. No extrapolar CI al nuevo SHA ni confundir diagnóstico con certificación. Ruta crítica y madurez (71.77%, 0/8, NO-GO) no cambian: ensamblar candidato local, corroborar GPU en laptop, E2E/recuperación real, offline, rollback, UX y aceptación.

## 14/12/2026 — MCF-INT-001, integración acreditada en laboratorio
**Corte acreditado 14/12/2026: revisión de ingeniería 56148f605a88aac99ef80658e3b266b584ff0523f20e9c98407b8f6e090c3661.** Candidate [49373106206](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206) / job 151951003807 SUCCESS; quality [49373105975](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373105975) / job 151951003534 SUCCESS. Logs: 112 Python + 82 JavaScript + 67 Rust + 1 CTest = **262 PASS**, 0 FAIL en esas suites, 2 pruebas Rust ignored. WebView2 desktop sin modelo 103, con GGUF auténtico 158, reinicio 14 checks PASS (suites con solapamiento, no sumar como requisitos únicos). Build Windows, C#, CPU CLI auténtico, CPU_LAB_PASS 8192/1 slot, ZIP, staging y preservación del destino, audit/SBOM PASS. ZIP interno: **31,409,837 bytes, 61 archivos**, SHA-256 **94ffc2e59f728f8120260305ce0f8704766b71cc4163037fcb3007091aa539bd**, MATCH, publisher_verified=false; [artefacto temporal CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16800063711). La descarga externa de Actions tiene su propio digest, no confundir con el ZIP interno. No es release comercial. El commit documental posterior no hereda automáticamente los PASS de SHA distinto.

Cambios: validación estricta del Channel, 22 comandos verificados, presupuesto coherente, cancelación correlacionada, recuperación de modelo tras descarga fallida, aviso de refresh separado de escritura y recuperación de versión confirmada. 19 pruebas nuevas focales (16 JS y 3 Python). Sin nuevos permisos, dependencias, runtime, schema ni publicación. Versión binaria 0.1.0 sin cambio.

## 14/12/2026 — Actualización SDLC y dirección
Las 16 familias canónicas, README, contratos y OpenAPI descriptiva, inventario 129/129, registro R01–R19, riesgo RFC019 y ruta crítica se actualizan con evidencia exacta de ingeniería. Es un incremento **documental**, no otro binario ni nuevo porcentaje. 71.77%, 0/8 gates aceptados, NO-GO. Las revisiones históricas siguientes describen su fecha y no representan el estado actual.

---

## Historial de evidencia y revisiones anteriores

# Changelog | RC03
## RC01
Fuente inicial Rust/Tauri, chat, SQLite, C/C++/C#/Python y 16 familias SDLC. No compilado ni validado.
## RC02
Metadata GGUF, contexto nativo, slot/auth, inventario SHA/PE, probe contrato, RAM Win32, diagnóstico NVIDIA, estimación F16. 11 casos nuevos en fuente. CI 49198347254 falló antes de compilar.
## RC03
stream.js exige terminal y retorno; reintento de turno incompleto, búsqueda título, tema persistente, progress tokenizado, cancelación durante preflight, validación CUDA12 antes de compilar GPU. Cinco casos Node; ampliación 16 documentos, inventario, registro requisitos y checker. No afirmar PASS sin ejecución.
Pendientes P0: Job Object, autenticidad y enforcement runtime, identidad listener, locks, compilación, inferencia 8K, E2E, paquete. No release aceptada ni binarios/pesos. Mantener PR draft.
Política: Conventional Commits, evidencia por commit, cambios y compatibilidad documentados, rollback, dependencias exactas. RC03 es etiqueta de candidato documental/ingeniería, no cambio de semver del binario aún no compilado.

Evidencia RC03: cinco pruebas Node del módulo stream.js PASS en Linux aislado con blobs coincidentes; revisión estructural de 62 archivos y trazabilidad sin omisiones. CI 49199641996 FAIL en checkout, no compilación. Detalles en docs/12_QA.md. Gates abiertos.

## RC04 — native ownership / data integrity / runtime admission
CI YAML reconstruido y checkout exacto SHA-256 validado en commits intermedios. SQLite WAL FULL, esquema v1 conservado, transacciones idempotentes y rechazo de snapshots divergentes. Job Object asociado al crear llama-server, cierre de árbol, lock de instancia, integridad runtime obligatoria con staging no destructivo, límites HTTP/SSE, métricas usage/TTFT, recuperación de guardado, geometría GGUF, inspección estática Pascal. Sin descargas ni binarios. Nuevas referencias y alcance en RC04_ENGINEERING.md. Candidato, no release. Estado de ejecución consultable por commit.

## RC05
Cancelación por UUID, historial paginado/búsqueda, backup online y duplicación/copia Markdown; renderer inerte; control de stream endurecido; CPU/F16 planner; benchmark real usage; empaquetado candidato reproducible a partir de inputs explícitos; Rust fijado y evidencia CI. RC04 CI integral aprobado. No se añaden binarios ni modelos.

## RC06
Asset CPU oficial y atestación fijados; recepción estricta, referencia separada, CLI smoke, verificador ZIP, restauración no destructiva como copias, renombrado, edición/ramificación, ajustes locales, contexto checked, muestreo avanzado, NVML y WebDriver LAB. RC05 CI completo aprobado. Sin inferencia física ni GPU acreditada.

## RC07
Lock auténtico versionado, preservación exacta de bytes, corrección de packaging, auditoría Rust/SBOM y E2E con modelo explícito. Pendiente regresión final.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## MCF-DIR-001 — consolidación y SDLC
PR2 y PR3 integrados; dos ramas auxiliares eliminadas, run 49213231840 PASS; sólo main. rusqlite 0.41.0 / libsqlite3-sys 0.39.1, lock auténtico, guard versión SQLite, licencias delimitadas y notices. WebDriver W3C y perfiles LAB, SSE acotado, tablas Markdown, auditor GGUF opcional, preflight SM61. JSON v1 con importación no destructiva en 54ba123e.
Actualización de 16 documentos, inventario y trazabilidad, sin modificar versión binaria 0.1.0 ni publicar release. 121 pruebas PASS +1 ignored en revisión fff0a866; E2E FAIL. Audit/SBOM PASS de esa revisión; HEAD posterior en CI. SQLite v1 conservado. Reversión con commit correctivo; sin force push. G0–G7 abiertos.

## MCF-KCP-001 · Desarrollo, sin release
Sugerencia híbrida F16 desde el planificador Rust existente, acción explícita e invalidación en UI, calibración N+1 y conteo parcial/completo en recibos LAB, documentación y pruebas. Sin cambios de runtime, locks, dependencias, SQLite, permisos o rama. Local 115 Python PASS/1 SKIP y 83 JS PASS, checker SDLC PASS. Rust y CI nuevos pendientes. No se certifica GPU ni se cambia versión.

## MCF-R3 — Desarrollo
Ejecutor local canónico de observación CPU/GPU con plan inerte, SHA explícitos, prueba GGUF corta y al límite, barrido completo/parcial, matriz limitada de hilos/batch/KV, telemetría y preservación de resultados A si B falta. Reutiliza núcleo de observación y contrato existentes; no genera receipts de certificación. EVIDENCIAS se excluye de Git. CI anterior KCP SUCCESS (269 PASS). R3 local 124 Python PASS/1 SKIP, 83 JS PASS, SDLC PASS, nuevo CI y hardware pendientes; sin cambio de licencia, motor, locks, DB, versión o gates.

## R3-HOTFIX-001 — corrección de observación Windows

**CI exacto R3 de entrada:** `d4abf79f93328f6de62048449f70a0532859c70de8327e847dbe5dd3de5aed26`: [Candidate 49424747613](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49424747613) y [Quality 49424747523](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49424747523) SUCCESS. Job 152134078466: Python 125 ejecutadas, JavaScript 83 PASS, Rust 69 PASS/2 ignored, CTest 1 PASS, build Windows, staging, CPU auténtico 8192, WebView2 con A/B/A y reinicio SUCCESS. No se transfiere este resultado al nuevo código.

**Incidente físico R3, 14/12/2026:** fuente y revisión fijada PASS, ambos GGUF (24 bloques, N+1=25) PASS, runtime CPU y sus ocho archivos observados PASS. Los dos archivos de evidencia aportados coinciden con sus SHA en RESULTADOS. GPU estático: inspector PowerShell exit 1 sin stderr preservado; observación NVIDIA: error genérico; CPU: reserva RAM/commit insuficiente sin valores registrados. No hubo inferencia ni certificación. No se ha probado causa raíz exacta de los dos primeros errores.

**R3-HOTFIX-001:** llama directamente a nvcc.exe y cuobjdump.exe de CUDA 12.9, con nombre de DLL relativo y logs stdout/stderr, sin PowerShell para SM61; conserva verificación del ejecutable y DLL observada. Aísla PSModulePath de Windows PowerShell 5.1, codifica comandos Unicode y mantiene firma NVIDIA válida en ruta fija. Control de listener IPv4 por GetExtendedTcpTable (mismo criterio que Rust) sin CIM. Registra memoria/commit inicial y por perfil; admite espera explícita de 0–300 s sin liberar recursos automáticamente, mantiene mínimos 4096 MiB de RAM y commit, y detiene carga ante presión/temperatura. Clasifica admisión BLOCKED; conserva diagnósticos y razones en consola. Cinco tests focales del nuevo helper PASS en Linux, uno Windows nativo SKIP; blobs coinciden exactamente con los probados. Integración Windows y GPU física aún NO_RUN. No se recompila, instala, cambia seguridad, aplica perfiles ni acepta gates. Madurez 71.77%, 0/8, NO-GO.

## R3-HOTFIX-002 — entorno Windows y validación rápida GPU-first

Evidencia del operador: seis regresiones focales PASS en Windows, fuente/ambos GGUF/runtimes CPU y GPU PASS, RAM disponible 7688 MiB y commit disponible 8260 MiB (admisión PASS). El paso NVIDIA falló con `KeyError: 'SystemRoot'`; la corrida alcanzó tres solicitudes CPU cortas y comenzó la primera near-limit, sin resultado final aportado. No equivale a bloqueo confirmado ni a GPU acreditada. `dict(os.environ)` en Windows conserva las claves normalizadas a mayúsculas, a diferencia del acceso case-insensitive de `os.environ`: https://docs.python.org/3.12/library/os.html#os.environ . Se normalizan las claves y se prueba el entorno real en Windows sin relajar Authenticode. Se incorpora heartbeat de recursos cada ~10 segundos y salida TTFT/E2E al terminar cada solicitud; un heartbeat no prueba progreso de generación. `--quick` (incompatible con `--tune`) prioriza GPU, evita repetir CPU si falla el requisito GPU, conserva 8192/1 slot, A/B/A y una sola muestra corta/near-limit en los perfiles principales. No es benchmark de tres repeticiones ni certificación; completar modo estándar/tune tras validación inicial. El plan conserva modo inerte por defecto. Se registra interrupción explícita de fase. Helper y regresión exactos: 6 PASS Linux/2 SKIP Windows; nuevo test de plan y cambios integrados pendientes de CI. Sin recompilación, descargas de modelos, cambio de umbrales, licencias o gates; NO-GO.

## R3-HOTFIX-003 — límites de inferencia observables, GPU-first sin repetición

La ejecución física 174716_87502268 terminó exit 2: runtimes CPU/GPU y ambos fixtures PASS; memoria 7688 MiB RAM / 8260 MiB commit; tres solicitudes CPU cortas completadas según secuencia y primera solicitud fría cercana a 8192 `TimeoutError: SSE contract deadline exceeded`. NVIDIA falló antes por `SystemRoot` en la revisión 700abba0; HOTFIX-002 ya incorporó la corrección de claves Windows, todavía sin evidencia de una nueva ejecución física. No hay evidencia de GPU acelerada en esta corrida ni de causa de bajo rendimiento CPU más específica que el vencimiento del límite.

El límite SSE original de 180 s se conserva por defecto y en MCF-CLOSE-003. R3 local permite `--near-timeout-seconds 180..900` (p. ej. 600) sólo para prompts near-limit; cortos conservan 180. El timeout de transporte y el parser comparten presupuesto; lectura que termina después del plazo no puede dar PASS. El monitor de proceso propio también aplica un límite de solicitud total con margen acotado de 120 s para plantilla/tokenización/preflight, muestreado con la telemetría. Timeout no es PASS; registra tiempo, plazo, última observación de prefill y error. Progreso numérico proviene de `print_timings_pp` de la revisión fija https://github.com/ggml-org/llama.cpp/blob/88405c1afe4557e6e90e078650d94d61a3a568aa/tools/server/server-context.cpp (sólo líneas completas posteriores al inicio de solicitud; última observación, no ETA). Distinción timeout de I/O y plazo total: https://docs.python.org/3.12/library/http.client.html . No se modifican límites de RAM, VRAM ni térmicos. En quick, el barrido GPU exitoso ya tiene una muestra corta/near y no se repite; GPU B y retorno A antes de CPU. Si CPU vence plazo después de un GPU válido, se preserva evidencia parcial con exit 3, no se declara comparativa completa. No recompilación, descargas de modelos ni cambios de motor. Pruebas de regresión nuevas sobre lectura tardía, terminal tardío, progreso acotado y plan; ejecución del CI exacto y física pendientes. Contexto 8192/1 slot y contratos terminales conservados; 0/8 gates, NO-GO.

## MCF-KCP-002 / R3-HOTFIX-004 — confianza WHCP y reutilización de prompt

Evidencia física 14/12/2026, corrida 181452_4a6ae812, HEAD f858c05c: 61/61 pruebas focales Windows PASS (8+20+33), fuente, ambos GGUF, inventarios CPU/GPU y 153 objetos ELF SM61 PASS, GTX1050 enumerada (4095 MiB, 3361 libres según servidor), 6155 MiB RAM y 6467 MiB commit disponibles. Los 12 hashes de artefactos entregados coinciden con RESULTADOS. NVIDIA-SMI fue rechazado antes de ejecutar por la regla de nombre de firmante: Authenticode devolvió Valid, CN Microsoft Windows Hardware Compatibility Publisher, O Microsoft Corporation. No hubo nueva inferencia ni GPU acreditada. El CI completo de f858c05c [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49433978173) y [Quality](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49433978165) terminó SUCCESS; no se transfiere automáticamente al nuevo código.

Corrección: se admite firma Valid de NVIDIA Corporation o Microsoft Windows Hardware Compatibility Publisher con CN/O exactos, exige metadatos PE de proveedor y nombre del ejecutable, conserva ruta fija/rechazo de reparse points, registra SHA-256, tipo de firma, huella, versión y datos firmados; verifica SHA antes/después de verificación y antes de perfiles R3. No admite Microsoft genérico, firma inválida, coincidencia por substring ni otra utilidad renombrada. La documentación oficial explica que Get-AuthenticodeSignature prioriza la firma de catálogo cuando hay ambas: https://learn.microsoft.com/powershell/module/microsoft.powershell.security/get-authenticodesignature y https://learn.microsoft.com/windows-hardware/drivers/install/catalog-files. Se captura stderr del query NVIDIA y restringe PATH/cwd a directorios de sistema y utilidad; mantiene dispositivo y límites de recursos. La identidad PE del equipo aún debe observarse físicamente; no se desactiva seguridad. Ocho pruebas helper PASS, dos Windows SKIP en Linux, blobs locales verificados iguales a los publicados. CI integral exacto pendiente.

Transferencia propia de KoboldCpp: producción explicita CUDA0 para GPU y cache_prompt=true (ya era default upstream); sólo KV en RAM/VRAM del proceso/slot activo, cache-ram 0, no context shift ni caché persistente. R3 ofrece --cache-reuse opt-in: tras prueba fría near-limit se repite el mismo prompt en el mismo servidor; extrae cached_tokens de usage.prompt_tokens_details, valida rango y contradicciones, conserva usage total, mantiene métricas frías separadas y no inventa reutilización si no hay contador. No impone mejora ni se usa para rank de perfiles. Prueba fría sigue cache_prompt=false. Un warm fallido sin incidente de recursos se registra aparte; cualquier alerta del monitor mantiene fail-closed. Nuevos tests de contadores y plan pendientes del CI exacto. Contexto 8192 y 1 slot, protección RAM/VRAM/temperatura, 180s cortos/600s local near-limit sugerido, no recompilación/descarga/cambio de motor. NO-GO 0/8, última madurez 71.77%.

## MCF-DELIVERY-001 — candidato gráfico y ensamblaje local CPU/CUDA sin recompilar motores

Se recuperó el artefacto exacto [16831409121](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49437998225/artifacts/16831409121) del CI Windows de `781e97b42f0630b5348b9873c5169843b3971ca8b1b121d14923bcbc8ead195d`: ZIP exterior 31,328,303 bytes SHA256 `0dfcd3898dda057ccfc463859c76089bde2d75e57da63796afe72fca702d4cec`; ZIP de candidato CPU interior 31,412,074 bytes SHA256 `f38f616b48c83806041f6db9fa27865d8dcd507d8cdd0e418b835be47d45462c`, CRC correcto, inventario 61 entradas MATCH y revisión exacta. Build desktop, Rust, Python, JavaScript, CPU CLI y staging del CI observados SUCCESS; las demás pruebas dependen del resultado final de CI. Se dispone del candidato gráfico CPU real, no de un mockup. Aún no es release comercial.

`tools/assemble_local.py` reutiliza ese EXE (ZIP SHA independiente y equivalencia de fuente de producto) o permite build desktop explícito con Cargo.lock, sin recompilar llama.cpp. Verifica inventarios CPU/GPU previamente aportados, los hashes de todos sus binarios, AMD64 PE y el recibo estático SM61. Copia únicamente tres DLL CUDA 12.9 instaladas y con firma válida del editor autorizado, registra hashes y prueba --version/--list-devices con PATH limitado al candidato y Windows. Conserva manifiestos separados, empaqueta y verifica el ZIP, extrae a una ubicación nueva `EVIDENCIAS/MCF_ENTREGA_*/APP`, no abre la app ni historial. Un fallo GPU preserva el candidato CPU (exit 3) si las demás fases pasan. Plan inerte por defecto, exit 2 incompleto, exit 0 candidato dual ensamblado, ninguno equivale a certificación. Sin descargas, cambios de driver o copia de pesos. WebView2, VC++ runtime y driver NVIDIA compatibles siguen siendo prerrequisitos del sistema; no se declara zero-install universal. Las DLL locales no se publican ni se certifica su redistribución. Cinco pruebas sintéticas focales PASS en Linux; Windows físico aún NO_RUN. El ensamblador no modifica la aplicación Rust/JS del commit de entrada.

Uso local con el ZIP interior de CI: `python -I -B tools/assemble_local.py --execute --expected-head <HEAD_EXACTO> --receipt EVIDENCIAS/MCF_MEGACAMPANA_R3_20261214_181452_4a6ae812 --desktop-zip <ZIP_CPU_781e97b> --desktop-sha256 f38f616b48c83806041f6db9fa27865d8dcd507d8cdd0e418b835be47d45462c`. Mantener la cuenta de LAB y datos sintéticos antes de abrir INICIAR.cmd; revisar RESULTADOS.json. No publicar ni activar comercialmente. Gates 0/8, última madurez documentada 71.77%.
