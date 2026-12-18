# MINI CHAT FULL

## FUSION-002 · Continuidad local del 18/12/2026

La aplicación admite una vista previa experimental de fuentes ordenadas con Qwen3 Embedding y Reranker locales. Consulta [el manual](docs/16_MANUAL.md) y [el estado verificado](docs/OPERATIVE_CONTINUITY.md). Los modelos se cargan sucesivamente en CPU a petición del usuario. Los pesos no se incluyen. El producto sigue en desarrollo sin aprobación comercial.

## Estado operativo confirmado — 18/12/2026

**NO-GO; G0–G7 0/8 ACCEPTED.** El último N01 `9b0603a46021953043cc8819b0c873009403cab172499adb30e39dca18128eaa` está publicado. [Candidate CI 50226527104](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50226527104) **FAIL** sólo en el paso agregado de Desktop GGUF por tres comprobaciones de calidad semántica; **Python/SDLC, JavaScript, Rust, build, runtime CPU, 8192, desktop funcional, reinicio y aislamiento PASS**. [Dependency audit 50226527120](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50226527120) **SUCCESS**. La arquitectura formal y el SQLite v6 ya existen, pero embeddings/reranker/NLI reales, PageRank productivo, respuesta factual verificada y calidad estadística requerida **no están acreditados**. Para ejecución local segura y aprendizaje cruzado verificable consultar [**Corte operativo y lecciones transferibles**](docs/OPERATIVE_CONTINUITY.md) y [AGENTS.md](AGENTS.md); no iniciar certificación física de un candidato con FAIL semántico.


## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

**IMPLEMENTED parcial; NO-GO; 0/8 ACCEPTED; sin certificación física.** Base exacta `00e3622181e567861cf7ad9274b3ea48a3d252630829f8a028d999250afcfb77`. [Candidate 50187723970](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50187723970) FAIL por `native_gguf_review_model_quality`, `native_encoder_prospective_quality` y `native_encoder_v3_quality`; [audit 50187723978](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50187723978) SUCCESS. No se relajan los gates ni se atribuyen resultados históricos al incremento actual.

Se integra un núcleo formal Rust de gramática bilingüe cerrada (RAM, VRAM, posesión de dispositivos y preferencias específicas), cantidades enteras exactas, modalidad, negación, cardinalidad, inferencia dirigida y Belnap; verificación explícita desde la interfaz, nunca inyección automática. SQLite v6 es derivado de notas aprobadas, con SHA-256 de migración y de fuente, historial de conocimiento de revisiones, eliminación en cascada y revocaciones que sobreviven al borrado total. El contexto actual no demuestra verdad del mundo ni vigencia histórica. RRF productivo deduplica y conserva k, pesos y filtros; PageRank multisemilla y espacio vectorial estricto están codificados, aún sin conectar al pipeline. Las sondas Qwen3 embedding/reranker y mDeBERTa ONNX reales son opt-in LAB, sin pesos disponibles ni inferencia ejecutada en este entorno.

Verificación local Linux: 78/78 JS UX (IPC simulado), 12/12 SQL SQLite 3.55.0, 9/9 contratos neuronales (validación y transporte localhost de prueba), 3/3 paridad IPC. Total 102 comprobaciones, no incluye el Rust nuevo, Desktop nativo, GGUF, ONNX real ni benchmark ciego. Los tres modelos requeridos, calibración y generación verificada permanecen abiertos. No se ha recalculado madurez. [Trazabilidad](docs/TRACEABILITY.md#mcf-neurosymbolic-master-001--incremento-n01-17122026).


## MCF-MEM-019 — extracción proposicional automática en LAB y reparación de adquisición (17/12/2026)

**IMPLEMENTED LAB; NO-GO; 0/8 ACCEPTED; ejecución GGUF nueva NOT RUN.** Base exacta `e26937d638fa5cfb3e6fc371175b3df44f9abe508d5bcaabc15b1cc642786fc4`. [Candidate 50134455404](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50134455404) FAIL por timeout de transferencia del segundo GGUF (311352044/428730208 bytes en 180 s); [job](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50134455404/job/154590143282) confirmó Python 314 tests ejecutados, Rust 145 PASS/2 ignored, build, Desktop sin modelo, CPU GGUF 8192 y aislamiento PASS. Desktop con GGUF y reinicio no ejecutados. [Audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50134455446) SUCCESS. Se amplían los límites de adquisición B y E5 de 180 a 600 s preservando SHA, tamaños, origen y resto de checks; no se relaja ningún gate.

Nuevo `tools/memory_propositional_auto.py`: ejecuta el modelo CPU LAB ya aprobado mediante el mismo lanzador autenticado de `probe_contract.py`; 80 notas y 175 consultas v3 sintéticas, sin enviar etiquetas gold o anotaciones al modelo. Extracción JSON de claves/valores literales, análisis de obligaciones contra catálogo generado, selección conservadora (sin conflictos ni evidencia parcial) y segunda verificación literal. Reporte incremental con identidad de modelo/runtime/corpus/código, latencias, candidatos, métricas por familia, inválidos separados de abstenciones; no activa memoria productiva. 12 pruebas Python focales PASS (7 nuevas, 5 previas) en Linux con simulaciones explícitas y replay previo; byte SHA del fixture confirmado. YAML parseado, Python compilado. No se ejecutó inferencia nueva ni Windows local; no acredita calidad semántica, no es revisión ciega, no se cambia la aceptación comercial. No se añade modelo ni dependencia. El informe parcial se conserva ante fallo de transporte; no reanuda automáticamente.

Reproducción local desde el repo, con rutas reales del runtime CPU atestado (incluye `trusted/cpu.json` hermano) y Qwen A fijado en `config/lab_model.lock.json`:
```powershell
python tools/memory_propositional_auto.py --runtime-dir "<ruta runtime/cpu>" --model "<ruta qwen2.5-0.5b-instruct-q4_k_m.gguf>" --out "MEM019-resultado.json"
```
Usar salida nueva; no se sobrescribe un informe anterior. Se ejecuta solo sintético en loopback, no lee la base de datos personal. Contrato CPU 8192 previo a la campaña. No usar PhysicalFull hasta resolver los tres gates existentes. El modelo de 0.5B puede no superar la tarea; no se atribuye el 97% exploratorio al modelo.

## MCF-MEM-018R-LAB — replay proposicional (17/12/2026)

**IMPLEMENTED LAB; NO-GO; 0/8 ACCEPTED.** Recibo exacto de MEM-017 v3 reproducido: 73/100 y 38/75, MRR .71167. Anotación exploratoria de 80 notas/175 consultas por una IA con gold visible; claves sobre pool completo 97/100 y 75/75, no validación ciega ni inferencia automática. Nuevo reproductor Python offline, tres unitarias locales PASS, replay Python canónico y CI del nuevo commit NOT RUN local. Sin cambios productivos, gates ni dependencias. [Detalle y próximos pasos](docs/TRACEABILITY.md#mcf-mem-018r-lab--replay-y-anotación-proposicional-exploratoria-17122026).

## MCF-MEM-017 — consulta explícita de atributos y olvido bilingüe (17/12/2026)

**IMPLEMENTED; NO-GO; 0/8 ACCEPTED.** Base exacta MEM-016 `76bf44bf59299eb9e18e75582b7d0c0081eb27d9a80d10d68a4faa5b58393249`. [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50004586496) FAIL (263 comprobaciones funcionales Windows PASS, tres controles de calidad FAIL); [Audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50004586514) SUCCESS. Estos resultados no certifican MEM-017.

La sección de memoria ofrece **Consultar atributo**: notas aprobadas con atributo explícito, sin inferencia ni inyección automática, y distinción ciudad/colonia sin inferir una ubicación de otra. Ante conflicto, pausa o falta de prueba, devuelve estado sin notas. El olvido reconoce equivalencias exactas de los dominios cerrados ya tipados (p. ej. VS Code / Visual Studio Code), con digests en el mismo SQLite v5 y verificación en propuesta, aprobación y restauración. No garantiza detectar todas las paráfrasis ni modifica el borrado total. No se añade DB, modelo ni dependencia. [Trazabilidad](docs/TRACEABILITY.md#mcf-mem-017--consulta-explícita-y-olvido-bilingüe-17122026).

## MCF-MEM-016 — evidencia conjunta y verificación de afirmaciones (17/12/2026)

**IMPLEMENTED; NO-GO; 0/8 ACCEPTED; Rust y CI del nuevo candidato NOT RUN local.** Base exacta `d3cd409e3051fe67a2e52b90e9f18efeee86402b43f403dd28697aed0aa5f92c`, única rama main. [Candidate DIR-015](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49992539704) FAIL, [Audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49992539542) SUCCESS, [Windows](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49992539704/job/154099410191) funcional PASS (261 comprobaciones). Persisten los tres gates de calidad: `native_gguf_review_model_quality`, `native_encoder_prospective_quality`, `native_encoder_v3_quality`. No transferir evidencia entre revisiones.

El lookup estructurado LAB ahora requiere todas las obligaciones de hasta tres preguntas explícitas de su gramática existente, sin entregar evidencia parcial. Se integra un diagnóstico IPC real con el mismo GGUF conversacional: pregunta+valor candidato frente a afirmación declarativa+evidencia, ambos con tres veredictos JSON y salida inválida separada de abstención. Corpus de desarrollo sintético (8 pares, 16 casos); no modifica la recuperación productiva, SQLite v5 ni los requisitos comerciales. El valor y la afirmación vienen del corpus, no se acredita su generación automática. No se añade modelo, servicio ni dependencia.

[Contrato y evidencia](docs/TRACEABILITY.md#mcf-mem-016--evidencia-conjunta-y-verificación-de-afirmaciones-17122026).

## MCF-DIR-015 — copia y recuperación de notas aprobadas (16/12/2026)

**IMPLEMENTED; NO-GO, 0/8 ACCEPTED; Rust/Windows del incremento pendientes.** Base exacta `216d2056635e30965d059807f32ac24566aaf4848ec3ad7f74b3591b48126bf2`, única rama main. [Candidate DIR-014](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49986420523) FAIL global por las tres pruebas de calidad semántica, [job Windows](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49986420523/job/154079457352) funcional PASS y [Audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49986420556) SUCCESS. No transferir estos resultados a DIR-015.
Nueva copia local JSON v1 de notas activas aprobadas y recuperación de selección explícita por la interfaz de memoria. No sustituye SQLite, no modifica configuración, no sobrescribe notas ni importa propuestas/revisiones/vectores/historial. SHA-256 de contenido y de archivo, límites y validación; comprueba identidad olvidada y colisiones dentro de transacción. El borrado total conserva su política de eliminar digests y pausar: las copias antiguas pueden contener notas eliminadas, que sólo se reintroducen por selección humana expresa. Las copias no se borran ni cifran automáticamente. [Evidencia y limitaciones](docs/TRACEABILITY.md#mcf-dir-015--copia-y-recuperación-de-notas-aprobadas-16122026). No iniciar certificación física ni distribuir aún.

## MCF-DIR-014 — vigencia de propuestas y atribución de retrieval (16/12/2026)

**IMPLEMENTED; NO-GO; 0/8 aceptados; CI del incremento pendiente.** Fuente de entrada `b4c4b7038bfa5f28a4a299e55c431b491b108edf6b8f6ffe1d89f08a93d51c9f`. Se corrige el ciclo de revisión de propuestas y se impide alta nueva por la regla de sugerencias sin opt-in vigente; la memoria manual sigue disponible. No se cambian esquema, umbrales, motores, locks ni criterios de gates. Se amplía el diagnóstico de las cuatro evaluaciones de retrieval sin nuevas inferencias ni tuning. [Evidencia y alcance](docs/TRACEABILITY.md#mcf-dir-014--vigencia-de-propuestas-y-atribución-de-retrieval-16122026). No instalar ni certificar físicamente todavía.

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

## Estado MEM-010 (16/12/2026)

**IMPLEMENTED; diagnóstico real Linux; Windows exacta pendiente; 0/8, NO-GO.** Extracción v4 congelada (196 mensajes) detectó dos falsos positivos y pérdida de hechos; corregidas clases generales de privacidad, temporalidad y actos duraderos. Regresión corregida: 95/96 hechos, 95/95 categorías finales, 0/100 negativos, cero sensibles/evidencia inventada; v3 112/114 hechos, 0/100 negativos. No equivale a generalización. Los experimentos distribucionales, juez GGUF, reranker y NLI con GGUF real no cumplen criterios conjuntos; permanecen fuera de producción. Retractación literal sólo como propuesta revisable. EdgeDriver: reintento acotado de fallos de transporte sin reducir autenticación. [Trazabilidad y resultados](docs/TRACEABILITY.md#mcf-mem-010--respondibilidad-retractación-y-extracción-v4-16122026). No iniciar campaña física.

## Estado MEM-009 (16/12/2026)

La CI MEM-008 verificó flujo funcional real, reinicio y aislamiento; fallaron sólo calidad E5 v2 y revisión GGUF cruda. MEM-009 corrige extracción en mensajes mixtos y estados transitorios, mantiene aprobación humana y trata duplicados no idénticos del modelo como inciertos. E5 sigue opcional y no se habilita si algún holdout falla; FTS5 continúa disponible. Se incorporó un tercer corpus congelado y mediciones diagnósticas sin afectar ranking de producción. Los experimentos k adaptativo, compuerta relativa y NLI no alcanzaron la calidad exigida y no se activan. [Estado y evidencia](docs/TRACEABILITY.md). 0/8 gates aceptados, NO-GO; no campaña física pendiente de la CI exacta. Extracción v3 corregida: 112/114 hechos, 0/100 negativos y clasificación final 112/112 (regresión Linux con GGUF real; Windows pendiente).

## Incremento operativo — MCF-MEM-008 (16/12/2026)

**IMPLEMENTED; diagnóstico Linux real verificado; Windows exacta pendiente; 0/8 gates, NO-GO.** Restituido manifiesto SHA-256 faltante de holdout v1 con hash original, preflight de cuatro fixtures inmutables y paridad. Extracción: 120/120 hechos, 0/100 negativos, 119/120 categorías finales, 100% evidencia literal en Linux con Qwen GGUF y módulo Rust real; 40/40 y 0/40 en v1; cinco hechos de dos mensajes multifactuales. No equivale a prueba IPC/SQLite/Windows. E5: corpus canónico y v1 PASS diagnóstico, v2 permanece Recall@10 .73 vs .75, abstención .80, por tanto NOT_ACCEPTED. Ventana 100 sin alterar 560 top-10 en diagnóstico, mejora caso sintético de 40 distractores; no cambiar coseno .82. Activación normal exige los tres corpus; el encoder rechazado deja FTS5. Únicamente fixture fijado en LAB aislado puede ejecutar diagnóstico de ciclo de vida sin acreditar calidad. Revisión simbólica de sustitución explícita, oposición y duda; GGUF crudo aún falla el par original incluso con verificación. Aprobación humana, SQLite v5 y borrado preservados. [Evidencia y ruta crítica](docs/TRACEABILITY.md#incremento-mcf-mem-008--16122026).

---

## Incremento operativo — MCF-MEM-007 (16/12/2026)

**IMPLEMENTED; verificación Windows exacta pendiente; 0/8 gates, NO-GO.** El clasificador independiente por actos explícitos conserva evidencia literal del GGUF y separa etiqueta cruda/final; amplía filtros de alcance y temporalidad sin promover fallback como IA. El gate E5 conserva coseno ≥0.82 y RRF, añade veto por identificadores, negación explícita y evidencia de precio/marca, compartido por recuperación y benchmark. Prueba real Linux + réplica Python: abstención canónica 33→36/40 e independiente v1 31→32/40, MRR/Recall sin regresión; v2 80/100 negativos pero Recall@10 .73 (menor que .75), por tanto **NOT_ACCEPTED** en diagnóstico. Nuevos holdouts congelados: 220 mensajes extracción y 200 consultas E5; se mantienen los anteriores. CI compara top-10 y métricas Rust/Python sobre los mismos candidatos. Revisión simbólica de afirmación/negación literal, no resolución automática. No añadir ONNX ni conservar vectores de recuerdos eliminados. Fuente y límites: [TRACEABILITY.md](docs/TRACEABILITY.md#incremento-mcf-mem-007--16122026).

---

## Incremento operativo — MCF-MEM-006 (16/12/2026)

**IMPLEMENTED; CI exacta pendiente, NO-GO; 0/8 gates.** Base c51a4ba50565: Windows CI E5 canónico PASS, E2E FAIL por sombreado del fixture de chat con ruta del encoder; extraction/contradicciones no aceptadas. Corrección del E2E, propuesta literal y clasificación con procedencia, filtros conservadores, pruebas congeladas 80 mensajes/160 consultas E5, revisión no vinculante y borrado/reindexación. Migración aditiva v4→v5 conserva datos e IDs; las lápidas de digest bloquean repropuestas exactas; borrar todo elimina también esos digests. No sustituir llama.cpp, no modificar umbrales canónicos ni exigir nueva campaña física. Diagnóstico Linux real E5 independiente: abstención 31/40, insuficiente. No aceptar extracción ni generalización hasta CI exacta. [Evidencia y limitaciones](docs/TRACEABILITY.md#incremento-mcf-mem-006--16122026).

---


## Incremento operativo — MCF-MEM-005 (16/12/2026)

**IMPLEMENTED; CI Windows exacta pendiente. NO-GO; 0/8 gates.** Sobre `6bbe4671b8a2182e75461253aed2dd817318f56dac6d7dff055c716e95e5faf8`. Reproducido el rechazo E5 con el GGUF real: contexto nativo 511, no 512. No se modifican umbrales ni se admite extrapolación. Nuevo fixture fijado por SHA y licencia MIT, validado estructuralmente y ejecutado con llama.cpp b13171 Linux, sólo diagnóstico; no se distribuye ni descarga en el equipo del propietario. Extracción: una única evidencia literal en salida estructurada, texto derivado de esa evidencia, sin reducir confianza ni aprobación humana. El fallback continúa separado. Holdout de 12 mensajes reporta cobertura y seguridad. Mantener FTS5 si la evaluación semántica no pasa. Se conserva evidencia funcional y se ejecuta reinicio/aislamiento aun si calidad diferida falla; no se declara PASS global ni se acepta candidato por ello.

Resultados de diagnóstico, hashes, límites y ruta crítica: [TRACEABILITY.md](docs/TRACEABILITY.md#mcf-mem-005--resolución-focal-y-diagnóstico-real-16122026). Windows/Rust, ciclo físico, CUDA y aceptación pendientes. No instalar ni repetir otra megacampaña hasta resultado exacto.

---


## Estado ejecutivo — 16/12/2026 · MCF-DIR-CLOSE-005

MEM-004 [2cc850f8c25f](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/2cc850f8c25f4f71c80a961659c095855bc8a3e23f59d66d327d28e6fb48f71b): [Candidate 49852888696](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49852888696) **FAIL** en admisión E5 durante E2E real; [Audit 49852888462](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49852888462) SUCCESS. 249 Python PASS/8 SKIP, 128 JS PASS, 102 Rust PASS/2 ignored; build, CPU real 8192, paquete, staging funcional y WebView2 smoke PASS; extracción GGUF 0 hechos, fallback explícito 1 propuesta, revisión incierta; reinicio/aislamiento final NOT RUN. No atribuir calidad semántica ni descarga verificada de artefactos. Madurez histórica 73.39% no recalculada; 0/8 gates, NO-GO.

Ruta crítica: identificar condición exacta de rechazo E5 y corregir sin relajar admisión; resolver extracción GGUF; nueva CI exacta con multi-turn/reinicio/aislamiento; congelar candidato, perfil funcional aislado en cuenta habitual y cierre formal físico G0-G7. Mantener FTS5 operativo; no instalar candidato fallido ni repetir R6/R7.3 por rutina.

[Mandato del Director General](docs/DIRECTOR_MASTER_PROMPT.md) · [Handoff vigente](docs/HANDOFF_MAIN.md) · [Evidencia exacta](docs/TRACEABILITY.md)

---

> Cortes y registros históricos: no son el estado ni instrucciones operativas vigentes.
## MCF-MEM-004 — incremento de memoria (16/12/2026)

Memoria v4: propuestas persistentes separadas de recuerdos, aprobación transaccional, restauración de versiones, comparación de vecinos y doble revisión GGUF. Evaluación fija de 200 consultas; encoder CPU opt-in condicionado a calidad. CI anterior falló en extracción real; 8192 CPU, build, Rust 97 PASS y auditoría sí acreditados. El incremento todavía requiere CI exacta; NO-GO. [Evidencia y criterios](docs/TRACEABILITY.md#mcf-mem-004--aprobación-durable-reversión-y-evaluación-ampliada-16122026).

 


## MCF-MEM-003 — Memoria inteligente con revisión (16/12/2026)

Línea base comprobada: [9fa06c5a365b](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/9fa06c5a365b87ff83a25f8fab79e2dfef60cbc45986518d75ebda1c4c9f2e82), [Windows Candidate CI SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251878), [Dependency Audit SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251853). CI previa: Python 249 PASS/6 SKIP, JavaScript 125 PASS, Rust 89 PASS/2 ignored; inferencia real CPU, 8192, WebView2 y A/B/A. No confundir con el incremento siguiente.

Incremento IMPLEMENTED, validación CI/Windows y equipo físico pendientes. Persistencia SQLite schema 3, migración 1→2→3 y 2→3 transaccional; el ejecutable v2 debe rechazar schema 3, no abrir datos migrados con binarios antiguos. El usuario puede revisar, editar, rechazar y borrar. No se activa por defecto extracción GGUF ni recuperación densa. No hay descargas automáticas ni nuevas dependencias. 
- Análisis GGUF en el mismo proceso de inferencia, después de guardar el turno; máximo 3 propuestas con evidencia literal; se serializa para no competir por el motor, cancelable.
- Comparación GGUF no vinculante y revisión explícita con copia anterior fuera de FTS, borrable. Consolidación no destructiva por grupos léxicos.
- Encoder E5 GGUF multilingüe opcional 384d, CPU, 512 MiB de archivo máximo, 2 GiB de RAM/commit libres mínimos. Se evalúa 50 consultas antes de activar RRF; cosine scan exacto SQLite BLOB, sin sqlite-vec/ONNX ni descarga. Fallback FTS5. CI usa un fixture de encoder fijado por SHA-256 exclusivamente en laboratorio temporal; pendiente resultado real. No se incluye en el paquete ni se descarga en el equipo del propietario.


## MCF-MEM-002 — Memoria inteligente local v2 (15/12/2026)

Base exacta `5d241308480b708eef1192f64f5570cc44ad9db6bef4e19e25f640097ed123a5`: [Candidate 49730013901](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49730013901) y [Audit 49730013912](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49730013912) SUCCESS (CPU, WebView2, memoria y LAB aislado); [CPU histórico](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49730013901/artifacts/16968591582). No transferir PASS al incremento.

**IMPLEMENTED / pendiente nueva CI:** SQLite v2 normalizada, FTS5 Unicode61 + BM25 y prioridades, migración atómica que conserva todos los UUID/textos/alcances/duplicados v1, 2000 notas / 512 KiB / 1024 bytes por nota, categorías, importancia, deduplicación conservadora sin sobreescritura, revisión de similitud y fusión explícita transaccional, sugerencias offline opt-in desde mensajes del usuario sin guardar automáticamente, búsqueda por relevancia, registro acotado de usos por operación/chat/turno sin duplicar contenidos. Recuperación en cada solicitud con máximo 32 candidatas y 600 tokens adicionales de memoria medidos por plantilla y tokenizer del GGUF; no desplaza historial, salida ni margen. Pausa/borrado preservan control del usuario. No embeddings, modelo adicional ni dependencias nuevas; no extracción LLM automática ni clustering periódico. No afirmar recuperación semántica, borrado forense o aceptación física.

Pruebas locales: SQLite 3.55.0, 5 regresiones de esquema FTS5 (incluidas integridad, Unicode, VACUUM, cascada, rollback y borrado observable), suite Python 252 PASS/3 SKIP, JS 125 PASS/0 FAIL; ver CI para el resultado nativo definitivo. Rust y nueva E2E Windows/GGUF se ejecutan en CI exacta; no disponibles localmente. Mantener 0/8 gates y NO-GO formal. El binario anterior no abre v2: antes de actualizar datos normales validar candidato exacto en LAB y conservar copia previa deliberada del archivo personal con la app cerrada; no copiar automáticamente datos privados ni restaurar versiones borradas. Los cortes históricos debajo no son instrucciones vigentes.


## Situación vigente — recuperación focal MCF-DIR-RECOVERY-FINAL-001

**Base verificada:** `252162fea9e3ac80bb4b43dda60fe4d1bcd2578c2298e11907073a93b8ddce55`, única rama main. [Candidate 49702684900](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49702684900) y [Quality 49702684902](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49702684902) SUCCESS. Logs Windows: 245 Python PASS/1 SKIP, 117 JS PASS, 85 Rust PASS/2 ignored (447 PASS de estas tres suites); CPU real 8192 (8144 entrada + hasta 16 salida + 32 margen), E2E WebView2, zoom 200%, alternancia A/B/A y reinicio con memoria persistente y borrado/readback PASS. [CPU 16956094235](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49702684900/artifacts/16956094235): ZIP interior 31,499,269 bytes, 61 archivos, SHA-256 `6de923032b41ffb800af68c6cf4842e946174cf533f995914954e52215a500bd` MATCH según CI; no descargado/rehasheado en este entorno. No GPU física ni aceptación del propietario.

**Incremento MCF-DIR-RECOVERY-FINAL-001:** selección de memoria por alcance Siempre/Por coincidencia (léxica, explícita y compatible con notas anteriores); búsqueda, capacidad UTF-8 en tiempo real, Recordar desde el mensaje del usuario sin auto-guardar, conteo de notas realmente insertadas en Budget, restablecimiento de generación. Nuevo arranque funcional aislado por UUID en cuenta Windows normal, verificación independiente de SHA/HEAD, marcador LAB, reanudación y revalidación de payload, sin compilar ni descargar modelos. CI incorpora staging y E2E sobre este perfil con ruta Unicode y espacios; prueba ausencia de datos normales. No cambia gates PhysicalFull ni seguridad de datos. Los nuevos resultados Windows/Rust/GPU son NOT_RUN hasta confirmación por SHA.

**NO-GO comercial.** La prueba funcional puede prepararse sin una cuenta especial; consulta [perfil funcional](docs/R8_FUNCTIONAL_PROFILE.md). Las entradas posteriores documentan revisiones históricas y no son órdenes vigentes de instalación. El nuevo candidato debe proceder de su propia ejecución exitosa de CI.

## MCF-MEM-001a — Corrección del guion E2E (15/12/2026)

La CI del SHA `09a42394bad059221155e3075e3548ce92a65034d71e1233dae766380f636b2e` confirmó 85 Rust PASS / 2 ignored, build Windows, dependencia/licencia, paquete y verificación de instalación, Desktop smoke (incluido zoom 200% y memoria CRUD), inferencia CPU real con 8192. El paso multi-turn se detuvo en `advanced_controls_disclosed`: al abrir Generación directamente, el panel quedó abierto intencionalmente, y el guion antiguo pulsó el resumen cerrándolo. No se llegó a alternancia A/B/A ni al restart. El nuevo guion comprueba apertura directa, cierre si ya está abierto y reapertura explícita; no modifica binario, motor ni comportamiento de producto. La CI exacta de este ajuste debe completar la pareja A/B/A y reinicio. [Candidato CPU previo](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49700685002/artifacts/16955820887): ZIP interior SHA256 `80112c1f48bd95d32e358aada7ad668bcf48c01a1897aaf4d0488513f9b69297`, 31,499,269 bytes, 61 archivos, CRC e inventario MATCH, revision exacta anterior, no certificado. [CI anterior](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49700685002), [Quality SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49700684938), [capturas](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49700685002/artifacts/16955816526).

## MCF-MEM-001 — Histórico previo a v2 (15/12/2026)

Alcance histórico v1: exclusivamente el chatbot GGUF Windows nativo. Memoria personal en SQLite separado del historial, con notas explícitas, edición, pausa, borrado individual y borrado total. Se recupera con cualquier modelo admitido y se incorpora a la copia del último mensaje antes de tokenizar. Sin extracción automática ni dependencia cloud. Hasta 32 notas, 1024 bytes/nota y 4096 bytes totales; las notas y la respuesta comparten la ventana contextual real. Generación, presets y parámetros accesibles directamente; se corrige la primera pantalla en altura reducida/zoom 200%. El diseño es propio, no una réplica de KoboldCpp o LM Studio.

**Evidencia de entrada:** [Candidate 49696945153](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49696945153) falló en `zoom_200_first_run_action_not_clipped`; CPU real 8192 y prueba de 8144 tokens de entrada + 16 salida + 32 margen PASS. [Quality 49696945085](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49696945085) PASS. No trasladar esta prueba a un nuevo commit. Local: 117 JS PASS, 243 Python PASS + 3 SKIP Windows, SDLC estructural PASS. Rust, nueva E2E WebView2 (incluye memoria y alternancia/reinicio) y GPU física requieren acreditación. No se autoriza instalar el candidato R7.3 como si contuviera esta revisión. Ver [manual](docs/16_MANUAL.md) y [revisión](docs/TRACEABILITY.md#mcf-mem-001--chat-y-memoria-personal). 0/8 gates, NO-GO.

## MCF-REF-001 — Referencias aplicadas (15/12/2026)

Nuevo panel de fuentes locales: busca texto UTF-8 elegido explícitamente, revisa extractos por archivo/líneas e insértalos en el borrador. No envía ni ejecuta documentos automáticamente. Perfiles de generación Precisión, Equilibrado y Creativo en opciones avanzadas. Mantiene Tauri, SQLite, llama.cpp, contexto mínimo 8192 y operación offline. **No incluye OCR, recuperación vectorial o GraphRAG, navegación, agentes autónomos ni sandbox.** [Revisión individual de referencias y decisiones](docs/REFERENCE_CAMPAIGN.md), [registro de fuentes](config/reference_campaign.lock.json). Los nuevos cambios requieren acreditación Windows/física exacta; no alteran la matriz 73.39% ni los 0/8 gates.

## Estado vigente — R7.3 / R8 (15/12/2026)

**Candidato dual CPU/GPU obtenido físicamente. NO-GO comercial; 0/8 gates aceptados.** Matriz técnica reconciliada: **73.39% (2275/3100)**, incorpora la recalificación histórica R09 50→75 de R6; no representa un incremento causado por el empaquetado R7.3. R08 permanece 50. Las cifras anteriores son cortes históricos.

- Candidato local: 585,779,512 bytes, 35 entradas reportadas, SHA-256 `aa7058386066d96853db627dcf8f80971f61ac6b40a4d305f665af0873d462a9`; no activado.
- Fuente de ensamblaje: `0f74dc63a27f06968fc164136aa87a333ea7c50a0402d83b7804da9f30919cf4`. EXE histórico CI: `dd07e752a52124d0206e73429cfeeed4cf007e4168a2613c1e850c8aff037b39`; no alterar VERSION.json ni atribuirle una CI nueva.
- Evidencia R7.3: ENVIAR_R73.zip, SHA-256 `01b0e08e81981c568f6e7f7110df9805e5a5fed465d592a0f0f5222453979818`, 5 entradas, CRC correcto. Logs CPU/GPU AMD64 revisión 88405c1; GTX 1050 reconocida. CUDA 12.9.2 (cudart 12.9.79 y cuBLAS 12.9.2.10), DLL NotSigned admitidas por procedencia de archivos oficiales verificados, no por firma de editor. Nuevas DLL distintas de R6: inferencia Desktop aún pendiente.
- **Próxima acción:** [R8 — runbook de validación del producto](docs/R8_DESKTOP_E2E.md) y [seguimiento #4](https://github.com/JIMP8989/MINI_CHAT_FULL/issues/4). No repetir R6/R7.3 ni descargar CUDA/modelos, reconstruir motores o lanzar Actions. El ensamblador original de main conserva su política de firma; R7.3 se ejecutó con el orquestador externo, que debe conservarse. La actualización documental no sustituye los binarios ni constituye una nueva release.


**R5 — 15/12/2026:** corrección LF/CRLF integrada, prueba explícita de catálogo NVIDIA y modo GPU-only implementados; CPU R3 histórico conservado sin repetir inferencia en este modo. CI exacta del nuevo HEAD y catálogo físico aún pendientes; no ejecutar una campaña completa antes de revisión. La CI de entrada 2672a7c obtuvo **405 PASS**, 0 fallos, 1 skip y 2 ignored. [Evidencias, regresión intermedia y ruta crítica](docs/TRACEABILITY.md#r5--recuperación-física-focalizada-15122026). **0/8 gates, NO-GO.**

**Actualización ejecutiva 15/12/2026 — INT-003 / RFC019 + arranque seguro:** revalidación de CI exacta de entrada `e1bce9b865488a8592f4a8b4e3a211ee6c1b1e6e1fd65d53593ed0feccd30285`: [candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052869) y [quality](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052905) SUCCESS, **372 PASS**, 1 Python SKIP, 2 Rust ignored, 0 FAIL. Se descargó y verificó el [ZIP CPU de entrada](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052869/artifacts/16912887254) (61 archivos, SHA-256 `3a46ea8372d75e8dec28dfb4f4dd5aa41c549c8ce66e97ccdba0a13466431a37`), SBOM y 49/49 capturas nativas. No es el candidato del incremento siguiente. La nueva corrección confirma acuses perdidos sólo por lectura local exacta y protege rutas/recibos de certificación contra redirecciones. Regresión local combinada con Mega: 220 Python + 104 JS + 1 C PASS, 3 SKIP; CI exacta del incremento requerida. RFC019 durabilidad antes de commit, GTX1050 real, UX humana, offline/rollback y aceptación siguen abiertos. **71.77%, 0/8, NO-GO**. [Detalle y evidencia](docs/TRACEABILITY.md#int-003--rfc019--mcf-dir-physical-close-001--revisión-ejecutiva-15122026).

**IA conversacional local para Windows · OBSIDIAN PREMIUM · 0.1.0 candidato**

Aplicación independiente de NEXUSAGENT, diseñada para HP OMEN i7-7700HQ AVX2, RAM 16 GiB y GTX 1050 4 GiB Pascal. Un motor llama.cpp, modelos GGUF seleccionables, contexto efectivo mínimo 8192, historial SQLite, operación local. Sin nube obligatoria, API de pago, Docker, WSL, Ollama, Electron ni Node residente.

## Estado real — 15/12/2026


**Entrada física automatizada MCF-DIR-PHYSICAL-CLOSE-001:** el [maestro único](scripts/certification/MCF_BACKEND_MASTER.ps1) ofrece Mega (regresiones, fixtures, R3 real, recuperación verificable de candidatos Actions, ensamblaje y preparación formal), Readiness y LocalR3. [Inicio y permisos](docs/CERTIFICATION_PHYSICAL.md#mcf-dir-physical-close-001--entrada-operativa-automatizada). Mega no abre la app real en la cuenta habitual ni crea recibos; PhysicalFull conserva el protocolo formal LAB. Sin nuevos motores, dependencias o ramas.


| Indicador | Resultado |
|---|---|
| Rama autorizada | main (única) |
| CI histórica verificada (MCF-UX-002) | `3b1e9f1eb85c842c4356ae523addcb004aa9775c503012263a6c180743d3f6b4` |
| Madurez técnica ponderada | **71.77% (2225/3100)** |
| Tests automatizados de MCF-UX-002 | **354 PASS**, 2 Rust ignored, 0 FAIL en suites |
| Desktop real WebView2 | 108 checks sin modelo, 171 con GGUF, 15 reinicio (solapan) |
| CPU GGUF | PASS, 8192 contexto, 1 slot, 8144 tokens entrada al límite |
| Build/audit/SBOM | SUCCESS |
| Gates formalmente aceptados | **0/8** |
| Estado comercial | **NO-GO** |

[CI exacta y artefactos MCF-UX-002](docs/TRACEABILITY.md). Los resultados pertenecen al SHA citado, no automáticamente al HEAD documental posterior. [Rutas canónicas locales, modelos y evidencias](docs/CERTIFICATION_PHYSICAL.md#rutas-canónicas-del-operador-windows) y [sincronización segura](docs/14_RUNBOOKS.md#sincronización-segura-de-main). No se versionan pesos GGUF ni evidencias locales; se conserva el protocolo físico y la cuenta LAB.

**Corte histórico CI exacto MCF-KCP-001:** f97922cc1d3cbf420a45f92f4209be9befb088a921270d4473e2a9bc90199d38. [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49421050683) (job 152121247548) y [quality](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49421051584) SUCCESS; 116 Python + 83 JavaScript + 69 Rust + 1 CTest = **269 PASS**, 0 FAIL, 2 Rust ignored. WebView2 103/158/14 checks PASS (solapados); build, CPU GGUF 8192, instalación y reinicio PASS. ZIP interno 31,411,909 bytes, 61 archivos, SHA-256 `61c18d7c21c6bca8f5ccc2644883ac3f6b774adbbe2b09f3d82e1d2b9e3cf244`, MATCH, publisher_verified=false; [artefacto CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49421050683/artifacts/16824442529). No es certificación física ni release comercial.

CI Windows no acredita hardware del propietario. GTX1050 física, crash/recuperación física, offline/rollback, UX humana y G7 pendientes. Guardados no confirmados conservan copia volátil, no recuperación garantizada ante cierre abrupto; RFC019 propuesto.

## MCF-UX-002 · Experiencia conversacional local — 15/12/2026

Se conserva OBSIDIAN PREMIUM; se reorganizan Biblioteca/Archivos/Carga/Ajustes, conversación y acciones por mensaje, temas, escalado, foco y estado distinguible. Selección de GGUF por lista filtrable, admite pegar rutas Windows entre comillas y Unicode; no inicia carga por seleccionar. Progreso nativo sólo cuantitativo durante hash, indeterminado durante otras etapas; presupuesto y métricas se reinician al cambiar conversación/modelo/turno; sin números ficticios. Sin dependencias residentes, permisos IPC ni cambios al motor.

**CI exacta de entrada MCF-KCP-006:** `b4c59a32193145e2c4edacd2592eb240912b18469bca78c2a7d9923c70764bef`, [Candidate 49593958302](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958302) (job 152718723185) y [Quality 49593958294](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958294) SUCCESS. 180 Python + 87 JS + 78 Rust + 1 CTest = **346 PASS**, 0 FAIL, 2 Rust ignored; WebView2 103/161/14 checks PASS (solapados), CPU GGUF 8192, instalación y reinicio PASS. [ZIP CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958302/artifacts/16905454623) interno: 31,422,314 bytes, 61 archivos, SHA-256 `211d23ec6f1ccf1350ff13813f03523d3efed4f041fea02f3adf2b210b77cebb`. [Capturas nativas de esa revisión](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958302/artifacts/16906289540). No trasladar esta evidencia al nuevo SHA.

**Regresión local del incremento:** 95 JS PASS, 177 Python PASS / 3 SKIP Windows (180 ejecutadas), 0 FAIL. Los fixtures de DOM no equivalen a WebView2 ni IA real. La suite WebDriver existente se amplía para navegar las secciones, comprobar foco, filtrado sin cambio de identidad, progreso/contexto y ausencia de métricas obsoletas; el recorrido físico CPU/GPU comparte verificaciones de catálogo y presupuesto. La CI exacta de MCF-UX-002 se verificó posteriormente: 354 PASS, E2E 108/171/15 y CPU 8192 en el SHA `3b1e9f1eb85c842c4356ae523addcb004aa9775c503012263a6c180743d3f6b4`; consultar la evidencia de trazabilidad. **71.77% (2225/3100), 0/8 gates, NO-GO.** Mantener candidatos previos como evidencia histórica; exigir CI exacta de cualquier revisión posterior y aceptación física/humana.

## MCF-KCP-006 · Auditoría y consolidación de integridad backend — 15/12/2026

**CI exacta de entrada MCF-KCP-005:** `9ff68f37659125e44c7f81178b73dcdca22f6b7653303337b79152951c6dd66c`, [Candidate 49589896718](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49589896718) (job 152704094469) y [Quality 49589896973](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49589896973) SUCCESS. 176 Python + 87 JS + 71 Rust + 1 CTest = **335 PASS**, 0 FAIL, 2 Rust ignored. WebView2 103/160/14 checks PASS (solapados), CPU GGUF 8192, alternancia A/B/A, reinicio, instalación, build y auditoría PASS. [Artefacto CPU 16904433058](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49589896718/artifacts/16904433058); ZIP interno 31,417,283 bytes/61 archivos, SHA-256 `a9e3c7806bf5bc11fe0c5efedb0a410932564fe59420194954c59aa338837290`, MATCH, publisher_verified=false. No transferir automáticamente al nuevo SHA ni a hardware físico.

| Frontera | Corrección | Evidencia / pendiente |
|---|---|---|
| HTTP SSE → Rust → IPC | MIME, identidad estable, objeto, índice y cardinalidad, finish único, uso una sola vez posterior al finish y previo a DONE, coherencia con tokenización, texto visible, límites | 30 vectores sintéticos comunes (2 admitidos, 28 rechazados); Rust y GGUF CI del nuevo SHA requeridos |
| Python LAB → servidor | Mismo contrato estricto para probe real; parser diagnóstico legado sin certificación conservado | 30/30 vectores PASS Python; probe real del SHA pendiente |
| GGUF → proceso | Reserva de archivo Windows read-share desde antes de validar/hash hasta descargar; no abrir dos motores | Prueba Rust Windows de escritura/rename denegados y lectura permitida; E2E real pendiente |
| SQLite → historial | Validación de tabla ordinaria, trusted_schema OFF, límites bytes antes de materializar columnas, validar turnos al leer, append no sobreescribe título | Pruebas Rust de filas inválidas, vista impostora, renombrado/append; check IPC nativo sobre DB desechable |
| Recepción upstream | Extracción opt-in segura, íntegra y separada a EVIDENCIAS, no ejecutar | **400/400 verificados y materializados**, 33 repos, 365 fuentes y 35 licencias, 10,804,396 bytes; recibo y hash por archivo |

**Regresión ejecutada en entorno de desarrollo:** 180 Python ejecutadas (177 PASS, 3 Windows SKIP), 87 JavaScript PASS, 0 FAIL; SDLC 16 familias/19 requisitos PASS. El corpus se cuenta como subcasos de una prueba por lenguaje, no como requisitos nuevos. No se ejecutó Rust, WebView2 ni CUDA física en este entorno; se conserva el pipeline Windows canónico. El contrato de proveedor se fijó contra [server-task.cpp del runtime exacto](https://github.com/ggml-org/llama.cpp/blob/88405c1afe4557e6e90e078650d94d61a3a568aa/tools/server/server-task.cpp), [SQLite pragmas](https://www.sqlite.org/pragma.html) y [Win32 CreateFileW](https://learn.microsoft.com/windows/win32/api/fileapi/nf-fileapi-createfilew).

**Reproducir intake completo (PowerShell, desde la carpeta canónica, con ZIP original descargado):**

```powershell
$Py = (Get-Command python.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
& $Py -I -B tools/certification/audit_upstream.py --archive "$HOME\Downloads\NEBULA_UPSTREAM_SCRIPTS_400.zip" --materialize
if ($LASTEXITCODE -ne 0) { throw "Intake no confirmado" }
```

Crea exclusivamente `EVIDENCIAS/MCF_UPSTREAM_ORIGINALS_<uuid>/`, conserva nombres y licencias y re-lee 400 hashes; `SOURCE_RECEIPT.json` se emite al completar. No modifica el checkout, runtime, modelos ni datos del propietario; una carpeta incompleta carece de recibo. Los originales no se incorporan indiscriminadamente al EXE ni se ejecutan: permanecen 12 entradas vendor revisadas e integraciones propias. No se modifican los permisos IPC, el motor fijado, el esquema versionado ni las dependencias.

**Ruta crítica:** cerrar candidato y quality del nuevo commit con E2E nativo; reusar CPU/GPU existentes si los inventarios coinciden y ejecutar campaña física canónica, validación GTX1050, crash/recuperación, offline y rollback, UX humana y G7. Persistencia de pendientes sólo volátil (RFC019 pendiente); reserva GGUF no garantiza autenticidad del editor ni protección de kernel/directorios. Madurez **71.77% (2225/3100)**, **0/8 gates**, **NO-GO**. No cambiar puntuación por subcasos ni aceptar gates sin evidencia.

## MCF-KCP-005 · Integración de catálogo, carga y 400 fuentes upstream

CI exacta de entrada: `eafecca75138712cf08f57f7c7e8ff786412ef11cb7dc24cd1050d63821793e5`, [Candidate 49464246435](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49464246435) y [Quality 49464246414](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49464246414) SUCCESS. Job 152268635621: 168 Python + 83 JavaScript + 69 Rust + 1 CTest = **321 PASS**, 0 FAIL, 2 Rust ignored. Build Windows, CPU GGUF 8192, desktop real, reinicio, instalación y auditoría PASS. [Artefacto CPU temporal 16843557977](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49464246435/artifacts/16843557977); ZIP interno 31,412,877 bytes/61 archivos, SHA-256 `649576f04f1bd2bbb02e31b96b6b3b8375df0dd7b5ff116f5073fc1d34061600`, MATCH, publisher_verified=false. No transferir estos resultados a la revisión nueva.

- **Admisión de un solo GGUF:** el loader fijado puede abrir shards automáticamente (split.count UINT16). El contrato de identidad MCF sólo cubre un archivo; se rechazan split.count/no/tensors.count y general.type explícitamente distinto de model antes de sustituir motor. Los estimadores comparten admisión seleccionada; catálogo muestra motivo. No inferir tipo embedding/rerank por nombre: la compatibilidad de arquitectura continúa bajo autoridad del runtime. Un archivo auténtico independiente sin general.type sigue admitiéndose si satisface contratos. Una política estricta rechaza incluso metadatos split de un único shard; soporte multifichero requiere identidad y capacidad de la familia completa.
- **Canal Tauri de carga:** seis etapas nativas, UUID por operación, progreso SHA-256 observado y acotado (cada max(64 MiB, tamaño/100) o final); sólo bytes leídos, no porcentaje GPU/carga. No anunciar modelo listo hasta retorno IPC Ready. Ignorar mensajes obsoletos, inválidos o duplicados; preservar cancelación. Se actualizan todos los consumidores nativos, pruebas y contrato. La interfaz sigue mostrando la etapa aunque sea indeterminada.
- **Intake upstream:** se fijan ZIP aportado y manifiesto por SHA-256, 33 repositorios/revisiones, 365 fuentes/config y 35 licencias, 10,804,396 bytes de originales. Se comprueban SHA-256, Git blob SHA-1, ruta, tipo, tamaño, totalidad y ausencia de duplicados/extras; no extraer ni ejecutar código del ZIP. Disposiciones por repositorio indican política de reutilización, no revisión funcional de todos los archivos. Se mantiene vendor de 12 entradas de campañas anteriores. No se altera licencia ni lock de runtime, ni se añaden dependencias residentes.

Regresión local MCF-KCP-005: **173 Python PASS / 3 SKIP**, 87 JavaScript PASS, SDLC 16 familias/19 requisitos PASS; auditoría del ZIP original 400/400 MATCH. Rust/Windows y E2E nativo modificados pendientes de CI del nuevo SHA. Madurez conservada 71.77% (2225/3100), 0/8 gates, NO-GO.

Consulte [reutilización y origen](docs/REUSE_ENGINEERING.md), [contrato IPC](docs/10_API.md) y [lock de intake](config/upstream_intake.lock.json).

## MCF-KCP-004 · Corroboración y regresión upstream

CI exacta de entrada: `41edc90b97656914cadf7b16dff0794350225e97dcdcf345a0da39e55b581ffc`, [candidate 49450819139](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49450819139) y [quality 49450819010](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49450819010) SUCCESS. Log job 152223525538: 157 Python + 83 JS + 69 Rust + 1 CTest = **310 PASS**, 0 FAIL, 2 Rust ignored; build, CPU GGUF 8192, WebView2 real, reinicio, instalación y auditoría PASS. ZIP CPU [artefacto 16838585775](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49450819139/artifacts/16838585775) interior 31,412,707 bytes, 61 archivos, SHA-256 `bb30854c3f34b887eb6d652bb6837b6bae4d0c15dad6a10e5ed2a1c77ec36676`, MATCH, publisher_verified=false. No es release ni certificación.

MCF-KCP-004 conecta dos extracciones adicionales de fuentes revisadas a los flujos existentes: Lemonade `check_regression` / `bench_models` / `THRESHOLDS` originales (sólo funciones puras), y el generador `_write_gguf` original de llama.cpp para fixtures hostiles. El manifiesto de 12 entradas preserva licencias, origen y SHA-256. Sin nuevas dependencias.

- R3 ahora contrasta el log nativo y la telemetría JSONL con el recibo antes de que el gate de Lemonade declare PASS: capas, buffers CUDA0, actividad durante generación, RAM/commit, VRAM, identidad del dispositivo, picos y archivos runtime; exige hashes de los tres artefactos para evidencia anterior. Mismo parser compartido con medición física; log limitado a 32 MiB y telemetría a 8 MiB. No es autenticación independiente ni atribución VRAM exclusiva al proceso.
- Se comprueba que tokens reales / duración equivalgan a la tasa extremo a extremo; muestras de diferente cardinalidad no son comparables. Decodificación desconocida produce PARTIAL, no PASS completo.
- Contra baseline explícito y compatible de tres muestras frías, Lemonade alerta caída de tasa decode ≥5% (WARN) o ≥15% (CRITICAL), TTFT +10% (WARN), y Chimera conserva su comparación de medianas. No confundir TTFT y velocidad prefill. Sin métrica disponible se abstiene; cambio de inventario de binarios excluye la comparación.
- Los adversarios GGUF originales: rango 1,000,000, producto de dimensiones que desborda uint64 y offset uint64 máximo, se ejecutan contra el auditor MCF con stdlib. También se alinean límites de nombre tensorial con Rust (menos de 64 bytes UTF-8, sin NUL).

No se cambian motor, binarios, interfaz, drivers, modelos, esquema SQLite, permisos ni campaña física canónica. El usuario obtendrá el análisis adicional sin recompilar servidores.

Regresión local del incremento MCF-KCP-004: 168 Python ejecutadas (165 PASS, 3 SKIP dependientes de Windows), 83 JS PASS; SDLC 16 familias / 19 requisitos PASS. Sin Windows/CUDA físico ni CI del nuevo commit acreditados todavía. Madurez 71.77%, gates 0/8, NO-GO.

## MCF-KCP-003 · Extracción directa e integración upstream (R3)

Se incorporan fuentes reales, no sólo patrones: [manifiesto de procedencia](tools/certification/vendor/manifest.json) con 10 entradas, commits, blobs, SHA-256 y licencias. Cinco scripts originales (KoboldCpp/llama.cpp: comparador SPEED-Bench y dos utilidades GGUF; Lemonade: gate GPU; Chimera: diff de tiempos), más el módulo de formato extraído de SPEED-Bench y los cuatro textos de licencia. Tres scripts se ejecutan desde las herramientas de LAB, sin nuevas dependencias residentes. Los dos de GGUF son herramientas opcionales, no se ejecutan automáticamente.

R3 genera `UPSTREAM_REVIEW/REVIEW.json` y logs al finalizar, incluidos en su índice de SHA-256. El gate independiente de Lemonade exige evidencia GPU positiva y no oculta un ensayo fallido; el comparador auténtico de KoboldCpp compara latencia y tasa de decodificación sólo para cargas equivalentes; Chimera compara medianas de tres muestras con una campaña anterior equivalente. No diagnostican rendimiento físico sin observaciones reales ni aceptan gates. Ver [procedimiento](docs/CERTIFICATION_PHYSICAL.md#direct-upstream-review-mcf-kcp-003).

**Última CI exacta anterior a MCF-KCP-003:** `f23c5ae85806e25309bceda44746a962e9594e58649d05a0f9686185856d85b9`, [candidate 49439948127](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49439948127) y [quality 49439948180](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49439948180) SUCCESS: 147 Python + 83 JS + 69 Rust + 1 CTest = **300 PASS**, 2 Rust ignored. Build, instalación, CPU GGUF auténtico 8192, desktop real y persistencia SUCCESS. Madurez documentada 71.77%, 0/8; CI del nuevo incremento y certificación física independientes. Pruebas locales de MCF-KCP-003: 154 Python PASS/3 SKIP (incluyen 10 casos nuevos), 83 JS PASS; SDLC 16 familias/19 requisitos PASS.

## Prioridad P0 · MCF-KCP-001

Transferencia de patrones de KoboldCpp mediante implementación propia: sugerencia explícita de capas híbridas F16 según RAM/commit/VRAM libre, reserva adicional de 256 MiB y barrido físico que distingue offload parcial de completo (bloques + capa de salida). Se conservan el motor llama.cpp y las licencias existentes; no se incluye código AGPL. Véase [matriz de transferencia](docs/REUSE_ENGINEERING.md). Resultado local de este incremento: 115 Python PASS/1 SKIP, 83 JavaScript PASS, checker SDLC PASS. Rust y Windows CI de MCF-KCP-001 posteriormente SUCCESS; inferencia GPU física y aceptación del propietario pendientes; no se actualiza la madurez por código nuevo.

## Prioridad P0 · Megacampaña R3

Nuevo ejecutor integrado [runtime_r3.py](tools/certification/runtime_r3.py), sin descargas, instalación o recompilación. Plan por defecto; ejecución sólo por consentimiento explícito con HEAD y hashes independientes de los servidores ya compilados. Reutiliza probe auténtico y monitor de la campaña existente: CPU y CUDA 8192, offload exacto y buffer CUDA0, perfiles completo/parcial, tres repeticiones, opción de comparación de hilos/batch/KV, A/B/A cuando existe fixture B. Registra logs, muestras y SHA en `EVIDENCIAS/` ignorado por Git. Si falta B preserva A sin certificar. Local R3: 124 Python PASS/1 SKIP Windows, 83 JS PASS y checker SDLC PASS. CI de esta nueva implementación y ejecución física aún pendientes. Consultar [procedimiento](docs/CERTIFICATION_PHYSICAL.md).

**CI exacto R3 de entrada:** `d4abf79f93328f6de62048449f70a0532859c70de8327e847dbe5dd3de5aed26`: [Candidate 49424747613](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49424747613) y [Quality 49424747523](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49424747523) SUCCESS. Job 152134078466: Python 125 ejecutadas, JavaScript 83 PASS, Rust 69 PASS/2 ignored, CTest 1 PASS, build Windows, staging, CPU auténtico 8192, WebView2 con A/B/A y reinicio SUCCESS. No se transfiere este resultado al nuevo código.

**Incidente físico R3, 14/12/2026:** fuente y revisión fijada PASS, ambos GGUF (24 bloques, N+1=25) PASS, runtime CPU y sus ocho archivos observados PASS. Los dos archivos de evidencia aportados coinciden con sus SHA en RESULTADOS. GPU estático: inspector PowerShell exit 1 sin stderr preservado; observación NVIDIA: error genérico; CPU: reserva RAM/commit insuficiente sin valores registrados. No hubo inferencia ni certificación. No se ha probado causa raíz exacta de los dos primeros errores.

**R3-HOTFIX-001:** llama directamente a nvcc.exe y cuobjdump.exe de CUDA 12.9, con nombre de DLL relativo y logs stdout/stderr, sin PowerShell para SM61; conserva verificación del ejecutable y DLL observada. Aísla PSModulePath de Windows PowerShell 5.1, codifica comandos Unicode y mantiene firma NVIDIA válida en ruta fija. Control de listener IPv4 por GetExtendedTcpTable (mismo criterio que Rust) sin CIM. Registra memoria/commit inicial y por perfil; admite espera explícita de 0–300 s sin liberar recursos automáticamente, mantiene mínimos 4096 MiB de RAM y commit, y detiene carga ante presión/temperatura. Clasifica admisión BLOCKED; conserva diagnósticos y razones en consola. Cinco tests focales del nuevo helper PASS en Linux, uno Windows nativo SKIP; blobs coinciden exactamente con los probados. Integración Windows y GPU física aún NO_RUN. No se recompila, instala, cambia seguridad, aplica perfiles ni acepta gates. Madurez 71.77%, 0/8, NO-GO.

## Funcionalidades disponibles

- Biblioteca GGUF, recientes persistentes, modelo y slot únicos; contexto/tokenización auténticos.
- Streaming con presupuesto, terminal/retorno verificados, cancelación correlacionada, retry y métricas observadas.
- Historial, búsqueda, copia/edición/variantes independientes, Markdown inerte, JSON v1 y backup/restore como copias.
- Tema y zoom nativo, diagnóstico RAM/commit/VRAM, estimación CPU/híbrida no vinculante y sugerencia de capas con aplicación explícita.
- Runtime CPU atestado, preparación CUDA12 SM61 separada, ZIP portable e instalación en carpeta nueva.

## Arquitectura y árbol

```mermaid
flowchart TD
    A["OBSIDIAN PREMIUM / WebView2"] --> B["Tauri IPC"]
    B --> C["Rust · estado y supervisor"]
    C --> D["llama.cpp · GGUF"]
    C --> E["SQLite · historial y catálogo"]
    C --> F["RAM / VRAM / planner"]
    D --> G["CPU AVX2"]
    D --> H["CUDA12 SM61"]
```

134 archivos versionados en 19 directorios, 22 comandos IPC, 19 requisitos, 22 historias y casos QA. Ver [Inventario completo con descripción por archivo y lenguaje](docs/ARCHITECTURE_INVENTORY.md).

| Carpeta | Software y función |
|---|---|
| frontend/ | HTML/CSS/JS, estado y renderer |
| src-tauri/ | Rust/Tauri, SQLite, GGUF, memoria, Job Object |
| core/ | C/C++20, CMake y utilidades |
| clients/HardwareDoctor/ | C# diagnóstico auxiliar |
| scripts/ | PowerShell build, staging y certificación |
| tools/ | Python verificación, QA y certificación |
| tests/ | unitarias, contratos y E2E WebView2 |
| config/ | locks runtime/modelos y plantilla certificación |
| .github/ | Windows CI y quality |
| docs/ | SDLC y evidencia |

## Documentación de desarrollo

| Fase | Documento canónico |
|---|---|
| 01 Mercado | [MRD](docs/01_MRD.md) |
| 02 Negocio | [BRD](docs/02_BRD.md) |
| 03 Producto | [PRD](docs/03_PRD.md) |
| 04 Funcional | [FSD](docs/04_FSD.md) |
| 05 Ágil | [Historias y aceptación](docs/05_STORIES.md) |
| 06 Diseño | [UX/UI](docs/06_UX_UI.md) |
| 07 Técnica | [SDD/TDD](docs/07_SDD.md) |
| 08 Propuestas | [RFC](docs/08_RFC.md) |
| 09 Arquitectura | [ADR](docs/09_ADR.md) |
| 10 Contratos | [IPC/API](docs/10_API.md), [OpenAPI upstream](docs/openapi.yaml) |
| 11 Seguridad | [Security](docs/11_SECURITY.md) |
| 12 Calidad | [QA y evidencia](docs/12_QA.md) |
| 13 Distribución | [Deployment CI/CD](docs/13_DEPLOYMENT.md) |
| 14 Operación | [Runbooks](docs/14_RUNBOOKS.md) |
| 15 Versiones | [Changelog](docs/15_CHANGELOG.md) |
| 16 Usuario | [Manual](docs/16_MANUAL.md) |

[Dirección y ruta crítica](docs/TRACEABILITY.md) · [Registro de requisitos](docs/requirements.json) · [Handoff](docs/HANDOFF_MAIN.md) · [Certificación física](docs/CERTIFICATION_PHYSICAL.md) · [Reglas de ingeniería](AGENTS.md).

## Preparación y uso desde cero (sólo LAB autorizado)

1. Verificar fuente limpia main, Windows x64, Rust 1.100.1, MSVC/C++ Build Tools, WebView2 y herramientas auxiliares. No se instala nada en laptop sin permiso.
2. Preparar runtime CPU b13171 oficial atestado y referencia revisada; GPU CUDA12 SM61 por separado. Seguir [Deployment](docs/13_DEPLOYMENT.md).
3. Construir con scripts/build_windows.ps1 -OutputZip RUTA_NUEVA.zip (opcional -IncludeGpu sólo con runtime GPU preparado). Verificar hash y ZIP; scripts/install_candidate.ps1 requiere destino nuevo y SHA exterior confiable.
4. Abrir app en cuenta LAB desechable; Modelos y ajustes → carpeta GGUF → Explorar → seleccionar → 8192 y CPU → Cargar. Confirmar modelo; enviar y esperar guardado. Consultar manual para cancelar, reintentar, exportar y respaldo.
5. No incluir pesos, binarios, historiales ni secretos en repositorio. El portable requiere WebView2 preexistente o preparación offline autorizada. No usar datos reales antes de aceptación.

## Ruta crítica

CI exacto ya exitoso → decisión de recuperación durable RFC019 → congelar candidato → preparar HP OMEN y compilar CUDA12 SM61 → calibrar CPU/GPU → recuperación/E2E físico + validación humana → offline y rollback → revisar ocho recibos → gates G0–G6 → aceptación expresa propietario G7. Se reutiliza scripts/certification/MCF_BACKEND_MASTER.ps1; Plan no representa física y PhysicalFull requiere inputs de LAB verificados. Ver [ruta AC01–AC14, riesgos y criterios de salida](docs/TRACEABILITY.md).

**Política:** sólo main, commits no forzados, historial conservado, ningún gasto o intervención física sin aprobación. Madurez no sube por crear archivos o contar tests. No publicar ni activar como release hasta 8/8.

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
