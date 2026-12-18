# AGENTS.md — reglas de ingeniería de MINI CHAT FULL

## FUSION-002 · Continuidad local del 18/12/2026

Leer primero docs/OPERATIVE_CONTINUITY.md. Al reanudar, contrastar EVIDENCIAS/FUSION002/checkpoint.json, si existe, con HEAD, procesos vivos y recibos. Los donantes y sus logs quedan excluidos de Git y del producto. No ejecutar ni borrar los originales. Sin créditos de Actions, usar pruebas locales y evitar pushes que lancen workflows. Mantener la verificación SHA de cada modelo bajo reserva de lectura. El orden experimental de fuentes no autoriza memoria automática ni equivale a superar los gates semánticos.

## Corte operativo actualizado — 18/12/2026

**Antes de cualquier trabajo local o remoto, leer [docs/OPERATIVE_CONTINUITY.md](docs/OPERATIVE_CONTINUITY.md).** Este corte es posterior al relevo MEM-012 y al incremento N01. Entrada confirmada `9b0603a46021953043cc8819b0c873009403cab172499adb30e39dca18128eaa`; [CI Candidate 50226527104](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50226527104) **FAIL global** con **Python/SDLC, JS, Rust, build, CPU GGUF 8192, Desktop funcional y reinicio PASS**. Tres fallos de calidad semántica: `native_gguf_review_model_quality`, `native_encoder_prospective_quality`, `native_encoder_v3_quality`. [Auditoría de dependencias 50226527120](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50226527120) **SUCCESS**. La nota de `functional_status: PASS` no aprueba los tres gates ni la certificación física. **NO-GO comercial, 0/8 gates ACCEPTED**. Cualquier CI posterior debe inspeccionarse por SHA exacto.

**Relevo local:** ruta declarada por propietario `C:\\Users\\Javier Iván Moya\\Desktop\\MINI_CHAT_FULL` (no accesible desde este chat). La operación Codex debe verificar existencia, `git status`, HEAD, remote y cambios sin sobrescribir código, modelos, datos o credenciales. **No ejecutar reset/clean/force push ni generar otro checkout.** Reutilizar entorno existente, asegurar permisos explícitos y coste adicional cero. La guía contiene alcance implementado, compromisos neuro-simbólicos, lecciones documentadas de THUNDERSTORM y NEBULA, gates, evidencia y pasos para inspeccionar fallos específicos. **No confundir patrón transferible con código integrado o validez de otros proyectos.**

---

## Estado vigente — MCF-DIR-RELEVO-013 (16/12/2026)

**NO-GO comercial; 0/8 gates formalmente ACCEPTED.** Corte documental de relevo; no modifica código, requisitos, umbrales, modelos, lockfiles ni evaluación. Fuente de evidencia: [MEM-012, `08db388c375e15e5a5cb8eb3031a60b12dadbefd9716ead68e59101996af3051`](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/08db388c375e15e5a5cb8eb3031a60b12dadbefd9716ead68e59101996af3051); [Candidate 49970332576](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49970332576) **FAIL** y [Audit 49970332558](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49970332558) **SUCCESS**. El job Windows [154026729902](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49970332576/job/154026729902) concluyó con `functional_status: PASS` (252 comprobaciones registradas); los tres gates de calidad diferidos `native_gguf_review_model_quality`, `native_encoder_prospective_quality` y `native_encoder_v3_quality` mantienen el FAIL global. No confundir éxito funcional con aceptación del candidato. La evidencia pertenece al SHA MEM-012, no al nuevo commit documental.

- **Preservar** chat local, SQLite v5, FTS5, memoria explícita y revisión humana. Build, CPU GGUF 8192, IPC real Windows, multi-turn, cancelación, A/B/A, CRUD, reindexación, reinicio y aislamiento funcional verificados en ese job. Extracción Windows v5: 88/96 hechos (91.67%), precisión observada 100%, 0/100 negativos, cero sensibles, no fundamentados, fallbacks o errores de integración; categorías finales 88/88, crudas 30/88. PASS estricto del corpus, no garantía poblacional; v5 y todos los corpus ya inspeccionados son regresión.
- **No activar E5**: nativo Windows v2 recall@10 .74/abstención negativos .80; v3 .73/.4933 (37/75); sin filtro v3 .89/0. E5 funciona como ranking pero no acredita suficiencia. En el diagnóstico Linux independiente de candidatos v4, todos los 100 positivos tenían evidencia candidata y el mejor punto empírico con abstención >=80% dio 69/100 aciertos (21 positivos abstendidos, 10 aceptados incorrectamente), 80/100 negativos rechazados, AUROC .8844; con FAR <=5%, máximo rechazo negativo 47%. No hay umbral que cumpla el objetivo en ese experimento. No mezclar métricas entre protocolos ni confundir FAR positivo con aceptación de negativos.
- **Contradicciones:** GGUF crudo sigue sin acreditar calidad; comparador simbólico/híbrido 8/8 en matriz focal observada. Mantener propuesta revisable, sin mutación autónoma. El clasificador 3B y las ranuras de laboratorio no son dependencias aprobadas.
- **Política estructurada experimental:** 21/30 positivos y 30/30 negativos abstendidos (FAR .30); 0/175 y 0/200 consultas reconocidas en corpus v3/v4 por su cobertura cerrada. No sustituir el motor canónico ni prometer generalización.
- **Falta:** resolver o solicitar decisión explícita del propietario sobre los gates semánticos, preservar todas las obligaciones SMART vigentes, ejecutar CI de código exacto, después certificar HP OMEN físico, UX humana y aceptación G0–G7. Nada autoriza bajar objetivos, descartar memoria comercial, incorporar otro modelo obligatorio o declarar beta por defecto. No iniciar campaña física del candidato global fallido.

**Mandato canónico:** [DIRECTOR_MASTER_PROMPT.md](docs/DIRECTOR_MASTER_PROMPT.md). Las secciones que siguen son cortes históricos; sus títulos y afirmaciones de estado quedan sujetos a este relevo y a la evidencia posterior, no son instrucciones vigentes contradictorias.

## Estado vigente — MCF-MEM-012 (16/12/2026)

**NO-GO, 0/8.** Corrección focal de durabilidad: v5 regresión Linux con GGUF real 88/96 hechos, 100% precisión, 0/100 negativos, cero sensibles/evidencia no literal/fallback/errores de integración; criterio estricto PASS. Nuevo diagnóstico congelado de operación en curso 24/24 positivos y 0/24 negativos; no basta para acreditación estadística estricta. La política estructurada experimental sólo devuelve IDs con evidencia, distingue ausencia de prueba/conflicto, y permanece fuera de la recuperación y del chat: 21/30 positivos, 30/30 negativos rechazados, FAR .30; cero cobertura v3/v4. Auditoría exhaustiva de umbrales de los tres verificadores previamente entrenados: ninguno cumple simultáneamente recall y abstención en v3 o v4, tampoco FAR. Mantener FTS5, SQLite v5, aprobación humana, E5 opcional no aceptado y thresholds originales. No se añade modelo obligatorio. Windows IPC del SHA exacto y OMEN físico no acreditados; no iniciar campaña física.

[Resultados y reproducción](docs/TRACEABILITY.md#mcf-mem-012--durabilidad-y-política-de-evidencia-16122026).


## Estado vigente — MCF-MEM-011 (16/12/2026)

**NO-GO, 0/8.** MEM-010 [Windows CI](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49963794472) terminó: extracción v4 IPC real 95/96, 95/95 categorías, 0/100 negativos, cero sensibles/ungrounded/fallback; reinicio y aislamiento PASS, calidad E5 v2/v3 y NLI crudo FAIL. MEM-011: regresión logística con 5000 pares y scores GGUF reales no supera criterios; no activar. E5 v4 prospectivo .69 recall/.76 abstención/FAR .21 para el modelo escogido sólo en dev. NLI real 3B laboratorio 81/90, 28/30 contradicciones, tres falsos conflictos; nueva revisión estructurada advisory (cadena simbólica 24/30, 0/60 conflictos falsos). Extracción v5 primera evaluación focal Linux: 88/96, 1/100 negativo, FAIL. Se mantienen FTS5, SQLite, umbrales y aprobación humana. No se incorpora otro modelo al release ni se solicita campaña física. CI de MEM-011 pendiente. [Evidencia detallada](docs/TRACEABILITY.md#mcf-mem-011--verificador-supervisado-y-atributos-16122026).

## Continuación vigente — MCF-MEM-010 (16/12/2026)

Conservar main única, SQLite v5, FTS5, piso E5 .82 y RRF de producción. MEM-010 mide con GGUF reales Gap/LSMV/NQC, reranker opcional de laboratorio y juez con evidencia literal: ninguno supera simultáneamente recall, abstención y presupuesto de falso rechazo en los datos observados. No activar. NLI contrastivo y ranuras crudos FAIL; sólo se añade retractación literal advisory (sin aplicación). Extracción v4 nueva 196 casos: primer corte FAIL; corrección de clases generales y regresión v4 95/96, 0/100, 95/95 categorías; v3 112/114, 0/100, sin fallback. No llamar ciego a v4 después del ajuste. Windows IPC de este incremento pendiente, no laptop todavía. 0/8, NO-GO. Consultar HANDOFF/TRACEABILITY y recibo exacto.

## Continuación vigente — MCF-MEM-009

Consultar HANDOFF/TRACEABILITY y CI exacta. MEM-008 Windows funcional/reinicio/aislamiento PASS, calidad E5 v2 y revisión cruda FAIL. MEM-009 conserva floor .82/RRF k60, añade holdout v3 y diagnóstico aislado raw, no activa E5 si cualquiera falla. gate_frontier y alternativa tipada evaluadas con GGUF real: no aportan calidad suficiente en v3; NLI 8/18 no adoptado. Extracción mixta y filtros generales de progreso literal, revisión de duplicado no idéntico pasa a incierto sólo en producto. Separar calidad cruda, híbrida, regresión y generalización. Main única, SQLite v5, sin nuevas dependencias; FTS5, 0/8 y NO-GO. No ejecutar la laptop aún.

## Continuación vigente — MCF-MEM-008 (16/12/2026)

Consultar HANDOFF/TRACEABILITY y CI exacta. MEM-007 Windows FAIL por manifiesto SHA-256 v1 faltante después de mediciones reales; E5 v2 73/100, extracción v2 118/120 y 1/100 negativos, revisión 6/8. MEM-008 corrige manifiesto; extracción Linux real con parser Rust 120/120 y 0/100, no acredita Windows. E5 ventana 100 sin relajación, paridad Rust/Python Linux 560; v2 aún NOT_ACCEPTED, activación ordinaria requiere tres corpus, FTS5 si falla. Revisión simbólica no sustituye gate del modelo crudo. Mantener main, SQLite v5, control humano, FTS5, locks y 0/8 NO-GO; no ejecutar campaña física aún.

## Continuación vigente — MCF-MEM-006 (16/12/2026)

Consultar HANDOFF/TRACEABILITY y CI exacta. E5 canónico PASS-CI c51a4ba; holdout nuevo diagnóstico Linux abstención 31/40 (insuficiente). Corregido sombreado fixture E2E. Extracción cruda Qwen no aceptada; reglas sólo filtran/clasifican, no acreditan IA. Separar revisión simbólica y GGUF. Migración aditiva v4→v5 autorizada por requisito de lápidas de olvido: conservar tablas/IDs, no abrir con ejecutable anterior, borrar todo elimina digests; no logs sensibles, no escrituras autónomas. Mantener arquitectura, thresholds y main exclusiva; 0/8, NO-GO. Cierres anteriores históricos.

## Continuación vigente — MCF-MEM-005 (16/12/2026)
E5 anterior confirmado 511 tokens, rechazado correctamente. Nuevo fixture janusz-bit revisado con SHA exacto, contexto nativo 512, ejecución Linux real b13171; no relajar admisión o ranking. Extracción literal compacta e IPC sin cambios de persistencia, holdout y clasificación de calidad separados del flujo funcional. Consultar TRACEABILITY y CI de HEAD; Rust/Windows exactos pendientes. 0/8 gates, NO-GO. Conservar FTS5 y restricciones. Los cortes anteriores son históricos.


## Orden operativa vigente — MCF-DIR-CLOSE-005 (16/12/2026)

Leer docs/DIRECTOR_MASTER_PROMPT.md como mandato canónico, docs/HANDOFF_MAIN.md y docs/TRACEABILITY.md como estado y evidencia; los cortes inferiores son históricos. CI MEM-004 2cc850f8c25f FAIL en admisión E5; extracción GGUF 0 aceptados y fallback explícito no es éxito del modelo. Resolver focalmente, conservar seguridad, privacidad, esquema v4, test y umbrales. Cerrar el chatbot, no abrir otro laboratorio. Única main. No usar datos personales, no descargar/recompilar por defecto, no exigir cuenta especial para perfil funcional; PhysicalFull se mantiene. 0/8 gates, NO-GO.

---

> Cortes y registros históricos: no son el estado ni instrucciones operativas vigentes.
## MCF-MEM-004 — incremento de memoria (16/12/2026)

Preservar migración SQLite v4, aprobación humana transaccional, separación propuestas/recuerdos, expiración y purga de borradores, reversión explícita y calidad semántica sin regresión. No ocultar el fallo anterior de extracción real con fallback de reglas; no añadir dependencias o descargas obligatorias. [Evidencia y criterios](docs/TRACEABILITY.md#mcf-mem-004--aprobación-durable-reversión-y-evaluación-ampliada-16122026).

 


## MCF-MEM-003 — Memoria inteligente con revisión (16/12/2026)

Línea base comprobada: [9fa06c5a365b](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/9fa06c5a365b87ff83a25f8fab79e2dfef60cbc45986518d75ebda1c4c9f2e82), [Windows Candidate CI SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251878), [Dependency Audit SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251853). CI previa: Python 249 PASS/6 SKIP, JavaScript 125 PASS, Rust 89 PASS/2 ignored; inferencia real CPU, 8192, WebView2 y A/B/A. No confundir con el incremento siguiente.

Incremento IMPLEMENTED, validación CI/Windows y equipo físico pendientes. Persistencia SQLite schema 3, migración 1→2→3 y 2→3 transaccional; el ejecutable v2 debe rechazar schema 3, no abrir datos migrados con binarios antiguos. El usuario puede revisar, editar, rechazar y borrar. No se activa por defecto extracción GGUF ni recuperación densa. No hay descargas automáticas ni nuevas dependencias. 
No automatizar cambios de recuerdos ni conservar versiones eliminadas. La ruta semántica es opt-in; sólo activa tras superar la evaluación fija. No asumir que la GTX 1050 o un encoder están disponibles.


**MCF-MEM-002: mantener migración v1→v2 atómica; jamás descartar recuerdos heredados por dedup ni grabar sugerencias sin aceptación. No ampliar presupuesto de memoria por aproximación bytes/tokens; validar plantilla/tokenizador real. No añadir embeddings sin modelo y benchmark aprobados.**


## Prioridad vigente

Aplicar mandato MCF-DIR-RECOVERY-FINAL-001 como continuación exclusiva del chatbot. Revisar primero el corte vigente en docs/HANDOFF_MAIN.md y docs/TRACEABILITY.md. Diferenciar perfil funcional aislado de PhysicalFull: el primero no exige nombre de cuenta, conserva datos reales y no emite gates; el segundo mantiene condiciones formales. No reetiquetar ZIP ni repetir builds si existe candidato exacto verificado.

Lee docs/DIRECTOR_MASTER_PROMPT.md, docs/HANDOFF_MAIN.md, docs/requirements.json y docs/12_QA.md antes de cambiar código. main es baseline de desarrollo, no distribución certificada. Respeta alcance Windows/llama.cpp/GGUF/8K y operación offline. No uses secretos, historiales reales, descargas o instalaciones en equipo del propietario sin autorización. Cambios pequeños con pruebas y commits, sin reset/force push ni eliminación de historial.
## Comprobaciones
- Python: python -m unittest discover -s tests -v; python tools/check_sdlc.py.
- JS: node --check de scripts modificados; node --test tests/*.cjs (enumerar archivos si el shell no expande glob).
- Rust: desde src-tauri, cargo fmt --check, cargo clippy --locked, cargo test --locked, cargo build --release --locked. Los lints son objetivo incremental; no afirmar que la línea base ya está limpia.
- C/C++: cmake -S core -B core/build; cmake --build core/build --config Release; ctest --test-dir core/build -C Release --output-on-failure.
- C#: dotnet build clients/HardwareDoctor/HardwareDoctor.csproj --configuration Release.
- PowerShell: revisar parámetros, códigos de salida y PSScriptAnalyzer; usar LAB desechable.
## Bloqueadores
Corte 14/12/2026: candidato y quality SUCCESS en 56148f605a88aac99ef80658e3b266b584ff0523f20e9c98407b8f6e090c3661; advisory/licencias, sesión E2E y CPU 8192 acreditados en CI, no en hardware físico. Priorizar la revisión definitiva, Pascal SM61 físico, recuperación, offline/rollback, UX humana y aceptación del propietario. Consultar docs/TRACEABILITY.md y docs/CERTIFICATION_PHYSICAL.md. No usar los candidatos con datos reales hasta cierre. No relajar deny.toml ni regenerar lock silenciosamente. Cambiar SHA de lock junto con lock revisado y pruebas. No ejecutar scripts de terceros sin verificar. No introducir servicios de automatización en el release.

## Política de rama única (orden expresa del propietario)
Usar únicamente main. No crear ramas temporales, de trabajo, release ni backup. Trabajar con commits pequeños, verificación de HEAD, actualizaciones no forzadas y CI en main. Conservar historial. No confundir integración de código con aceptación comercial. Si aparece otra rama, comprobar integración íntegra antes de eliminar su referencia; nunca borrar avances no integrados.
