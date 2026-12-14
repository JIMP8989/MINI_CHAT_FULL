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
