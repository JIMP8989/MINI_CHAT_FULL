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
