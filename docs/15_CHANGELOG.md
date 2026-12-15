# 15 · Changelog — corte vigente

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
