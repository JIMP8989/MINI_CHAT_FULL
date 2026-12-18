# TRACEABILITY — Estado canónico y ruta crítica

## FUSION-002 · R01, R02, R06, R08, R10, R13 y R18

El lector Rust acotado inspeccionó 23 GGUF en la biblioteca local. La selección de chat excluyó cuatro archivos de recuperación, un contexto insuficiente y un GGUF con metadatos de partición. El resultado es admisión estática. La lectura con búfer conservó las 23 decisiones y tardó 3,24 s en una pasada de desarrollo. El control CLI con Qwen2.5 0.5B Q4_K_M procesó tres solicitudes cortas de 41 tokens con salida de tres tokens y TTFT mediana de 2,03 s con compilación concurrente. El ensayo de 8144 tokens agotó 180 s. Sin certificación 8K física.

Los dos modelos de fuentes superaron por separado el contrato CPU sintético con llama.cpp. Se compararon los SHA-256 locales contra metadatos LFS de [Qwen3 Embedding](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF/blob/370f27d7550e0def9b39c1f16d3fbaa13aa67728/Qwen3-Embedding-0.6B-Q8_0.gguf) y [Qwen3 Reranker](https://huggingface.co/ggml-org/Qwen3-Reranker-0.6B-Q8_0-GGUF/blob/a02f48bb4f057028298c21fa033da2b30d7742d5/qwen3-reranker-0.6b-q8_0.gguf). Ambos repositorios declaran Apache-2.0. Pesos externos, sin redistribución. El orden combina por RRF k=60 el ranking léxico, la similitud de 1024 dimensiones y el reranker. Solo afecta a extractos que el usuario puede inspeccionar.

La regresión v4 de mDeBERTa ONNX produjo 78/90 aciertos, con 30/30 implicaciones, 22/30 neutrales y 26/30 contradicciones. Ocho falsos conflictos. No se activa como árbitro. [Candidate 50387083119](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50387083119) en 7cc7b9e registró funcional PASS y tres fallos semánticos. La revisión GGUF confundió preferencias opuestas con duplicados. Se reprodujo con inferencia local y se descartaron alternativas que confundían equivalencia y cambio. Se mantienen los denominadores y la decisión NO-GO.

## MCF-LOCAL-HANDOFF-001 — reconciliación real N01, lecciones transversales, 18/12/2026

- **Entrada**, SHA del código ejecutado en CI: `9b0603a46021953043cc8819b0c873009403cab172499adb30e39dca18128eaa`, [commit N01](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/9b0603a46021953043cc8819b0c873009403cab172499adb30e39dca18128eaa). Main única, sin cambios de archivos binarios ni requisitos en este corte.
- **Evidencia externa exacta**: [Candidate 50226527104](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50226527104) **FAIL**, job `154906262556`: Python, JS, Rust, build Tauri, herramientas nativas, CLI GGUF CPU, 8192, interfaz funcional, reinicio y aislamiento de SQLite **PASS**. En el paso Desktop GGUF: `functional_status: PASS` pero resultado global FAIL por `native_gguf_review_model_quality`, `native_encoder_prospective_quality`, `native_encoder_v3_quality`. No hubo defecto de compilación/descarga observado en este run. [Audit 50226527120](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50226527120) **SUCCESS**.
- **Alcance del N01**: formal Rust, migración SQLite v6, protección funcional de revocaciones, RRF y diagnósticos; los tres modelos neuronales nuevos son LAB/contrato, no inferencia productiva acreditada. La cifra de 102 pruebas locales N01 se limita a JS/SQLite/contratos/paridad; no adjudicar Rust exacto hasta el CI N01, ya recuperado aquí, ni promover semántica. `0/8` gates aceptados. **NO-GO**.
- **Lecciones técnicas**: THUNDERSTORM aportó evidencia de falsos PASS en validadores, identidad de manifiestos y oráculos, carreras Windows y control UIA; NEBULA aportó verificación de blobs frente a `autocrlf`, TRX por identidad, preservación de candidatas tras fallo, staging reanudable y trazabilidad de hardware. Tras consulta de los README originales, se documentaron en [OPERATIVE_CONTINUITY.md](OPERATIVE_CONTINUITY.md). **No se portó código ni se mezclaron proyectos**. Las lecciones transversales reportadas por el propietario se interpretan como buenas prácticas, no como resultados verificados de otros repositorios.
- **Acceso local**: ruta declarada `C:\\Users\\Javier Iván Moya\\Desktop\\MINI_CHAT_FULL`; este chat no accede a ella. El agente que se ejecute en Windows debe comprobar árbol, HEAD, estado limpio/sucio y remotos antes de fetch/fast-forward; nunca reset, clean, force, borrado irreversible, instalación no solicitada ni duplicación de entorno. Consultar [AGENTS.md](../AGENTS.md), [HANDOFF_MAIN.md](HANDOFF_MAIN.md), [12_QA.md](12_QA.md), [DIRECTOR_MASTER_PROMPT.md](DIRECTOR_MASTER_PROMPT.md), [requirements.json](requirements.json).
- **Aceptación pendiente**: recall ≥95%, rechazo ≥98%, precisión factual ≥98%, cobertura útil ≥95%, inferencias inválidas 0, integridad/borrado/persistencia 100% en dominio; benchmark ciego independiente y cierre de tres gates, integración real de Qwen3 embedding/reranker + NLI, validación integral física HP OMEN y aceptación expresa. La documentación **no añade PASS** ni cambia el alcance.
- **Estado verificación de este relevo**: GitHub escritura documentada, SHA de commits y contenido publicados; la CI desencadenada por la actualización documental debe evaluarse por su nuevo SHA cuando concluya. **No certificar**.


## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

**IMPLEMENTED parcial; NO-GO; 0/8 ACCEPTED; sin certificación física.** Base exacta `00e3622181e567861cf7ad9274b3ea48a3d252630829f8a028d999250afcfb77`. [Candidate 50187723970](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50187723970) FAIL por `native_gguf_review_model_quality`, `native_encoder_prospective_quality` y `native_encoder_v3_quality`; [audit 50187723978](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50187723978) SUCCESS. No se relajan los gates ni se atribuyen resultados históricos al incremento actual.

Se integra un núcleo formal Rust de gramática bilingüe cerrada (RAM, VRAM, posesión de dispositivos y preferencias específicas), cantidades enteras exactas, modalidad, negación, cardinalidad, inferencia dirigida y Belnap; verificación explícita desde la interfaz, nunca inyección automática. SQLite v6 es derivado de notas aprobadas, con SHA-256 de migración y de fuente, historial de conocimiento de revisiones, eliminación en cascada y revocaciones que sobreviven al borrado total. El contexto actual no demuestra verdad del mundo ni vigencia histórica. RRF productivo deduplica y conserva k, pesos y filtros; PageRank multisemilla y espacio vectorial estricto están codificados, aún sin conectar al pipeline. Las sondas Qwen3 embedding/reranker y mDeBERTa ONNX reales son opt-in LAB, sin pesos disponibles ni inferencia ejecutada en este entorno.

Verificación local Linux: 78/78 JS UX (IPC simulado), 12/12 SQL SQLite 3.55.0, 9/9 contratos neuronales (validación y transporte localhost de prueba), 3/3 paridad IPC. Total 102 comprobaciones, no incluye el Rust nuevo, Desktop nativo, GGUF, ONNX real ni benchmark ciego. Los tres modelos requeridos, calibración y generación verificada permanecen abiertos. No se ha recalculado madurez. 

### Contratos y aceptación

| Contrato | Estado N01 | Evidencia / límite |
|---|---|---|
| Núcleo formal / Belnap / ambigüedad | IMPLEMENTED | 13 pruebas Rust nuevas; NOT RUN |
| Persistencia v6 | IMPLEMENTED | 12 SQL PASS v2-v6; Rust y migración real Windows NOT RUN |
| Revocación en vaciado | IMPLEMENTED | pruebas Rust/E2E nuevas; NOT RUN; no borra respaldos externos |
| IPC / UI | IMPLEMENTED | 3 IPC PASS, 78 UX simuladas PASS; Windows NOT RUN |
| RRF autorizado | IMPLEMENTED | conectado a ranking existente; 11 pruebas Rust de recuperación NOT RUN |
| PageRank, identidad vectorial | IMPLEMENTED | APIs aisladas del ranking productivo por ahora |
| Qwen3 embedding/reranker y NLI | BLOCKED | sonda ejecutable con modelos reales; 9 pruebas de contrato PASS, pesos ausentes |
| Benchmark ciego, ablaciones A-J, generación verificada, streaming con compuerta, físico | NOT RUN | no se traslada calidad histórica; no cambiar gates |

Objetivos no compensatorios: recall >=95%, rechazo >=98%, precisión >=98%, cobertura >=95%, falsos rechazos <=2%, inválidas aceptadas 0, integridad, borrado y persistencia 100% del dominio evaluado. MEM-017 v3 histórico: 73/100 recall, 38/75 rechazo, MRR .71167. El resultado anotado de MEM-018R es exploratorio, no rendimiento autónomo. Ningún objetivo queda aceptado por N01.

### Donantes y fuentes

NEBULA main `944adcaeafbb4620337747ab3863e396922a6a40` MIT: [PageRank](https://github.com/JIMP8989/NEBULA/blob/944adcaeafbb4620337747ab3863e396922a6a40/NEBULA_PRIME/native/reasoning/experiments/leiden/src/graph_search.rs), [ranking vectorial](https://github.com/JIMP8989/NEBULA/blob/944adcaeafbb4620337747ab3863e396922a6a40/NEBULA_PRIME/native/fabric/src/retrieval_rank.hpp) y ONNX. THUNDERSTORM main `ca3b7961ae75cad0d33df7d23067957166f35984` MIT: [RRF](https://github.com/JIMP8989/THUNDERSTORM/blob/ca3b7961ae75cad0d33df7d23067957166f35984/src/Thunderstorm.Core/ReciprocalRankFusion.cs), transporte HTTP. Patrones adaptados nativamente, sin transferir estados de aceptación. Ambos HEAD sin ejecuciones push observadas.

[Qwen embedding oficial](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF), [Qwen reranker](https://huggingface.co/Qwen/Qwen3-Reranker-0.6B), [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md), [mDeBERTa NLI ONNX](https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-mnli-xnli/tree/main/onnx), [SQLite PRAGMA](https://sqlite.org/pragma.html), [ONNX Runtime CPU](https://onnxruntime.ai/docs/execution-providers/CPU-ExecutionProvider.html), [NVIDIA CUDA matriz](https://docs.nvidia.com/datacenter/tesla/drivers/latest/cuda-toolkit-driver-and-architecture-matrix.html). El runtime b13171 tiene contrato rank Qwen yes/no; no se ha confirmado un GGUF reranker oficial ni su calidad, y Pascal exige ejecución real con runtime compatible.


## MCF-MEM-019 — extracción proposicional automática en LAB y reparación de adquisición (17/12/2026)

**IMPLEMENTED LAB; NO-GO; 0/8 ACCEPTED; ejecución GGUF nueva NOT RUN.** Base exacta `e26937d638fa5cfb3e6fc371175b3df44f9abe508d5bcaabc15b1cc642786fc4`. [Candidate 50134455404](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50134455404) FAIL por timeout de transferencia del segundo GGUF (311352044/428730208 bytes en 180 s); [job](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50134455404/job/154590143282) confirmó Python 314 tests ejecutados, Rust 145 PASS/2 ignored, build, Desktop sin modelo, CPU GGUF 8192 y aislamiento PASS. Desktop con GGUF y reinicio no ejecutados. [Audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50134455446) SUCCESS. Se amplían los límites de adquisición B y E5 de 180 a 600 s preservando SHA, tamaños, origen y resto de checks; no se relaja ningún gate.

Nuevo `tools/memory_propositional_auto.py`: ejecuta el modelo CPU LAB ya aprobado mediante el mismo lanzador autenticado de `probe_contract.py`; 80 notas y 175 consultas v3 sintéticas, sin enviar etiquetas gold o anotaciones al modelo. Extracción JSON de claves/valores literales, análisis de obligaciones contra catálogo generado, selección conservadora (sin conflictos ni evidencia parcial) y segunda verificación literal. Reporte incremental con identidad de modelo/runtime/corpus/código, latencias, candidatos, métricas por familia, inválidos separados de abstenciones; no activa memoria productiva. 12 pruebas Python focales PASS (7 nuevas, 5 previas) en Linux con simulaciones explícitas y replay previo; byte SHA del fixture confirmado. YAML parseado, Python compilado. No se ejecutó inferencia nueva ni Windows local; no acredita calidad semántica, no es revisión ciega, no se cambia la aceptación comercial. No se añade modelo ni dependencia. El informe parcial se conserva ante fallo de transporte; no reanuda automáticamente.

Reproducción local desde el repo, con rutas reales del runtime CPU atestado (incluye `trusted/cpu.json` hermano) y Qwen A fijado en `config/lab_model.lock.json`:
```powershell
python tools/memory_propositional_auto.py --runtime-dir "<ruta runtime/cpu>" --model "<ruta qwen2.5-0.5b-instruct-q4_k_m.gguf>" --out "MEM019-resultado.json"
```
Usar salida nueva; no se sobrescribe un informe anterior. Se ejecuta solo sintético en loopback, no lee la base de datos personal. Contrato CPU 8192 previo a la campaña. No usar PhysicalFull hasta resolver los tres gates existentes. El modelo de 0.5B puede no superar la tarea; no se atribuye el 97% exploratorio al modelo.

## MCF-MEM-018R-LAB — replay y anotación proposicional exploratoria (17/12/2026)

**IMPLEMENTED (LAB solamente); NO-GO; 0/8 ACCEPTED.** Base exacta MEM-017 `2c9bae5c9fb7dae15214daec59acfea53304563193d9afa7568a57bee21f08fa`: [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50102107618), [Windows job](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50102107618/job/154476167280). Se recuperó el objeto prospective_v3 del recibo del job Windows (cuatro canales de 175 rankings, sin IDs duplicados); 73/100 positivos en top10, 38/75 negativos rechazados, MRR@10 0.7116666666666667; 19 abstenciones positivas y ocho selecciones erróneas. FTS5 45/100, 13/75, MRR 0.39392857142857146. No confundir con MEM-016 (37/75 negativos rechazados).

- Nuevo `tests/fixtures/memory_propositional_lab_v3.json`: recibos de rankings del job exacto y anotación separada por nota (80 notas, incluidos distractores; valores literales) y consulta (175 obligaciones; tres referencias no resueltas, índices 2, 44, 62). Un solo anotador IA con acceso a etiquetas originales. No es anotación humana independiente, no hay kappa, no es ciego, no es un corpus de entrenamiento aprobado. Fixture v3 original sin cambios, SHA-256 `21481251fbc94805ccdc300bdb7750768fc97804508432e24fd022b527967a62`.
- Replay ejecutado en JavaScript con los rankings recuperados y las claves anotadas, sin usar expected ID para seleccionar. Selección por coincidencia exacta de clave, valores de notas verificados literalmente. Híbrido admitido + claves: 72/100 positivos, 75/75 negativos; unión de híbrido admitido y ranking FTS5: 73/100 y 75/75; pool completo de 80 notas: 97/100 y 75/75. MRR respectivamente .72/.73/.97. No se acredita extracción/analizador, conflictos temporales, suficiencia general, respuesta del lector, seguridad de producción, ni generalización. El techo exploratorio depende de anotación realizada con el gold visible; no constituye mejora validada del motor. El pool completo no es una nueva corrida del encoder sin piso.
- `tools/memory_propositional_lab.py`: reproductor offline estricto, chequeos de hash/identidad/alineación/denominador/paridad de rankings, selección por clave anotada y abstención por ausencia/conflicto en ranura singular; calibración binomial en log-space con Bonferroni y cobertura mínima, únicamente utilitario sin scores reales ni acreditación. Tres unitarias locales PASS (casos y límites estadísticos sintéticos), sintaxis Python PASS, blob publicado idéntico al probado. `tests/test_memory_propositional_lab.py` incorpora replay y regresión de hash a unittest; replay Python sobre fixture canónico y CI del nuevo commit NOT RUN local (sin checkout de red). No se cambia aplicación, esquema, umbrales, gates, dependencias ni modelo.
- Siguiente decisión: E1 requiere revisión independiente de etiquetas y ambigüedades; E2 tiene señal exploratoria, no gate PASS. Priorizar E3/E4 (extracción y parser abiertos con inferencia real y vocabulario alineado sin usar IDs gold), luego comparación independiente. No entrenar sobre v3 como holdout ni ejecutar PhysicalFull. Mantener inyección automática desactivada.
- Fuentes: [LongMemEval](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html), [SURE-RAG](https://arxiv.org/abs/2605.03534), [Learn then Test](https://arxiv.org/abs/2110.01052), [RocketQA](https://aclanthology.org/2021.naacl-main.466/). LTT no sustituye recall, abstención ni MRR; muestras correlacionadas o distribución alterada invalidan extrapolaciones. No se garantiza riesgo de producción.

Reproducción desde repo: `python tools/memory_propositional_lab.py --self-test`; `python tools/memory_propositional_lab.py`; `python -m unittest discover -s tests -p test_memory_propositional_lab.py -v`.

## MCF-MEM-017 — consulta explícita y olvido bilingüe (17/12/2026)

**IMPLEMENTED; NO-GO; 0/8 ACCEPTED.** Base MEM-016 `76bf44bf59299eb9e18e75582b7d0c0081eb27d9a80d10d68a4faa5b58393249`: [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50004586496) FAIL, [Windows](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50004586496/job/154138810081) 263 PASS funcionales, [Audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/50004586514) SUCCESS. Fallan `native_gguf_review_model_quality`, `native_encoder_prospective_quality`, `native_encoder_v3_quality`. No transferir a MEM-017.

### Diagnóstico empírico, auditoría I-1 parcial

MEM-016 exacto: canónico 125/160 recall (78.125%) y 36/40 negativos rechazados; v1 102/120 y 32/40; v2 74/100 y 80/100; v3 73/100 y 37/75 (49.33%). La variante v3 histórica de 38/75 no es esta ejecución. La representación interrogativa del diagnóstico GGUF acepta 8/8 positivos y 8/8 negativos; la declarativa rechaza todos (0/8 positivos y 8/8 negativos rechazados). No constituye señal útil de suficiencia en ese corte.

En v3, 100/100 positivos disponían de evidencia en la ventana cruda inspeccionada; 27 excluidos por piso; 19 abstenciones positivas, 8 positivos con evidencia equivocada y 38 negativas admitidas. Referencia: fixture `tests/fixtures/memory_eval_holdout_v3.json`, SHA-256 `21481251fbc94805ccdc300bdb7750768fc97804508432e24fd022b527967a62`. Índices de consulta base cero; etiqueta manual inicial del análisis del recibo Windows, no anotación independiente:

- negative_requested_attribute_missing (30): 4, 5, 10, 16, 22, 23, 29, 34, 35, 41, 46, 47, 52, 58, 64, 70, 76, 82, 83, 88, 89, 94, 100, 106, 107, 112, 119, 130, 136, 142.
- positive_filtered_abstention (19): 8, 25, 26, 27, 37, 39, 43, 61, 74, 75, 86, 92, 97, 105, 110, 116, 129, 135, 140.
- negative_thematic_or_uncertain (6): 17, 125, 167, 168, 169, 170.
- positive_wrong_evidence (8): 31, 38, 44, 62, 121, 134, 139, 146.
- negative_entity_or_scope (2): 53, 65.

40/46 admisiones incorrectas presentan desajuste conceptual de atributo/entidad/selección; esta cifra no demuestra que un parser o extractor pueda tiparlas. En los 27 positivos perdidos, la gramática histórica no cubría esas familias abiertas (cobertura observada anterior 0/175); ampliación focal ciudad/colonia no pretende resolverlas. C1, C2, C3 de la propuesta externa NO ACREDITADOS; no hay segundo anotador ni kappa. No usar este corpus observado como ciego. MEM-012 v4 es otro protocolo, no combinar. Siguiente experimento semántico sólo sobre señal nueva (tipado generalizable o suficiencia discriminativa), datos difíciles reales, etiquetas independientes.

Fuentes primarias: [LongMemEval](https://arxiv.org/abs/2410.10813) (claves enriquecidas por hechos y recuperación temporal); [RocketQA](https://arxiv.org/abs/2010.08191) (negativos difíciles revisados); [Learn then Test](https://arxiv.org/abs/2110.01052) (control de riesgo sujeto a supuestos); [SQLite aislamiento](https://www.sqlite.org/isolation.html) y [triggers](https://sqlite.org/lang_createtrigger.html). El control estadístico no aporta señal discriminativa. La simulación externa no acredita MCF. No se importa su SQL: trigger sólo UPDATE permite INSERT activo, el esquema v5 real difiere y usa DELETE/FULL, no WAL/NORMAL. Tampoco la compuerta de suma ponderada: admitía candidatos fuera de predicado y recorte conjunto parcial; la comprobación substring no prueba soporte ni negación.

### Incremento productivo de alcance acotado

- `memory_intelligence.rs`: reutiliza atributos cerrados existentes, distingue ciudad de residencia y colonia explícitas sin deducir nivel desde un nombre. Retorno por IDs de todas las obligaciones (máximo tres preguntas completas); incertidumbre/conflicto sin prueba, no lector ni modelo. Identidad de olvido sólo para alias canónicos cerrados, misma entidad, atributo, polaridad y valor; no clasifica nombres libres ni cambios temporales.
- `long_memory.rs`: lookup de instantánea transaccional; digest tipado con dominio separado en tabla v5 preexistente; checks de olvido de texto y evidencia dentro de staging/aprobación atómicos, rechazo de UUID retirado y propuestas equivalentes a nota activa. Restauración hereda checks de tombstone. Las notas independientes manuales no se fusionan. Borrado total conserva política documentada de eliminar digests y pausar; backups anteriores sólo mediante selección expresa. Sin garantía de anonimización, paráfrasis arbitraria o equivalentes de borrados anteriores a esta versión.
- `main.rs`, `frontend/index.html`, `frontend/app.js`: IPC real `memory_lookup_typed`, acción explícita de usuario, sin cambios en la ruta normal del chat, FTS5 permanece. Devuelve resultado sin notas si no acredita todos los atributos; no es una resolución general de verdad, temporalidad o relación. Ningún modelo, nueva tabla, migración ni dependencia.
- Pruebas: JS 137 PASS (DOM/IPC simulado), IPC estático Python 3 PASS, contratos de evaluación de memoria Python 13 PASS y syntax desktop smoke PASS. Las nuevas pruebas Rust y desktop nativo no ejecutadas localmente (sin toolchain Rust/Windows). Gate semántico no modificado; inyección automática no activada; HP OMEN no certificado.

## MCF-MEM-016 — evidencia conjunta y verificación de afirmaciones (17/12/2026)

**IMPLEMENTED; NO-GO; 0/8 ACCEPTED; Rust y CI del nuevo candidato NOT RUN local.** Base exacta `d3cd409e3051fe67a2e52b90e9f18efeee86402b43f403dd28697aed0aa5f92c`, única rama main. [Candidate DIR-015](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49992539704) FAIL, [Audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49992539542) SUCCESS, [Windows](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49992539704/job/154099410191) funcional PASS (261 comprobaciones). Persisten los tres gates de calidad: `native_gguf_review_model_quality`, `native_encoder_prospective_quality`, `native_encoder_v3_quality`. No transferir evidencia entre revisiones.

### Hipótesis, alcance y criterios

La representación declarativa con candidato explícito podría ayudar a distinguir relación de soporte frente a pregunta directa, manteniendo modelo y evidencia constantes. No se aplica otro umbral sobre scores E5 observados. Es una comparación de REPRESENTACIÓN, no una demostración de retrieval ni de entrenamiento especializado.

- `memory_intelligence.rs`: analiza todas las preguntas completas reconocidas, reúne IDs únicos sólo si todas las obligaciones tienen prueba en las notas actuales, y rechaza el conjunto ante ausencia/conflicto/no verificación. Gramática cerrada; no admite elipsis, fechas históricas ni relaciones arbitrarias. No intercepta chat.
- `memory_claim.rs` y `memory_claim_diagnostic`: comando sólo en LAB verificado, bloqueo del motor y operación cancelable, lectura de nota aprobada actual, memoria habilitada, privacidad preexistente, límites de entrada, coincidencia literal única de valor en evidencia y afirmación. No hay mutaciones ni inyección en chat. Se conserva la ruta existente de JSON estructurado del motor. Salida malformada/rechazada es inválida, no abstención. No se filtra a inferencia la etiqueta esperada.
- Fixture `tests/fixtures/memory_claim_probe_v1.json`, SHA-256 `fef9259dd9905e63806008666d75db4fecf873d4e9e36422917fd9f080ba21b0`. 8 positivos y 8 negativos contrastivos (sujeto, relación, tiempo, negación, atributo, modalidad); en positivos la afirmación es literal. Alternancia de orden de presentación. Sonda no ciega, con afirmación y valor preparados por autores; no prueba extracción, paráfrasis independiente, composición semántica libre ni suficiencia del corpus real.
- Recibo de desktop smoke: métricas por condición y denominador, intervalos Wilson descriptivos, diferencias pareadas, tiempo total por caso y estado read-only y rechazo después de borrar. El control de integridad sí es regresión obligatoria; la calidad de esta sonda es diagnóstico y no sustituye gates. No interpretar 8/8 como garantía. Antes de continuar con esta representación, comprobar mejora en pares discordantes sin sacrificar negativos frente al control; si no mejora, detener esta vía. Si mejora, evaluar con construcción automática de afirmaciones, negativos del retriever real y conjuntos independientes antes de cualquier cambio productivo. Las fronteras canónicas permanecen intactas.

### Verificación

- `python -m unittest discover -s tests`: 309 pruebas, 306 PASS, 3 SKIP. Pruebas de denominadores y ausencia/duplicación/reordenamiento de recibos.
- `node --test tests/*.cjs`: 136 PASS (DOM/IPC simulado; no WebView2 real).
- `python tools/check_sdlc.py`: PASS estructural (19 requisitos, 16 familias); `git diff --check`: PASS.
- Rust: tres unitarias del contrato de veredicto y una de lookup conjunto incorporadas; NOT RUN local (sin toolchain Rust). CI nativa ejecutará compilación, unitarias y WebView2 con inferencia real. Sin rendimiento ni calidad semántica medidos en el equipo físico. No iniciar PhysicalFull con candidato fallido.

## MCF-DIR-015 — copia y recuperación de notas aprobadas (16/12/2026)

**IMPLEMENTED / CI del candidato pendiente / NO-GO / 0/8 ACCEPTED.** Base `216d2056635e30965d059807f32ac24566aaf4848ec3ad7f74b3591b48126bf2`: [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49986420523) FAIL, [Audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49986420556) SUCCESS. Job [Windows](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49986420523/job/154079457352) funcional PASS, 132 Rust PASS/2 ignored y la prueba ignorada específica ejecutada aparte PASS. Los tres fallos diferidos son `native_gguf_review_model_quality`, `native_encoder_prospective_quality`, `native_encoder_v3_quality`; no modificar criterios ni habilitar E5 en producción.

### Atribución de retrieval del DIR-014 exacto

Conteos de los recibos del job Windows; positivos recuperados = evidencia correcta en top10 / total positivo; abstención negativa = consultas sin respuesta correctamente rechazadas / total negativo.

| Corpus | Gold en ventana cruda | Excluidos por floor | Admitidos pero fuera de top10 | Recall@10 | Abstención negativa |
|---|---:|---:|---:|---:|---:|
| Canónico | 160/160 | 34 | 0 | 126/160 (78.75%) | 36/40 (90%) |
| v1 | 120/120 | 18 | 0 | 102/120 (85%) | 32/40 (80%) |
| v2 | 100/100 | 27 | 0 | 73/100 (73%) | 80/100 (80%) |
| v3 | 100/100 | 27 | 0 | 73/100 (73%) | 38/75 (50.67%) |

Ventana cruda completa en estos fixtures no implica cobertura poblacional. Para v3 los 27 fallos de positivos se dividen en 19 abstenciones y 8 aceptaciones incorrectas. Debe investigarse en desarrollo independiente la suficiencia conjunta consulta/evidencia antes del filtro; no recalibrar sobre holdout inspeccionado. No atribuir a ranking posterior una pérdida anterior.

### R07/R10/R13, E27/E28/E25/E29 — recuperación explícita

Causa: el comando de backup de historial trabaja sólo con history.sqlite3; la memoria personal estaba en un SQLite separado sin respaldo de notas por UI. El nuevo módulo `memory_backup.rs` toma un snapshot consistente en transacción de lectura; serializa exclusivamente notas aprobadas con metadatos explícitos (UUID, texto, categoría, importancia, alcance, origen) y checksum, hasta 8 MiB. Publica archivo temporal sincronizado y comprobado en `backups/memory-UUID.json`; no modifica la base activa ni elimina respaldos. Basenames validados; enlaces/reparse points y tamaños inválidos rechazados. Previsualiza notas aptas, no devuelve texto omitido; selección sin marcar por defecto. SHA del archivo exacto revisado, nueva validación de duplicados/tombstones/identidad en transacción inmediata y rollback si cualquiera de las notas seleccionadas dejó de ser apta o supera capacidad. Digest separado de UUID removido en tabla de lápidas v5 bloquea versiones previas a edición o fusión. Sin migración, nuevo motor, lockfile ni cambio de thresholds. FTS actualizado por triggers existentes. La configuración actual no cambia; un reset total preexistente elimina lápidas, así que recuperar de una copia antigua requiere selección humana expresa. No hay garantía de olvido de paráfrasis, borrado forense, recuperación completa de revisiones/configuración ni durabilidad ante pérdida de energía. SHA comprueba integridad y cambio entre revisión/escritura, no firma ni autenticidad. Los respaldos de notas son plaintext y manualmente copiables; no se eliminan al olvidar ni se mezclan con los de historial. Referencia: https://www.sqlite.org/lang_transaction.html y https://www.sqlite.org/backup.html.

### Evidencia nueva de alcance limitado

RED 2/2 fallaron por controles inexistentes; GREEN 2/2 con frontend real y DOM/IPC simulado. Suite JS 136 PASS/0 FAIL; Python 304 PASS/3 SKIP (307 casos registrados; 304 ejecutados), contrato IPC 3/3 dentro de Python, SDLC estructural PASS. Cuatro pruebas Rust implementadas sobre SQLite real (selección, FTS y estado pausado; bloqueo post-edición, fusión y coincidencia exacta; atomicidad, hash y archivo alterado); no ejecutables en LAB Linux sin Rust. Recorrido Windows WebView2 real agregado al E2E: crear/listar, omitir vigentes, rechazar borrado de UUID antiguo, revisar explícitamente luego de reset total, restaurar sólo selección con metadata y pausa, limpieza sintética. No se declara PASS hasta la CI del commit exacto. G0–G7 siguen sin aceptar; certificación física NOT RUN.

## MCF-DIR-014 — vigencia de propuestas y atribución de retrieval (16/12/2026)

**IMPLEMENTED; verificación local de alcance limitado; NO-GO; 0/8 ACCEPTED.** Base exacta `b4c4b7038bfa5f28a4a299e55c431b491b108edf6b8f6ffe1d89f08a93d51c9f`, única rama main. [Audit del relevo](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49982896383) SUCCESS; [Candidate del relevo](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49982896230) en progreso al corte. No transferir esos resultados al código del incremento.

### Corrección del producto

En el frontend real, el borrador de propuesta se rellenaba antes de obtener un snapshot confirmado, no ofrecía cancelar revisión, conservaba evidencia expirada al actualizar y podía sobrevivir al opt-out de sugerencias literales. Seis pruebas de interfaz con IPC simulado reprodujeron esos defectos (0/6 PASS antes). Se confirma la vigencia desde SQLite vía IPC antes de cambiar el editor; si falla la consulta se conserva un borrador manual anterior; si la propuesta desaparece, no se muestra ni convierte en nota manual. Cancelar devuelve la propuesta pendiente sin aprobarla; desactivar el opt-in correspondiente retira el borrador no aprobado. La autorización para una **nueva** sugerencia de regla también se verifica dentro de la transacción de `long_memory::save`; las notas ya aprobadas pueden editarse aun estando pausadas. GGUF sigue usando `approve_candidate`. Se preservan SQLite v5, borrado total preexistente, revisión humana, FTS5 y contratos IPC; no hay cambio de schema ni dependencia.

### Diagnóstico verificable de la ruta semántica

Se descargó el log del [job real Windows MEM-012](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49970332576/job/154026729902), se extrajeron sus cuatro recibos de rankings, y se recalcularon sin inferencia ni modificación de corpus usando `verify_rank_report` y `candidate_coverage` del árbol exacto del relevo. Paridad 4/4; resultado atribuible a **MEM-012**, no a este incremento.

| Corpus | Gold en top-10/positivos | Gold fuera de candidatos densos admitidos | De éstos, tampoco en FTS | Gold denso admitido pero no en top-10 | Negativos rechazados |
|---|---:|---:|---:|---:|---:|
| Canónico | 125/160 | 35 | 32 | 0 | 36/40 |
| v1 | 102/120 | 18 | 13 | 0 | 32/40 |
| v2 | 74/100 | 26 | 24 | 0 | 80/100 |
| v3 | 73/100 | 27 | 26 | 0 | 37/75 |

El techo con lista densa admitida actual es 73/100 en v3: un selector exclusivamente posterior no puede alcanzar 75/100 correctos. No confundir el piso vigente con la recuperación cruda sin piso: el contrafactual ya registrado v3 alcanzó 89/100, pero rechazó 0/75 negativos. No bajar umbrales por esta observación. La lista densa admitida incluye filtrado por score y límite; el log público no contiene la matriz cruda (está en artefacto separado), por lo que no se adjudica cada pérdida individual a uno de ambos. La siguiente CI computa partición íntegra raw window → floor → top-10, aceptación incorrecta positiva/abstención y negativos en las cuatro suites existentes, tras validar paridad de scores; no mide utilización de evidencia por el lector.

### Verificación

- JS del frontend real en arnés DOM/IPC simulado: 6/6 regresiones nuevas PASS después del cambio (6 FAIL antes); suite total 134/134 PASS. No acredita layout, WebView2, SQLite real ni usuario.
- Python: suite de base 303 PASS/3 SKIP; suite final 304 PASS/3 SKIP (307 registradas, 304 ejecutadas y 3 omitidas); la nueva prueba independiente valida contabilidad de pérdidas, rechaza recibos truncados y rankings no anidados. `node --check frontend/app.js`, `python -m py_compile tests/e2e/desktop_smoke.py`, `git diff --check`, SDLC structural PASS.
- Rust y Windows nativo: tests específicos añadidos en `long_memory.rs` y `desktop_smoke.py`; no ejecutados localmente (Linux sin toolchain Rust ni WebView2). Deben pasar en CI del SHA publicado. No se declara compilación ni certificación de estas modificaciones.
- No se relajan requisitos semánticos; MEM-012 conserva FAIL global. G0–G7 no aceptados; HP OMEN no probado. Siguiente intervención: corregir cobertura y suficiencia conjuntamente con evidencia de consulta-candidato difícil, no repetir ajuste de umbrales sobre corpus observados. No iniciar PhysicalFull de candidato fallido.

## Estado vigente — MCF-DIR-RELEVO-013 (16/12/2026)

**NO-GO comercial; 0/8 gates formalmente ACCEPTED.** Corte documental de relevo; no modifica código, requisitos, umbrales, modelos, lockfiles ni evaluación. Fuente de evidencia: [MEM-012, `08db388c375e15e5a5cb8eb3031a60b12dadbefd9716ead68e59101996af3051`](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/08db388c375e15e5a5cb8eb3031a60b12dadbefd9716ead68e59101996af3051); [Candidate 49970332576](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49970332576) **FAIL** y [Audit 49970332558](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49970332558) **SUCCESS**. El job Windows [154026729902](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49970332576/job/154026729902) concluyó con `functional_status: PASS` (252 comprobaciones registradas); los tres gates de calidad diferidos `native_gguf_review_model_quality`, `native_encoder_prospective_quality` y `native_encoder_v3_quality` mantienen el FAIL global. No confundir éxito funcional con aceptación del candidato. La evidencia pertenece al SHA MEM-012, no al nuevo commit documental.

- **Preservar** chat local, SQLite v5, FTS5, memoria explícita y revisión humana. Build, CPU GGUF 8192, IPC real Windows, multi-turn, cancelación, A/B/A, CRUD, reindexación, reinicio y aislamiento funcional verificados en ese job. Extracción Windows v5: 88/96 hechos (91.67%), precisión observada 100%, 0/100 negativos, cero sensibles, no fundamentados, fallbacks o errores de integración; categorías finales 88/88, crudas 30/88. PASS estricto del corpus, no garantía poblacional; v5 y todos los corpus ya inspeccionados son regresión.
- **No activar E5**: nativo Windows v2 recall@10 .74/abstención negativos .80; v3 .73/.4933 (37/75); sin filtro v3 .89/0. E5 funciona como ranking pero no acredita suficiencia. En el diagnóstico Linux independiente de candidatos v4, todos los 100 positivos tenían evidencia candidata y el mejor punto empírico con abstención >=80% dio 69/100 aciertos (21 positivos abstendidos, 10 aceptados incorrectamente), 80/100 negativos rechazados, AUROC .8844; con FAR <=5%, máximo rechazo negativo 47%. No hay umbral que cumpla el objetivo en ese experimento. No mezclar métricas entre protocolos ni confundir FAR positivo con aceptación de negativos.
- **Contradicciones:** GGUF crudo sigue sin acreditar calidad; comparador simbólico/híbrido 8/8 en matriz focal observada. Mantener propuesta revisable, sin mutación autónoma. El clasificador 3B y las ranuras de laboratorio no son dependencias aprobadas.
- **Política estructurada experimental:** 21/30 positivos y 30/30 negativos abstendidos (FAR .30); 0/175 y 0/200 consultas reconocidas en corpus v3/v4 por su cobertura cerrada. No sustituir el motor canónico ni prometer generalización.
- **Falta:** resolver o solicitar decisión explícita del propietario sobre los gates semánticos, preservar todas las obligaciones SMART vigentes, ejecutar CI de código exacto, después certificar HP OMEN físico, UX humana y aceptación G0–G7. Nada autoriza bajar objetivos, descartar memoria comercial, incorporar otro modelo obligatorio o declarar beta por defecto. No iniciar campaña física del candidato global fallido.

**Mandato canónico:** [DIRECTOR_MASTER_PROMPT.md](DIRECTOR_MASTER_PROMPT.md). Las secciones que siguen son cortes históricos; sus títulos y afirmaciones de estado quedan sujetos a este relevo y a la evidencia posterior, no son instrucciones vigentes contradictorias.

### Lecciones verificadas y decisiones pendientes

- La aceptación de un top-10 tiene dos errores distintos: ausencia de evidencia candidata y aceptación de evidencia que no responde. Instrumentar búsqueda, cobertura de evidencia por ID/conjunto de soporte, abstención, evidencia entregada y respuesta final. Conservar denominador positivo global, incluso cuando no aparezca el gold; registrar latencia y fallos de contrato. No imputar todo el 31% perdido a ranking ni a NLI.
- AUROC no determina el punto operativo. Para una ROC monótona que pasa por (FPR, TPR) la cota inferior sin supuestos adicionales es TPR*(1-FPR); .775 no es un mínimo universal para (.20,.75). Recall de recuperación correcta además no es necesariamente TPR de aceptación. Medir frontera efectiva con empates, métricas por familia, intervalos y umbral congelado. La calibración de precisión empírica no es por sí sola una garantía conformal; usar calibración independiente con control de riesgo y supuestos explícitos (o declarar insuficiencia de muestra).
- Negativos de plantillas no acreditan generalización. Minar candidatos reales de desarrollo con anotación revisada, admitir positivos múltiples y evidencia conjunta; separar por perfil, sesión, memoria/tema y familia de paráfrasis, con manifest SHA-256 de conjuntos y huella del pipeline. Holdout nuevo ciego, calibración separada, protocolo preregistrado; no entrenar ni escoger umbral mirando test. Antes de entrenar, demostrar que la capa que falla justifica ese coste.
- Auditoría independiente al archivo de referencia `mcf_definitivo(3).zip` (SHA-256 `ebe1078ece779f9eccd206923f79caa47927359bf0ece1b4a595d2e18fcbe2e2`): 77 entradas, manifiesto verificado, demo simulada 392/480 global; recall real de consultas positivas del banco sintético 194/282 y 198/198 negativas rechazadas. Reproducciones focales: dos propuestas pendientes permiten dos residencias actuales; olvido conserva valores en el motivo de propuesta y puede permitir aprobar contenido vacío; ruteo confunde colonia con ciudad y consulta compuesta ignora una parte; oráculo por substring acepta una respuesta negada. No importar ese prototipo, no crear otra DB. Corregir en la fuente Rust existente sólo defectos reproducibles allí, con transacción, revisión de versión y tests negativos. No confundir estos defectos del ZIP con defectos probados del producto MCF.
- Propuesta no aprobada: mantener los niveles explícito/estructurado como producto base y el semántico como experimento con exclusión de inyección automática mientras no acredite; requerir decisión formal de alcance si cambia criterios comerciales. Si se conserva el objetivo semántico, una investigación acotada con señal conjunta consulta-evidencia y negativos reales podría justificar un cross-encoder multilingüe entrenado, sólo tras validar licencia, GGUF/llama.cpp fijado, inferencia offline, recursos del OMEN y criterios originales. No presuponer que un nuevo modelo cierra el gate.
- Referencias de método: [LongMemEval](https://arxiv.org/abs/2410.10813), [Learn then Test](https://arxiv.org/abs/2110.01052), [ficha oficial E5](https://huggingface.co/intfloat/multilingual-e5-small), [Tauri WebDriver](https://tauri.app/develop/tests/webdriver/), [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final), [WCAG 2.2](https://www.w3.org/TR/WCAG22/). Son referencias de diseño, no resultados MCF.

## MCF-MEM-012 — durabilidad y política de evidencia (16/12/2026)

**IMPLEMENTED · pruebas focales Linux con GGUF reales · NO-GO, 0/8.** Base exacta `3f0897a2aaab272d5d3da881d86e7025a19c2e09bc0e6f768b610490f2707b30`. [MEM-011 Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49968330767) en curso al corte; [audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49968331164) SUCCESS. No transferir pruebas entre SHAs.

**Corrección:** marcar como transitorias las operaciones explícitamente en curso de copiado, escaneo y digitalización, no las preferencias ni propiedades estables. v5 ya observado: 88 TP, 0 FP, 8 FN, 100% precisión, 91.67% recall, 88/88 categorías finales y 30/88 crudas, 0/100 negativos (incluyendo sensibles), 0 evidencia no literal, fallback o errores de integración. Estricto PASS por Wilson. Primer intento de laboratorio interrumpido por transporte, registrado y repetido; no mezclado con inferencia correcta. Fixture focal nuevo 48 mensajes, 24/24 hechos y categorías, 0/24 temporales admitidos, 11/24 categorías crudas, mismos ceros; punto PASS, estricto FAIL por límite inferior Wilson .862 para precisión/categoría. Reproducción focal con adapter versionado exacta. Estas cifras no acreditan Windows IPC.

**Auditoría del ZIP aportado:** 71 entradas, integridad interna comprobada, SHA-256 `89b515e6f4e9e602cdfe6f85db68aa372feb00fd712904bbae547d1b90d951ba`. El código pegado invierte AUROC al recorrer scores descendentes; el ZIP real usa rank-sum correcto, pero su regla binormal no certifica un punto operativo. El entrenador del ZIP deriva positivos de candidatos (omite fallos de ranking); evaluación devuelve 0 aunque el resultado no supere gates; candado opcional y simulaciones correlacionadas con etiquetas. No se importa el almacén alternativo: sus propuestas pueden quedar obsoletas antes de aprobación y su olvido no invalida todas las propuestas pendientes. No duplicar DB ni confiar memoria al lector pequeño.

**Política conservadora:** diagnóstico LAB de sólo lectura sobre notas aprobadas de SQLite; no modifica FTS5, ranking, estado, prompt, memoria de producción o revisión. Ranuras cerradas y sujetos explícitos, sin inferir ausencia global de datos; evidencia exacta por ID, conflicto, desconocido, no prueba y deshabilitado diferenciados. En corpus sintético fijado de 60 consultas, 10 grupos, E5 y Qwen 0.5B realmente ejecutados:

| Variante de selección de evidencia | Recall | Abstención | FAR |
|---|---:|---:|---:|
| E5 raw top-3 | 30/30 | 0/30 | 0% |
| E5 + lector 0.5B | 26/30 | 1/30 | 0% |
| Prueba estructurada | 21/30 | 30/30 | 30% |
| Prueba + lector 0.5B | 19/30 | 30/30 | 36.67% |

No se midieron respuestas finales ni generalización real; el lector ingenuo seleccionó 33 IDs sin soporte y la prueba estructurada cero. Reproducción con adapter versionado 60/60. En v3/v4 existentes cobertura de consultas abiertas 0/175 y 0/200: prohibido activar como gate universal.

**Frontera de MEM-011:** barrido exacto de umbrales sobre scores reales congelados, no calibración ni selección de producción. Mejor recall sujeto a abstención ≥80%:

| Señal | v3 | v4 |
|---|---:|---:|
| Todas | 67% | 69% |
| Léxico | 31% | 38% |
| Similitud/reranker | 64% | 67% |

Ninguno satisface recall ≥75% + abstención ≥80%, y ninguno satisface además FAR ≤5%. AUROC v4 de todas .8844 no garantiza el punto. El límite necesario universal para una ROC monótona que pasa por (FPR,TPR) es TPR×(1−FPR), no el área trapezoidal bajo una curva lineal impuesta: .60 para recall .75 y abstención .80; .76 para aceptación positiva .95 y abstención .80. El recall con gold ausente no equivale al TPR de aceptación. No usar AUC como gate.

**Lector Qwen2.5-3B real (Q4_K_M, laboratorio):** 24 consultas de v4 observado, 12 grupos seleccionados por hash antes de inferencia; E5 raw top-5 recuperó 12/12 positivos; el lector con evidencia literal obtuvo 6/12 recall, 8/12 abstención, FAR 4/12, seis IDs sin soporte. No es comparación pareada con la prueba 0.5B de 60 consultas. No supera gates; no desplegar.

**Verificación y reproducción:** Python 306 pruebas (303 PASS, 3 SKIP); SDLC PASS; 24 tests Rust focales únicos (no build completo de Tauri). Adapter versionado en `src-tauri/examples/memory_shadow_adapter.rs`; compilar en src-tauri con `cargo build --locked --example memory_shadow_adapter`; luego desde raíz ejecutar `python tools/memory_durability_lab.py --adapter RUTA --port PUERTO --fixture focus --out focus.json`, `python tools/memory_policy_lab.py --adapter RUTA --embed-port PUERTO_E5 --chat-port PUERTO_CHAT --out policy.json`. Usar sólo servidores locales con modelos fijados. `python tools/memory_policy_frontier.py --model verifier.json --scores v3.json v4.json --out frontier.json` requiere archivos externos del laboratorio MEM-011, no disponibles por defecto en el checkout. Tests IPC específicos añadidos a desktop smoke (lectura, conflicto, borrado, aislamiento del fixture focal). Sin datos personales reales. Ver recibo `tests/fixtures/memory_mem012_linux_receipt.json`.

**Referencias primarias:** [LongMemEval](https://arxiv.org/abs/2410.10813), evaluación por capacidades de memoria; [Sufficient Context](https://arxiv.org/abs/2411.06037), suficiencia no equivale a coincidencia temática ni garantiza respuesta. No extrapolar resultados publicados al 0.5B del producto.

**Siguiente paso:** verificar CI exacta, medir calidad de respondibilidad abierta y revisión GGUF sobre desarrollo independiente antes de aprobación, conservar umbrales y revisión humana; Windows completo y OMEN físico siguen pendientes. No agregar LoRA ni modelo 3B obligatorio sin resultados prospectivos y medición de recursos/licencia.



## MCF-MEM-011 — verificador supervisado y atributos (16/12/2026)

**IMPLEMENTED, diagnóstico Linux con GGUF reales. NO-GO, 0/8.** Base exacta `82ce8d335b384e768efcabc1edc3969da99f43b512e95feaee62cdd4c953716b`. [Candidate Windows](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49963794472) FAIL únicamente por calidad E5 v2/v3 y revisión GGUF cruda; functional_status PASS, compilación Rust, WebView2, contexto 8192 CPU, extracción IPC, reinicio y aislamiento. [Audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49963794631) SUCCESS. V1 40/40, v2 118/120, v3 112/114, v4 95/96 hechos; v4 95/95 categorías finales, 36/95 crudas, 0/100 negativos, 0 sensibles, 0 evidencia no literal, 0 fallback. Esto acredita regresión v4 nativa de MEM-010; no independencia ni aceptación del SHA nuevo.

### Respondibilidad supervisada (no activar)
500 consultas/5000 pares de dev9, v1 y v2 observados; scores de E5 y BGE reales, top-10 denso sin piso, no ranking de producción. CV leave-one-corpus-out; puede haber similitud temática entre corpus. Logística balanceada con L2, tres ablaciones, modelo y umbral elegidos antes de evaluar v3 y prospectivo v4. Se conserva el gold de la consulta aunque falte en candidatos; filtrado individual. Los umbrales vigentes no cambian. FAR = falso rechazo de positivas.

| Variante | OOF recall/abstención/FAR | v3 recall/abstención/FAR | v4 recall/abstención/FAR |
|---|---|---|---|
| Señales (seleccionada) | .7133/.80/.2533 | .73/.5333/.17 | .69/.76/.21 |
| Todas | .69/.805/.27 | .72/.64/.19 | .72/.79/.18 |
| Léxicas | .2833/.80/.7067 | .29/.8133/.70 | .42/.73/.55 |

AUROC OOF seleccionada .8478, v3 .7944, v4 .8512 (todas .8844 v4). Ninguna variante satisface recall ≥.75, abstención ≥.80, FAR ≤.05 conjuntamente. Techo de recall denso v4 1.0. V4 congelado de 50 recuerdos sintéticos y 200 consultas (100/100); dos negativos repetidos con misma etiqueta se conservan; sensibilidad 198 únicas en recibo, no se seleccionan pesos a partir de ella. No se entrenó LoRA ni se presume un verificador especializado. Se incluye contrato Rust numérico de laboratorio y 78 vectores golden reales de desarrollo; no es paridad completa de features ni código de producción.

### Contradicciones y extracción
90 pares nuevos balanceados, congelados antes de inferencia (30 por clase), Qwen2.5-3B-Instruct Q4_K_M general, real: 81/90, 28/30 contradicciones, 3/60 falsos conflictos, 0 etiquetas inválidas. Modelo de laboratorio únicamente; licencia comercial no aprobada y carga OMEN no medida. Sin comparación directa contra el 0.5B sobre idéntico corpus. Atributos literales de sujeto/alcance/predicado, valores finitos, exclusivo/primario y oposición exacta; multiatributo y ambiguo conservadores. Sólo revisión advisory, no mutación. Typed-only 20/30 contradicciones, 0/60 falsos conflictos, cobertura 31/90; cadena simbólica 24/30, 0/60, cobertura 37/90 antes de fallback GGUF. Abstener no equivale a NEUTRAL ni precisión NLI total. Se conserva el gate de modelo crudo.

Extracción v5 nueva, 196 mensajes (96 hechos, 100 negativos); no ajustar a corpus visto. Qwen0.5B real y lógica Rust focal originales: 88 TP, 1 FP, 8 FN; precisión 98.88%, recall 91.67%, categoría final 88/88, cruda 30/88, 1/100 negativo temporal, cero sensibles/ungrounded/fallback; Wilson inferiores .9391/.8441/.9582. **Strict FAIL**, no se oculta ni se cambia gate. Native IPC v5 y matriz advisory extendida en próxima CI; no equivalen aún a prueba Windows. El nuevo negativo identifica una clase de durabilidad a abordar con nuevos datos de desarrollo y confirmación independiente.

### Verificación y decisiones
21 pruebas Rust focales únicas PASS; Python 293 PASS/3 SKIP, SDLC PASS. [Recibo Linux, hashes, matrices y métricas](../tests/fixtures/memory_mem011_linux_receipt.json). El ZIP adjunto se inspeccionó sin importar ni ejecutar; el entrenador original pierde positivos ausentes del top-K y el harness propuesto no ofrece IPC real ni baselines independientes. No duplicar harness ni alterar arquitectura. Fuentes de interfaz: [E5](https://huggingface.co/intfloat/multilingual-e5-small), [llama.cpp](https://github.com/ggml-org/llama.cpp/tree/master/tools/server), [Tauri WebDriver](https://v2.tauri.app/develop/tests/webdriver/), [Qwen 3B](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct). Próximo: CI exacta, corregir durabilidad sólo con nuevos dev, investigar verificador específicamente entrenado en pares contrastivos reales agrupados, y validar raw NLI y licencia/coste de ejecución antes de activar. No ejecutar campaña física hasta tener calidad remota.


## MCF-MEM-010 — respondibilidad, retractación y extracción v4 (16/12/2026)

**IMPLEMENTED, diagnóstico real Linux; Windows exacta pendiente, 0/8, NO-GO.** Base `bf39f2858c6c0183ebe8b4960a564fad38d37a988fda68aa9614a278ccc91cbe`. CI [49922821939](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49922821939) primera ejecución FAIL por curl 55 previo a WebView2 E2E; Python 271 PASS/3 SKIP, JS 128 PASS, Rust 122 PASS/2 ignored, build CPU y 8192 PASS; [audit 49922822057](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49922822057) SUCCESS. Reintento job 153997120212: smoke WebView2 y contrato CPU PASS, E2E real in progress al corte. Añadidos 3 intentos acotados exclusivamente para transporte EdgeDriver (mismas verificaciones tamaño/firma/versión), artefacto CPU independiente del fallo de driver.

**Evidencia real de respondibilidad**: fijados E5 y Qwen 0.5B oficiales del proyecto, llama.cpp b13171 Linux, 140 dev9 (80 positivos, 60 negativos), v3 observado 175 (100/75). Diagnóstico denso sin piso, no ranking productivo. Comparación CV agrupada, umbrales elegidos sólo dev:

| Señal | AUROC dev | CV recall/abstención | v3 recall/abstención |
|---|---:|---:|---:|
| MaxScore | .7548 | .50/.8167 | .48/.6933 |
| Gap@10 | .7006 | .425/.8167 | .35/.8267 |
| LSMV@10 | .7200 | .4375/.8167 | .39/.7333 |
| NQC@10 | .7106 | .425/.8167 | .36/.7467 |
| Conjunción Gap/LSMV/espejismo | — | .375/.80 | .34/.8133 |
| Reranker máximo top-10 | .8777 | .775/.80 | .73/.6667 |
| Reranker filtrado por candidato | — | .7625/.80 | .73/.6667 |

Ningún punto de la rejilla conjunta cumple también FAR ≤ .05. Reranker opcional de laboratorio BGE-v2-m3 Q4_K_M, SHA256 y snapshot en recibo; ninguna dependencia ni descarga nueva en producto. CV reranker FAR .225, v3 .25. Juez con evidencia literal real: selección del ID correcto dev .575, v3 .43; abstención .2333/.3067; 26/46 inválidas (respectivamente). Un pasaje literal no asegura suficiencia; no entregar todos los candidatos por un único positivo. Latencia CPU Linux en recibo, no OMEN. Mantener FTS5, no alterar RRF o umbrales vigentes. No calibrar con v3.

**Contradicciones**: NLI contrastivo libre 0/18 bajo contrato (18 inválidas), JSON 6/18, 1/6 contradicciones, 0 inválidas. Ranuras cerradas 0/6 contradicciones, 0 falsas y 3/36 inválidas; no adoptar. Protección productiva nueva: retractación explícita del mismo predicado/valor literal, ES/EN, advisory revise, nunca superseder/borrar automáticamente; se conservan reglas de duda y análisis crudo separado. Pruebas unitarias y E2E readback sin cambios.

**Extracción**: v4 hash `cecae440b80747f38a0d10b86c4706ca94ac597a7ca6d8d35419f8965b4d88c9`, 196 mensajes, 96 hechos positivos (24 por cada categoría), 100 negativos. Primera ejecución prospectiva focal Rust + GGUF real: 78 TP, 2 FP, 18 FN, 77/78 finales, 1 sensible, FAIL. Los FP eran clases de alergias en inglés y transferencia de archivos en curso. Se amplían reglas generales bilingües de estas clases y actos explícitos duraderos; sin alterar dataset, prompt o esquema. Regresión corregida: v4 95 TP/0 FP/1 FN, 95/95 finales, 37/95 crudos, precisión 1, recall .98958, evidencia 1, 0/100 negativos, 0 sensibles, 0 fallback, Wilson inferiores .96114/.94333/.96114; v3 112 TP/0 FP/2 FN, 112/112 finales, 41/112 crudos, recall .98246, Wilson inferiores .96684/.93828/.96684. Ambos strict PASS sólo diagnóstico focal, no IPC Windows ni nuevo holdout independiente. E2E Windows añade v4 con hash y misma exigencia strict; no relajar gates.

**Verificación**: 17 pruebas únicas Rust focal PASS; Python 286 PASS/3 SKIP, JS 128 PASS histórico sin cambios JS; SDLC PASS. [Recibo versionado](../tests/fixtures/memory_mem010_linux_receipt.json) con métricas, clase de prueba, hashes, NLI crudo, ablation y decisiones. Los ZIP propuestos se inspeccionaron; no se importaron ni se ejecutaron sus agentes, migraciones, pruebas tautológicas ni arquitectura paralela. Fuentes de interfaz: [E5](https://huggingface.co/intfloat/multilingual-e5-small), [llama.cpp server](https://github.com/ggml-org/llama.cpp/tree/master/tools/server), [BGE GGUF](https://huggingface.co/smarttasks/bge-reranker-v2-m3-GGUF). No se acreditan las cifras de publicaciones no corroboradas ni se presume extrapolación. Siguiente: CI exacta, nuevo corpus independiente extracción, verificar una nueva señal de respondibilidad en dev, medir calidad cruda distinta del sistema híbrido. No solicitud física.

## MCF-MEM-009 — cierre focal con evidencia real (16/12/2026)

**Estado:** IMPLEMENTED; verificación focal Linux con GGUF reales, no certificación Windows de esta revisión. Candidato previo [Candidate 49897123236](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49897123236) FAIL sólo por calidad del GGUF crudo y E5 v2; [Audit 49897123247](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49897123247) SUCCESS. Windows del commit `10cef0b49f39`: multi-turn functional_status PASS, reinicio y aislamiento PASS, 270 Python PASS/3 SKIP, 128 JS PASS, 117 Rust PASS/2 ignored; build, CPU 8192 y WebView2 PASS. Extracción v1 40/40, v2 119/120, 118/119 categorías finales y 0/100 negativos, raw 45/119, sin fallback; multifactual 3/3. No transferir estos PASS a un commit posterior.

- E5: metadatos/prefijos correctos; coseno de mismo texto con query/passage 0.960819, 384 dimensiones, norma unitaria. Medición nativa Rust/SQLite Linux con GGUF fijado b13171: canonical R@10 78.75%, abstención 90%; v1 85%/80%; v2 73%/80%; nuevo v3 73%/50.67%, 80 notas/175 consultas. 735 consultas con paridad Python de top10, floor, RRF adaptativo y diagnósticos nativos. El nuevo v3 se congeló antes de puntuar, contiene 55 distractores y 75 negativos; mantiene exactamente los umbrales MEM-004. E5 normal NOT_ACCEPTED, FTS5 permanece operativo.
- Ablaciones: k adaptativo no recupera ningún positivo perdido por el floor. Sin floor v2 R@10 98%, abstención 22%; v3 R@10 89%, abstención 0%. Archivo gate_frontier.py del propietario ejecutado en dev real 50 notas/140 consultas: coseno AUC .752, margen .643, z .649, léxico .556; a abstención 80%, recall .537/.450/.388 y z|lex sin solución. Candidato distinto con vetos de tipo + rescate relativo (.81, z>=3, margen>=.015) congelado antes de holdout: v2 75%/89%, v3 74%/69.33% (FAIL), no se incorpora. Un verificador GGUF de respuesta literal top3 en dev obtuvo 36.25% recall y 88.33% abstención, no se integra. No importar sqlite-vec, zerocopy, tabla v6 ni aceptación léxica incondicional del ZIP ajeno. Sin cambios en esquema o dependencias.
- Extracción: nuevo v3 210 mensajes, 114 hechos positivos/100 negativos, 10 turnos mixtos. Primera corrida Linux con Qwen fijado y parser Rust real 112/114 TP, 2 FP temporales, categorías 110/112, 0 sensibles/no fundamentados, ningún fallback simulado; punto/strict FAIL por negativos. Se corrigieron familias generales de eventos en curso (pasivos operativos, carga/descarga/limpieza, etc.) y clasificación de atributos posesivos, sin aflojar privacidad ni editar los casos. Segmentación segura de turnos mixtos: sólo declaraciones completas, omitir preguntas/estados temporales reconocidos, veto global de privacidad e instrucciones, rechazo de contexto ficticio/hipotético, sin fallback parcial. Rechazo de contraseña aunque el mensaje describe un gestor: conservar política conservadora.
- Segunda corrida del mismo v3 (regresión, no ciega), después de la corrección: 112/114 TP, 0 FP, precisión 100%, recall 98.25%, clasificación final 112/112 (cruda 42/112), 0/100 negativos, 0 sensibles/no fundamentados/fallback; strict PASS, Wilson inferiores .9668/.9383/.9668. Dos hechos siguen omitidos. Recibo diagnóstico versionado: [memory_mem009_linux_receipt.json](../tests/fixtures/memory_mem009_linux_receipt.json). No acredita la clasificación cruda ni sustituye Windows nativo.
- Revisión: tres NLI few-shot reales, mejor 8/18, 0/6 contradicciones; caso original neutral, no adoptar. Producto degrada duplicados no idénticos sugeridos por GGUF a incierto, conserva ambos; comparación cruda diagnóstica intacta. Sin aplicación automática.
- CI nativa nueva debe ejecutar los tres holdouts (v1/v2/v3), probar prefijos/pooling, paridad cruda/abstención, extracción nueva y lifecycle. Raw scores sintéticos se exportan en artefacto separado con SHA, no en datos reales ni en recibo de reinicio. No aprobar por regresión de casos ya observados. No campaña física antes de cerrar bloqueos remotos. **0/8, NO-GO.** Ver `tests/fixtures/memory_mem009_linux_receipt.json` y TRACEABILITY.


## Incremento MCF-MEM-008 — 16/12/2026

**IMPLEMENTED, Windows exacta pendiente, NO-GO, 0/8 gates.** Base [ce7b02d74188](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/ce7b02d741884cc625ab5eba3c9c023f532e33ab59488a265992b122c0f36189), [Candidate 49876399381](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49876399381) FAIL durante verificación de paridad holdout v1 por archivo ausente tests/fixtures/memory_eval_holdout_v1.sha256; [Audit 49876399450](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49876399450) SUCCESS. La medición IPC Rust/Windows ya había devuelto E5 canónico MRR .75833 / Recall .7875 / 36/40 negativos; v1 .84583 / .85 / 32/40; v2 .725 / .73 / 80/100. Extracción v1 40/40, 0/40; v2 118/120 TP, 1 FP temporal, 117/118 categorías y 43/118 crudas. Revisión 6/8 y par de contradicción crudo duplicate. No se completó E2E integral ni reinicio. No trasladar PASS entre commits.

Integración: manifiesto v1 recupera el digest **ya fijado** en Rust (eff871286d3ffa83fcabe7697841abef6d2bd01c00f1bf6e731c174781846c4b), verifica cuatro pares antes del E2E; no genera locks en CI ni normaliza bytes. Extracción: filtro por estado transitorio, evidencia literal de afirmación completa (no perder negación/calificadores), hasta tres declaraciones independientes del mismo usuario, máximo 8192 bytes y 2048 por llamada, cancelación/errores sin propuesta intermedia y fallback separado. Sin TTL ni nueva migración. Revisión: incertidumbre ante hipótesis, cambio explícito de mismo atributo, oposiciones de preferencia verificadas por regla; no usa Jaccard ni confianza para sobrescribir. El modelo puro se sigue evaluando sobre el mismo par en LAB, sin cambiar criterio; duplicados semánticos no literales pasan segunda verificación, pero ésta no asegura verdad. Ningún cambio automático.

E5: el corpus v2 tiene 25 notas, máximos nativo 16 candidatos densos/6 lexicales; **27/27** fallos positivos carecen de candidato denso y 25/27 de ambos. No es el orden RRF. Prueba real del GGUF E5 con seis variantes de consulta, siete variantes de representación de nota y combinaciones en desarrollo v7 (15 positivos/18 negativos): 14/15 recall de base, 14/18 abstención; ninguna mejora recall sin regresión. Ventana de 100 por modalidad y cap FTS híbrido 100, mantiene cos .82, RRF .4/.6 k60, veto y máximo final. Caso unitario 40 distractores de identificador recupera el correcto, sin aceptar bajo piso. Los 560 top-10 de los corpus anteriores permanecen idénticos en réplica de diagnóstico 30→100. El runtime ordinario ahora exige canónico + ambos independientes antes de indexar; si falla, detiene encoder y mantiene FTS5. Solamente fixture CI fijado por SHA/ruta dentro de LAB puede activarse para diagnóstico, con etiqueta LAB_DIAGNOSTIC_ONLY; E2E verifica rechazo normal si falla generalización y reinicio/reindexado borrado sin convertir diagnóstico en PASS. Las métricas permanecen NOT_ACCEPTED en v2. Se reutiliza la identidad LAB verificada al iniciar Tauri (sin recorrer archivos WebView activos durante cada IPC); el recibo multifactual se publica sólo después de limpiar candidatos y desactivar análisis. El diagnóstico de revisión cruda es de solo lectura y también permite el perfil físico formal de cuenta aislada sin imponer otro perfil.

Evidencia real Linux, llama.cpp b13171 verificado, GGUF fijados por SHA, Rust 1.100.1: [recibo sintético único](../tests/fixtures/memory_mem008_linux_receipt.json), SHA256 e4064477aaf709c413a960ef150ef7d85aab7973be33048d10d358774e5dd1eb. Módulos originales de extracción, evaluación, SQLite y funciones de ranking compilados en arnés aislado; **34/34 Rust PASS**, no Tauri ni ciclo de motor Windows. E5: paridad top-10 Rust/Python exacta en los 560 casos, métricas idénticas a Windows anterior; v2 aún FAIL Recall .73. Extracción sin fallback ni staging IPC: v1 40/40 TP y 0/40 negativos, v2 120/120 TP y 0/100 negativos, precisión y recall 1.0, 119/120 categorías finales (49/120 crudas), 120/120 grounding, 0 sensibles; ambos Wilson strict PASS, 5/5 hechos en dos mensajes multifactuales. Los corpus ya observados son regresión, no nuevo holdout ciego. Revisión cruda prioritaria Qwen: duplicate + verificador valid, FAIL; cuatro prompts sobre 12 pares de desarrollo: 4/12, 2/12, 2/12, 4/12, no adoptados. No inferir éxito de IA a partir de reglas.

Local: Python 273 total (270 PASS, 3 SKIP), JS 128 PASS, SDLC PASS, Rust focal 34 PASS. No prueba física ni build completo Windows nuevo. Mantener .82, umbrales, hashes, dependencias, esquema SQLite v5, main exclusiva y ausencia de descargas a usuario. Fuentes: [E5 model card](https://huggingface.co/intfloat/multilingual-e5-small), [gramáticas llama.cpp](https://github.com/ggml-org/llama.cpp/tree/master/grammars), [SQLite FTS5](https://www.sqlite.org/fts5.html). Ruta inmediata: CI nativa exacta con paridad, multifactual, matriz, retiro del encoder no aceptado, A/B/A, reinicio y aislamiento; luego mejorar recall con desarrollo separado y calidad GGUF pura sin aflojar evaluación; nueva prueba prospectiva independiente antes de aceptación. No solicitar intervención física. Madurez histórica 73.39% no recalculada.

---

## Incremento MCF-MEM-007 — 16/12/2026

**IMPLEMENTED; 0/8 gates, NO-GO.** Base [700ce81782a0](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/700ce81782a0005772b434035109a0b9a890c916e54faaad815974c0aae01f14), [Candidate 49872436436](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49872436436) en ejecución al corte; Python/JS/Rust, build Windows, CPU contrato 8192, paquete y WebView2 smoke reportados PASS para dicha base; [audit 49872436190](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49872436190) SUCCESS. No transferir PASS al nuevo SHA.

Ablación real con los pesos E5 y Qwen 0.5B fijados, llama.cpp b13171 CPU Linux: 20 positivos/10 negativos sintéticos de desarrollo. Prompt base 20/20 evidencia correcta, 5/20 etiqueta cruda y 10/10 negativos crudos; few-shot 19/20 evidencia y 12/20 etiqueta cruda, 10/10 negativos; schema de sólo evidencia 0/20 y 0/10; salida libre con JSON al final 0/20 y 0/10. Segunda clasificación aislada 0/20; NLI zero-shot 2/8. No adoptar variantes que pierden cobertura o introducen falsas certezas. Conserva prompt de generación, mueve clasificación de actos explícitos a reglas independientes más amplias; conserva etiquetas crudas y matriz de confusión por categoría, negativos por familia, Wilson y fallback separado. Nueva revisión simbólica estrictamente literal afirmación/negación del mismo atributo, sin aplicar decisiones. Registros de desarrollo, prompts y salidas auténticas: `tests/fixtures/memory_dev_v7_receipts.json` (no acreditación). Fuente técnica: [llama.cpp gramáticas](https://github.com/ggml-org/llama.cpp/tree/master/grammars), [Constraint Tax](https://arxiv.org/abs/2605.26128); la hipótesis no equivale a resultado sobre este GGUF.

Extracción v2 real Qwen Linux con réplica Python de filtros (sin fallback simulado, sin staging SQLite ni IPC, no acredita Rust): 118 TP, 1 FP, 2 FN; precisión .99160 (Wilson inferior .95393), recall .98333 (inferior .94126), clasificación 117/118=.99153 (inferior .95355), cruda 45/118; evidencia literal 119/119, 0 sensibles, 1/100 negativos aceptados (estado temporal de un objeto). Por veto de negativos, point/strict ambos FAIL. Se congela este resultado sin ajustar sobre el holdout. Recibo sintético con filas y salida cruda: `tests/fixtures/memory_extraction_holdout_v2_linux_receipt.json`. No sustituye E2E real.

Gate recuperador: comparación de identificadores explícitos, negación acotada, evidencia de precio/saldo y marca; no obliga coincidencia léxica general ni altera cos .82/RRF. Letras/nombres y montos escritos pueden causar falsos negativos; no es NLI ni garantiza relevancia. Datos: vectores reales, ranking réplica Python FTS5/cos/RRF, sin IPC Rust local. Canónico: MRR .75833, recall .7875, abstención 33→36/40. Holdout v1: MRR .84583, recall .85, abstención 31→32/40. Prospectivo v2: MRR .725, recall .73, paráfrasis .64, sinónimo .62, crosslang .64, exacta 1, abstención 48→80/100 (55/75 near-miss, 25/25 distante). **NOT_ACCEPTED prospectivo por recall**, sin ajustar al test. Dev 14/15 recall conservado, negativas 3→14/18. No confundir esta evidencia con CI Windows ni relajar el criterio .75. Mismo ranking Rust en producción y benchmark; recibo sintético de los candidatos léxicos/densos y top-10 permite verificar paridad de ranking y métricas en Python, no igualdad de embeddings entre runtimes.

Holdouts v1 intactos; nuevos v2 congelados por SHA: extracción 120 positivos/100 negativos, 30 por categoría, `42b291007c2a4eebf1847563229a407f1cbcc01d57648fa7354b3afc6e72e841`; recuperación 100 positivos/75 near-miss/25 distant, `225513b2151ab779fa01f534278cf9270901676eb844f2d47e735b5265e1423a`. Conjuntos sintéticos de desarrollo separados; no se invierten sus resultados en aceptación. Persistencia v5, borrado y reindexado conservados, no retener embedding eliminado ni añadir ONNX/SQLite-vec. E2E primero v1 y v2; fallo de calidad diferido conserva pruebas funcionales, no transforma el fallo en PASS.

Verificación local: 271 Python (268 PASS, 3 SKIP), 128 JS PASS, verificación estructural SDLC 16 familias/19 requisitos PASS; Rust/Windows del incremento pendientes. Ruta crítica: CI exacta, calidad de extracción/revisión y recuperación v2; corregir sólo con desarrollo separado, luego E2E A/B/A/reinicio/aislamiento y único candidato físico. No solicitar al propietario otra prueba todavía. 73.39% histórico no recalculado.

---

## Incremento MCF-MEM-006 — 16/12/2026

**IMPLEMENTED, Windows CI exacta pendiente; 0/8 gates, NO-GO.** Base exacta [c51a4ba50565](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/c51a4ba505654a90e47d77036cf3ca679942bc71cdac10044d45aaf6740d7d01), [Candidate 49864877115](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49864877115) FAIL por variable `fixture` (dict de chat sobrescrito por Path del encoder) durante A/B/A; [Audit 49864877027](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49864877027) SUCCESS. CPU real 8192 y build PASS. Encoder E5 admitido y gate canónico Rust/Windows PASS (MRR .75833, Recall@10 .7875, abstención 33/40); extracción 6/6 positivos, 3/6 categorías, 2/6 negativos admitidos; revisión incierta. Reinicio no ejecutado. No transferir PASS al nuevo SHA.

Corrección exacta del E2E con comparación de ID/título/mensajes; extracción compacta probada con GGUF real Qwen 0.5B (7/7 positivos de diagnóstico, 4/7 categorías crudas; las reglas de categoría son independientes de la evidencia que selecciona el modelo); filtros conservadores de privacidad, temporalidad, incertidumbre y afirmación personal; candidatos explícitos nunca computan como extracción. Revisión simbólica limitada (duplicidad exacta, gustos aditivos y cambio de residencia declarado) y revisión GGUF/segunda verificación diferenciadas por origin. Sin sustituciones automáticas. Benchmark IPC congelado de 40 positivos + 40 negativos con Wilson, métricas crudas/finales separadas, y ocho pares de revisión; no utiliza respuestas esperadas en las llamadas al modelo. El resultado crudo del GGUF (Linux, sin filtros) en el nuevo corpus fue 40/40 positivos y 40/40 negativos con propuestas, 18/40 etiquetas correctas, 4 spans no literales: insuficiente. También se ensayaron dos verificadores binarios, descartados por no aportar calidad suficiente. No declarar que el filtro acredita comprensión del modelo. Nuevo corpus E5 30 notas/160 consultas, hash fijado, diagnóstico con embeddings reales b13171 y réplica Python: MRR .84583, Recall@10 .85, paráfrasis .80, sinónimo .71667, multilingüe .86667, exacta 1.0; abstención 31/40, inferior a 80%; por tanto no acredita generalización. Evaluación Rust opcional de QA y gate adicional CI, no altera umbrales canónicos.

Migración aditiva v4→v5 (conserva tablas, IDs, revisiones y candidatos v4; no abrir DB v5 con binario anterior): sólo digest normalizado de olvido individual/revisión, transaccional; bloquea repropuesta GGUF/regla y aprobación editada, permite reintroducción manual deliberada. No conserva texto/evidencia/vectores en la lápida; digest no es anonimización. Borrado total elimina también lápidas y desactiva memoria; si luego se reactiva y se vuelve a declarar un dato, puede proponerse nuevamente. No garantiza detectar paráfrasis de lo borrado, ni borra historial/copias. Nuevo E2E prueba olvido, búsqueda, re-extracción exacta y reindexado con encoder activo. Captura snapshots RAM/commit Windows (no picos por proceso ni física). No introducir ONNX, NLI externo, sqlite-vec, scripts ajenos, dependencias nuevas, ni registros de texto sensible. Windows/Rust, aceptación del holdout, ciclo físico y G7 pendientes. No instalar candidato no aceptado.

Fuentes: [gramáticas llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md), [SQLite FTS5](https://www.sqlite.org/fts5.html), [SQLite migraciones](https://www.sqlite.org/lang_altertable.html). El benchmark de memoria es sintético, no PAWS-X ni LongMemEval ejecutados. Prioridad: comprobar CI exacta, mejorar calidad real de extracción/abstención y revisión, revalidar E5 independiente; posteriormente una única campaña física.


## MCF-MEM-005 — resolución focal y diagnóstico real (16/12/2026)

**Baseline verificada:** main `6bbe4671b8a2182e75461253aed2dd817318f56dac6d7dff055c716e95e5faf8`, única rama; CI exacta del relevo 49861443950 seguía ejecutándose al corte, auditoría 49861443885 SUCCESS. CI MEM-004 49852888696, job 153616750891, FAIL antes de iniciar encoder, no error de calidad de ranking. Los datos reales de laboratorio fueron descargados y rehasheados en entorno de desarrollo Linux, no en HP OMEN.

| Fixture | SHA-256 | bytes | contexto | dimensión | Resultado |
|---|---|---:|---:|---:|---|
| TwinSunsLLC Q8_0 | e011debc1208e31bf7b6aebee2d9fc8bd2ca11694a77ed66ac9d0c9d0a877c93 | 132439008 | 511 | 384 | FAIL admisión, archivo íntegro |
| cstr Q8_0 | 0a34067a40f25d3149b36885faa62bee0e5284d0f9edc102acfc00e115d953e8 | 131624960 | 512 | 384 | FAIL runtime b13171: falta token type count |
| janusz-bit Q8_0 | 3a98dd889ee152d923991c60df2fad21e39f7441a5ee302a0a050d5137993b60 | 132440544 | 512 | 384 | PASS metadatos/estructura e inferencia Linux; Windows pendiente |

Nuevo [fixture MIT fijado](https://huggingface.co/janusz-bit/multilingual-e5-small-gguf/tree/57c0a8f1481a66ca991375e4f87311c9e4bd0cc5): GGUF v3, bert, 197 tensores, 33 claves, 12 bloques/cabezas, pooling mean=1, tokenizer.ggml.token_type_count=2, Q8_0 + F32, 125608056 bytes de tensores, offset 6832480, alineación 32, tipo GGUF 7. Ver `config/lab_embedding.lock.json` y `tools/check_model.py --encoder-lock`. El archivo anterior falla exactamente `native_context < 512`; el parser no está defectuoso para este corte. Segundo candidato probó que aprobar geometría no equivale a runtime. No se cambia contexto, dimensión, límites RAM/commit, autenticación ni umbrales; E5 sólo CI LAB, no producto predeterminado.

Diagnóstico auténtico Linux: [llama.cpp release b13171](https://github.com/ggml-org/llama.cpp/releases/tag/b13171), commit `88405c1afe4557e6e90e078650d94d61a3a568aa`, tar Ubuntu x64 SHA-256 `9dfd06783e12d2d03db426fa77497f380acea847b8b3ce1c24b9d6b11b401e9b`, 23947989 bytes; version reportada build 13171. Ejecutado loopback autenticado, 2 hilos, contexto 512, batch/ubatch 512, pooling mean, CPU, device none, -ngl 0, un slot, /v1/embeddings, prefijos query/passage. Dos vectores de smoke 384d; 40 notas + 200 consultas reales del corpus fijo, sin modificar etiquetas ni umbral cos .82/RRF. Réplica Python de FTS5 + filtro denso/RRF Rust (no binario Tauri): baseline coincidió con CI de entrada, MRR@10 0.3546875, Recall@10 0.36875, abstención 28/40. Híbrido MRR 0.7583333, Recall@10 y @5 0.7875, MRR exacta 1.0, paráfrasis .7458333, sinónimo .475, crosslang .8125; Recall@5 paráfrasis .825 vs .075, sinónimo .5 vs .2; abstención 33/40=82.5%; cos de pareja E2E .87659238. Supera umbrales en la réplica, NO equivale a gate Rust/Windows ni aceptación semántica física. No se incluyeron los pesos ni el runtime en git.

Extracción: Qwen 0.5B Q4_K_M SHA fijado `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`, mismo runtime Linux, contexto 8192, temperatura 0, JSON schema y límite 384 tokens, respuestas finalizadas stop. Prompt anterior: 0/3 hechos positivos y 0/3 negativos; 230 tokens de entrada/6 salida en el caso canónico. Con prompt compacto y un único evidence literal, 168 entrada/34 salida, modelo produjo el hecho canónico real (categoría preferencia, confianza 5). Exploración de 12 casos: 6/6 positivos generaron evidencia válida pero categorías imprecisas; 6/6 negativos abstención. Holdout distinto de 12: 4/6 positivos con evidencia, 3/4 categorías correctas, 5/6 negativos sin salida y 1 negativa con texto inventado no grounded (rechazado por validación literal); por tanto 0 negativos admitidos en la réplica de checks. Cobertura 66.7%, todavía insuficiente para afirmar memoria inteligente terminada. No hay boost de confianza, fallback no cuenta, no auto-commit, misma SQLite v4. No se presentó salida como certificación IPC. Nuevo E2E incorpora el holdout (mantiene prueba original); incertidumbre de revisión es resultado seguro, no éxito de clasificación. Habilitación semántica sigue supeditada a umbrales originales.

Ingeniería: diagnóstico de admisión por condición; regresiones de 511, dimensión/contexto/arquitectura/tamaño, identidad y geometría de fixture; E2E distingue rechazo de ranking completo vs fallo IPC/proceso, captura evidencia antes de salida no cero por calidad diferida y permite reinicio funcional sólo desde recibo completo. Aislamiento independiente después de smoke. UX: no volcar JSON de diagnóstico en el panel de memoria. Python local 260 PASS/3 SKIP (263 total), JS 128 PASS; SDLC 16 familias/19 requisitos PASS estructural, py_compile y node --check PASS. Rust/Windows y nueva CI NOT RUN localmente (Linux, sin Rust); no transferir PASS anterior. 73.39% histórico, no recalculado; 0/8 gates, NO-GO.

Próximo: CI exacta de este incremento, analizar métricas Rust, E2E incluyendo extracción, A/B/A, cancelación, reinicio/aislamiento; corregir cobertura/revisión sin ocultar incertidumbre. No instalar candidato fallido ni solicitar campaña física antes de cierre remoto. Después perfil funcional aislado sin cuenta obligatoria y PhysicalFull, offline/rollback/G7.

---

## Corte ejecutivo vigente — MCF-DIR-CLOSE-005 · 16/12/2026

Fuente de código auditada: [2cc850f8c25f](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/2cc850f8c25f4f71c80a961659c095855bc8a3e23f59d66d327d28e6fb48f71b) (MCF-MEM-004). Rama main confirmada como única. [Candidate 49852888696](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49852888696) FAIL; [Audit 49852888462](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49852888462) SUCCESS. Job Windows 153616750891: 257 Python ejecutadas (249 PASS/8 SKIP), 128 JS PASS, 102 Rust PASS/2 ignored (la repetición aislada del benchmark no se suma). Build desktop/native/C#, CPU 8192, paquete, staging funcional sin cuenta dedicada y Desktop smoke sin modelo PASS. Multi-turn real alcanzó CRUD/reversión v4, validación de transacción de propuesta, revisión no vinculante y SHA del encoder; falló al admitir el encoder GGUF E5 (mensaje exige arquitectura admitida, 384 dimensiones, contexto >=512 y <=512 MiB). La condición exacta no se ha aislado. Reinicio y comprobación final de aislamiento omitidos. Extractor: 1491 ms, model_facts=0, accepted=0, fallback=true, proposal_count=1; revisión 2985 ms, uncertain. No equivale a extracción ni contradicción inteligente certificadas. No se obtuvo recibo de calidad semántica. Artefactos de [evidencia](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49852888696/artifacts/17027730473) y [48 capturas](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49852888696/artifacts/17027049996) publicados por CI; no inspeccionados byte a byte en este relevo.

Ranking Rust MCF_MEMORY_BM25_EVAL, corpus sintético fijo 40 notas/200 consultas: MRR@10 .3546875, Recall@10 .36875, nDCG@10 .35827166; por familia MRR exacta 1.0, paráfrasis .0625, sinónimo .20, crosslang .15625; abstención 28/40 negativas. Mantener el benchmark y los umbrales MEM-004; no cambiar etiquetas ni relajar admisión para obtener verde. 73.39% es matriz histórica no recalculada; 0/8 gates formalmente aceptados; NO-GO. Esta actualización documental no cambia código ni transfiere el PASS de una revisión a otra.

Orden: (1) reproducir rechazo E5 contra metadatos reales del fixture fijado y parser GGUF, registrar condición exacta; resolver sin rebajar validación; separar errores de integración de NOT_ACCEPTED por calidad, mantener FTS5 funcional. (2) corregir extracción real y evaluar abstención/precisión; fallback identificado no acredita GGUF. (3) ejecutar regresiones y CI exacta de la corrección, completar multi-turn/reinicio/aislamiento; congelar único candidato verificable. (4) perfil funcional aislado en cuenta habitual, sin recompilar/descargar por rutina ni tocar datos personales. (5) cerrar PhysicalFull G0-G7 con CPU/Pascal, ciclo de vida, offline/rollback, UX humana y aceptación del propietario. No volver a ejecutar R6/R7.3 por costumbre ni instalar el candidato MEM-004 fallido. El [mandato único](DIRECTOR_MASTER_PROMPT.md) sustituye órdenes operativas históricas; conservar los cortes siguientes como evidencia, no como instrucciones vigentes.

---

> Cortes y registros históricos: no son el estado ni instrucciones operativas vigentes.
## MCF-MEM-004 — Aprobación durable, reversión y evaluación ampliada (16/12/2026)

**Corte de entrada:** [202aeaabe8de](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/202aeaabe8de446ca140626e746c58060e005532a55054dc88841141c5e69012). [CI Candidate 49848645054](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49848645054) FAIL en extracción real Qwen 0.5B: 5,091 ms, cero propuestas aceptadas, sin error IPC; Rust 97 PASS/2 ignored, JS 128 PASS, build y contrato CPU 8192 PASS. No se ejecutó el encoder ni el resto del E2E real de dicho SHA. [Auditoría 49848645017](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49848645017) SUCCESS. No es certificación física.

**Incremento IMPLEMENTED; compilación y CI exactas pendientes.** Migración SQLite 1/2/3→4 atómica, nuevas propuestas persistentes separadas de recuerdos (30 pendientes, expiración al abrir/consultar después de 7 días), extracción literal con evidencia, recuento de hechos aceptados/rechazados y sugerencia explícita por regla marcada distinta del GGUF. Descartar borra la fila; aprobar alta o revisión consume candidato y escribe en una transacción inmediata; repetición, objetivo modificado o ausente y expiración se rechazan. Pausar, desactivar extracción y olvidar recuerdos/revisiones purgan pendientes para impedir resurrección. No conservar texto de candidatos rechazados como auditoría. Borrado no forense; no elimina historial/copias existentes. Reiniciar conserva pendientes mientras estén vigentes. Binario v3 no debe abrir DB v4.

Comparación de vecinos: hasta 4 coincidencias léxicas y hasta 8 totales incluyendo la categoría reciente; no clasifica similitud como contradicción por sí sola. Revisión GGUF directa y escéptica serializadas en mismo motor; fallo o desacuerdo indica incierto; sin acción automática. Restaurar versión anterior consume revisión seleccionada y archiva la actual en la misma transacción, con invalidación FTS/vector/uso por cambio de texto. No es NLI externo ni consolidación semántica automática. La UI conserva la edición y exige confirmación explícita. 

Benchmark sintético fijo: 40 notas, 160 positivas (40/familia exacta, paráfrasis, sinónimo, multilingüe) y 40 negativas, incluidas distractoras de vocabulario solapado. Réplica Python SQLite 3.55.0: MRR@10 0.3546875, Recall@10 0.36875, nDCG@10 0.35827; exacta 1.000, paráfrasis 0.0625, sinónimo 0.200, multilingüe 0.15625; 28/40 abstenciones. No es evaluación externa ni muestra representativa. La aceptación real usa ranking Rust, requiere MRR ≥ .55, Recall@10 ≥ .75, MRR ≥ .45 por familias no exactas, mejora Recall@5 ≥ .10 en paráfrasis y sinónimo, ninguna regresión exacta ni abstención y ≥80% abstención; comparación agrupada por nota con prueba de signos descriptiva (no Wilcoxon ni garantía poblacional). Si hay vector actual y no supera el filtro coseno, no se rescata por RRF; si falta vector, FTS5 sigue disponible. Encoder GGUF CPU opcional, sin nueva dependencia, sin descarga del propietario. La CI conserva y separa la prueba real de calidad del GGUF de la ruta explícita; un fallback no la convierte en PASS. 

Referencias: [LongMemEval](https://arxiv.org/html/2410.10813), [Mem0](https://arxiv.org/abs/2504.19413), [E5](https://huggingface.co/intfloat/multilingual-e5-small), [SQLite FTS5](https://www.sqlite.org/fts5.html), [Tauri WebDriver](https://tauri.app/develop/tests/webdriver/). No incorporar ONNX, sqlite-vec, NLI, WebdriverIO ni Inno Setup sin brecha reproducida. Mantener Tauri/WebView2 y paquetes verificados; no borrar datos/modelos/backups al desinstalar. Sin certificación física, NO-GO. 


## MCF-MEM-003 — Memoria inteligente con revisión (16/12/2026)

Línea base comprobada: [9fa06c5a365b](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/9fa06c5a365b87ff83a25f8fab79e2dfef60cbc45986518d75ebda1c4c9f2e82), [Windows Candidate CI SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251878), [Dependency Audit SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251853). CI previa: Python 249 PASS/6 SKIP, JavaScript 125 PASS, Rust 89 PASS/2 ignored; inferencia real CPU, 8192, WebView2 y A/B/A. No confundir con el incremento siguiente.

Incremento IMPLEMENTED, validación CI/Windows y equipo físico pendientes. Persistencia SQLite schema 3, migración 1→2→3 y 2→3 transaccional; el ejecutable v2 debe rechazar schema 3, no abrir datos migrados con binarios antiguos. El usuario puede revisar, editar, rechazar y borrar. No se activa por defecto extracción GGUF ni recuperación densa. No hay descargas automáticas ni nuevas dependencias. 
R05/R07/R10/R13: extracción y comparación GGUF (memory_intelligence.rs/engine.rs), revisión y cascada (long_memory.rs/memory_v3.sql), recuperación híbrida (memory_semantic.rs), evaluación fija (memory_eval.rs/tests/fixtures/memory_eval.json); tests Rust, Python SQLite y WebView2. Todos los resultados del incremento etiquetados por entorno.


## MCF-MEM-002 — Memoria inteligente local v2 (15/12/2026)

Base exacta `5d241308480b708eef1192f64f5570cc44ad9db6bef4e19e25f640097ed123a5`: [Candidate 49730013901](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49730013901) y [Audit 49730013912](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49730013912) SUCCESS (CPU, WebView2, memoria y LAB aislado); [CPU histórico](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49730013901/artifacts/16968591582). No transferir PASS al incremento.

**IMPLEMENTED / pendiente nueva CI:** SQLite v2 normalizada, FTS5 Unicode61 + BM25 y prioridades, migración atómica que conserva todos los UUID/textos/alcances/duplicados v1, 2000 notas / 512 KiB / 1024 bytes por nota, categorías, importancia, deduplicación conservadora sin sobreescritura, revisión de similitud y fusión explícita transaccional, sugerencias offline opt-in desde mensajes del usuario sin guardar automáticamente, búsqueda por relevancia, registro acotado de usos por operación/chat/turno sin duplicar contenidos. Recuperación en cada solicitud con máximo 32 candidatas y 600 tokens adicionales de memoria medidos por plantilla y tokenizer del GGUF; no desplaza historial, salida ni margen. Pausa/borrado preservan control del usuario. No embeddings, modelo adicional ni dependencias nuevas; no extracción LLM automática ni clustering periódico. No afirmar recuperación semántica, borrado forense o aceptación física.

Pruebas locales: SQLite 3.55.0, 5 regresiones de esquema FTS5 (incluidas integridad, Unicode, VACUUM, cascada, rollback y borrado observable), suite Python 252 PASS/3 SKIP, JS 125 PASS/0 FAIL; ver CI para el resultado nativo definitivo. Rust y nueva E2E Windows/GGUF se ejecutan en CI exacta; no disponibles localmente. Mantener 0/8 gates y NO-GO formal. El binario anterior no abre v2: antes de actualizar datos normales validar candidato exacto en LAB y conservar copia previa deliberada del archivo personal con la app cerrada; no copiar automáticamente datos privados ni restaurar versiones borradas. Los cortes históricos debajo no son instrucciones vigentes.


## MCF-DIR-RECOVERY-FINAL-001 — corte auditado y regresiones

**Base verificada:** `252162fea9e3ac80bb4b43dda60fe4d1bcd2578c2298e11907073a93b8ddce55`, única rama main. [Candidate 49702684900](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49702684900) y [Quality 49702684902](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49702684902) SUCCESS. Logs Windows: 245 Python PASS/1 SKIP, 117 JS PASS, 85 Rust PASS/2 ignored (447 PASS de estas tres suites); CPU real 8192 (8144 entrada + hasta 16 salida + 32 margen), E2E WebView2, zoom 200%, alternancia A/B/A y reinicio con memoria persistente y borrado/readback PASS. [CPU 16956094235](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49702684900/artifacts/16956094235): ZIP interior 31,499,269 bytes, 61 archivos, SHA-256 `6de923032b41ffb800af68c6cf4842e946174cf533f995914954e52215a500bd` MATCH según CI; no descargado/rehasheado en este entorno. No GPU física ni aceptación del propietario.

**Incremento MCF-DIR-RECOVERY-FINAL-001:** selección de memoria por alcance Siempre/Por coincidencia (léxica, explícita y compatible con notas anteriores); búsqueda, capacidad UTF-8 en tiempo real, Recordar desde el mensaje del usuario sin auto-guardar, conteo de notas realmente insertadas en Budget, restablecimiento de generación. Nuevo arranque funcional aislado por UUID en cuenta Windows normal, verificación independiente de SHA/HEAD, marcador LAB, reanudación y revalidación de payload, sin compilar ni descargar modelos. CI incorpora staging y E2E sobre este perfil con ruta Unicode y espacios; prueba ausencia de datos normales. No cambia gates PhysicalFull ni seguridad de datos. Los nuevos resultados Windows/Rust/GPU son NOT_RUN hasta confirmación por SHA.
 
| Defecto/requisito | Causa y corrección | Evidencia objetivo |
|---|---|---|
| R05/R07 memoria ocupa contexto sin selección | Inserción indiscriminada; alcance persistente opcional y coincidencia de palabras en la solicitud final | Rust selección/legacy/borrado; E2E reales primer turno sin coincidencia y segundo con coincidencia; Budget |
| R10/R13 notas difíciles de localizar y crear | Lista no filtrable y sin acción desde chat, límites agregados sólo servidor; búsqueda, Recordar como borrador y validación de capacidad | DOM fixture reproduce ausencia y aprueba tras implementación |
| R10 generación | No había restablecimiento explícito de valores de muestreo; reset no afecta modelo/perfil de carga | DOM fixture |
| R12/R15/R17 prueba funcional confundida con certificación | Perfil de Tauri ya existente sin procedimiento de usuario consolidado; preparación por archivo exacto + recibo reutilizable + env sólo hijo | Cuatro regresiones Python, E2E Windows con UUID y datos separados |
| G3/G5/G6/G7 | Hardware, aislamiento de red, recuperación, UX humana y aceptación aún pendientes | Evidencia HP OMEN nueva; no inferir desde runner |

Revisión de alcance pendiente (no ocultar): el renderer usa un subconjunto Markdown seguro y código plano, sin resaltado sintáctico completo; no hay UI para system prompt/global de hilos ni control explícito de Flash Attention. La ventana se protege con rechazo previo, no con compactación/resumen recuperable. La memoria manual y búsqueda léxica no son extracción automática ni ranking semántico. Capacidad 32/4096 bytes se conserva. La interfaz aún requiere revisión humana y física; no se declara WCAG conformante. El paquete CPU no contiene runtime CUDA; el dual exacto requiere ensamble de runtime local validado. La recuperación de un cierre con texto aún no persistido sigue limitada a datos ya confirmados.

No se incorporan dependencias ni modelos. No se modifican límites de seguridad ni aceptación. Las cifras anteriores son cortes históricos; mantener 0/8 gates sin nueva aceptación.

## MCF-MEM-001a — Regresión de interacción avanzada

Base `09a42394bad059221155e3075e3548ce92a65034d71e1233dae766380f636b2e`: [Candidate 49700685002](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49700685002) job 153096984942. Python, JS, 85 Rust PASS (2 ignored), build, herramientas, paquete CPU, instalación y Desktop smoke PASS (zoom 200%, CRUD/pausa/borrado de memoria), CPU 8192 real PASS. [Quality 49700684938](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49700684938) SUCCESS. Multi-turn FAIL en `advanced_controls_disclosed` porque el test presupuso que details estaba cerrado pese a nuevo contrato de navegación Generación que lo abre. A/B/A y reinicio no ejecutados. El guion ahora comprueba apertura directa, cierre condicional observado y reapertura; no cambia el producto para encajar con la prueba. Se requiere nueva CI. Paquete CPU descargado y verificado: outer SHA-256 `7d95bc262da880dedb985e980bcb4c7d2b15da704bdc1405d566e2ec48838c57`; interior 31,499,269 bytes, 61 archivos SHA-256 `80112c1f48bd95d32e358aada7ad668bcf48c01a1897aaf4d0488513f9b69297`; EXE exacto SHA-256 `38012812177aa8ed732490c5bbb194c901a7295ff19e6c7b6338b388f6615566`. CRC e inventario MATCH, publisher_verified=false. [Artefacto](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49700685002/artifacts/16955820887), [47 capturas](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49700685002/artifacts/16955816526). 0/8 gates, NO-GO comercial.

## MCF-MEM-001 — Chat y memoria personal

- Base exacta: `6da30c546753353332252aafabd10bd0fd94ff55cd5c3d99692c77f9e9160a2e`; Candidate [49696945153](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49696945153), job 153084454985, **FAIL** en `zoom_200_first_run_action_not_clipped`. Antes de ello se observaron ventanas 800×560, 1024×768, 1280×720, 1366×768 y 1920×1080; zoom 125/150 PASS. Prueba CPU real ejecutada pese al fallo: Qwen2.5-0.5B GGUF, contexto 8192, entrada 8144, salida máxima 16, margen 32, contrato PASS. La alternancia/reinicio posterior se omitió. Quality [49696945085](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49696945085) SUCCESS.
- Cambio: `long_memory.rs`, cinco comandos IPC, persistencia independiente y ampliación temporal de la solicitud; controles de memoria; acceso directo a generación; bienvenida compacta a altura <=480 CSS px. Sin cambios de dependencias, runtime o licencias de terceros. El registro de contexto y salida se mantiene real.
- Pruebas locales: 117 JS PASS (incluidas dos nuevas simulaciones), 243 Python PASS / 3 SKIP dependientes de Windows, SDLC 16 familias/19 requisitos PASS. Nuevas pruebas Rust (3), E2E nativo CRUD, pausa, borrado, A/B/A y restart están implementadas pero no ejecutadas localmente. El error de reflow requiere observación de WebView2.
- Referencias funcionales: [KoboldCpp contexto](https://github.com/LostRuins/koboldcpp.net/blob/main/src/content/docs/docs/settings/context-size.mdoc), [KoboldCpp samplers](https://github.com/LostRuins/koboldcpp/wiki/Home/471c26e46f0c8b305d7d968a9d0a7f50efbd802c), [LM Studio carga](https://lmstudio.ai/docs/cli/local-models/load), [SQLite pragmas](https://www.sqlite.org/pragma.html#pragma_secure_delete). Implementación original; no incorpora interfaz propietaria ni código externo nuevo.
- No equivalencia memoria/contexto: la primera persiste al reiniciar y alternar modelos; el segundo se limita por modelo, memoria física y salida. El borrado no retroactúa en chats/respaldos ni garantiza borrado forense. Se limita la memoria para no ocupar sin control los 8192 tokens. El usuario administra notas explícitamente; no se promete obediencia perfecta de un LLM.
- Siguiente puerta: CI exacta, candidato fresco y verificado, pruebas físicas/humanas; conservar histórico R7.3 y no utilizar el ejecutable anterior para demostrar esta revisión. Matriz 73.39% histórica, 0/8 gates; no recalificar sin evidencia.


## R7.3 — ensamblaje dual físico y transición a R8 (15/12/2026)

- Evidencia original `01b0e08e81981c568f6e7f7110df9805e5a5fed465d592a0f0f5222453979818` (2,689 bytes, 5 entradas, CRC PASS). RESULTADOS.json reporta CPU_GPU_LOCAL_CANDIDATE, todas las fases del ensamblador PASS y STAGED_NEW_VERSION, activated=false. No se recibieron los binarios para recalcular sus hashes de manera independiente. No se publican rutas personales.
- Fuente R7.3 `0f74dc63a27f06968fc164136aa87a333ea7c50a0402d83b7804da9f30919cf4`; EXE CI `dd07e752a52124d0206e73429cfeeed4cf007e4168a2613c1e850c8aff037b39`, SHA-256 `66379971a508febf5468e3edac5fe02d5fed6fb4dd07a3da5ea7d1a9330f2608`. Candidato `aa7058386066d96853db627dcf8f80971f61ac6b40a4d305f665af0873d462a9`, 585,779,512 bytes, 35 entradas según verificador local. Mantener separado el nuevo HEAD documental.
- CUDA: manifiesto oficial [12.9.2](https://developer.download.nvidia.com/compute/cuda/redist/redistrib_12.9.2.json); cudart 12.9.79 SHA-256 179e9c43b0735ffe67207b3da556eb5a0c50f3047961882b7657d3b822d34ef8, 3,521,238 bytes; cuBLAS 12.9.2.10 SHA-256 62782c354e1536118caab8fe5fd295ac5fd9076e4814aba0bdaf032fe2b833ae, 549,731,131 bytes. Las tres DLL staged no coinciden con R7.2, reportan NotSigned; procedencia por paquete oficial, no firma publisher. Licencias extraídas y registradas. Captura PowerShell exit 0, stderr vacío.
- GPU staged --list-devices: CUDA0 GTX 1050, 4095 MiB total/3361 MiB libre. Sólo arranque/reconocimiento; no generación GGUF con estas DLL. R6 histórico `ddab39dcb29cac94cee507cdbfe92abd1593af3742156209ac80a2c0a0891424` conserva inferencia GPU-only A/B/A, 25/25 capas, 8192 contexto; no transferir ese PASS al candidato nuevo.
- Matriz reconciliada R09 50→75, R08 50, 2275/3100 = 73.39%; 0/8 gates, NO-GO. Es la recalificación histórica registrada en #4, no puntos nuevos por empaquetado. 422 PASS/3 exclusiones de la CI histórica `dd07e752a52124d0206e73429cfeeed4cf007e4168a2613c1e850c8aff037b39` no equivalen a CI del HEAD documental.
- **Ruta crítica vigente:** R8: preparar LAB aislado, verificar candidato, ejecutar recorrido CPU/GPU y persistencia. Después corroboración GPU independiente, recuperación, offline observado y rollback, revisión UX y calidad formal/aceptación. [Runbook R8](R8_DESKTOP_E2E.md). PhysicalFull conserva sus requisitos exactos; no relanzar Mega ni reconstruir motores por rutina. R7.3 externo aún no está integrado como código canónico.


## R5.1 — Cierre operativo de recuperación GPU (15/12/2026)

- La CI exacta del fix Git `e2c35e311bd58ca601950b2013faac9b95ef575215909b42e520d128ed8420c8` terminó SUCCESS en Candidate 49636014078 y Audit 49636013968: logs del job 152869754196, 222 Python + 104 JS + 78 Rust + 1 CTest = 405 PASS, 1 Python SKIP y 2 Rust ignored. No atribuir esa CI al sucesor.
- En `aa5ae1f71a88bb63cb910c2e35d1435c18218b6a4c7dd8cf7630cad53f84736f` se observaron checkout, PowerShell, plan, Python/SDLC, JavaScript y Rust SUCCESS; la CI integral aún no había terminado al corte. En `88b4e3a90b231207e9e26b3a717b5b15572772170d662e98a390d8c5c3fff868` el job 152882458825 superó Python/SDLC con las tres nuevas pruebas de exportación. Los sucesores requieren su CI exacta.
- Se corrigió el lector INF para ANSI nativo Windows y Unicode sin sustitución silenciosa de caracteres, según [General Unicode Requirement in INF Files](https://learn.microsoft.com/en-us/windows-hardware/drivers/display/general-unicode-requirement). Se mantiene la verificación criptográfica explícita de catálogo; el SDK existente sigue siendo prerrequisito no observado en la laptop.
- `LocalR3 -GpuOnly -Quick` exporta automáticamente `MCF_GPU_ENVIAR_<identificador>.zip` en el directorio de diagnóstico padre: índice del diagnóstico y R3 original cuando existe. También exporta Readiness GPU-only y bloqueos de admisión. Límite 128 MiB, 1500 miembros, tipos de evidencia textual, rutas no redirigidas, hash antes/después, CRC y SHA de miembros. Publicación exclusiva sólo después de validar; un fallo deja .partial o ninguna entrega, no borra los originales ni cambia el resultado de inferencia. No ejecuta CPU en este modo ni empaqueta modelos, binarios o candidatos.
- Próxima acción física: una sola ejecución GPU-only tras CI exacta revisada, sin repetir CPU ni descargar artefactos históricos. Entregar el ZIP indicado por ENVIAR, incluso si NVIDIA no admite. No usar el paquete .partial.
- Escala canónica auditada: 17 requisitos a 75 y R08/R09 a 50, 2225/3100 = 71.77%; sin cambio hasta evidencia de nivel superior. R09 de 50 a 75 (GPU física positiva, focal revisada) añadiría 50 puntos ponderados: 2275/3100 = 73.39%. R08 de 50 a 75 (ensayo offline focal revisado) añadiría otros 50: 2325/3100 = 75.00%. Son objetivos condicionados, no progreso certificado. Los restantes 775 puntos corresponden a aceptación integral; no subir ningún requisito a 100 sin acreditación. G0–G7 siguen 0/8, NO-GO.

## R5 — Recuperación física focalizada (15/12/2026)

- Entrada histórica R4: ZIP SHA-256 `b5a44eb039e9fb7ca3e3f0a3d882441e311d48ee784b1fb4bbd2821831277db9`; R3 original 26/26 hashes, CPU A PASS de alcance diagnóstico, CUDA sin inferencia porque falló la admisión NVIDIA. Los dos ZIP CPU son históricos y no son candidatos del nuevo HEAD.
- CI de entrada exacta `2672a7c409bf988fea12a1fa376ab25fe4daf63aba62dd4424fd645a319364d7`: runs 49612489992 y 49612490172 SUCCESS; 222 Python + 104 JS + 78 Rust + 1 CTest = 405 PASS, 1 Python SKIP, 2 Rust ignored. No transferir resultados al nuevo SHA.
- Git: doce archivos vendor contrastados byte a byte con su manifiesto; los doce cambian SHA al convertir LF a CRLF. `e2c35e311bd58ca601950b2013faac9b95ef575215909b42e520d128ed8420c8` añade `/tools/certification/vendor/** -text`, sin tocar los archivos ni sus hashes.
- NVIDIA: R4 registró firma de catálogo WHCP válida, identidad PE opcional vacía y copia coincidente en DriverStore. La alternativa nueva exige metadatos concordantes, controlador Display GTX 1050 firmado, mapeo OEM INF por SetupAPI, coincidencia binaria, clase/versión y catálogo INF, confianza y publicador, SignTool x64 existente y firmado por Microsoft, verificación explícita de pertenencia del INF y del ejecutable al catálogo, estabilidad de hashes y telemetría coherente. Ningún recibo R4 sustituye estas comprobaciones en Windows. Si falta una herramienta o falla la confianza, no se admite la utilidad. Sin instalaciones, cambios de driver ni reducción de límites.
- La prueba focal está en `tests/test_nvidia_catalog.py` (7 métodos con subcasos); el commit de integración `97d2fb2f4471ee4282614e1ae6c3758f4a29b7f412fcf5718294e61703c04571` alcanzó Python/SDLC y JavaScript SUCCESS en el job 152874229076; no constituye CI final ni verificación de catálogo del equipo.
- El modo `-GpuOnly` conserva CPU histórico como evidencia separada, sin ejecutar el runtime CPU ni inferencia CPU. `-Quick` reduce repeticiones GPU y Mega exige preflight GPU antes de la campaña mixta. La salida 3 de GPU-only, incluso con A/B/A, mantiene el combinado incompleto. No cambia PhysicalFull, ningún gate ni el presupuesto térmico.
- Regresión intermedia run 49637675409: 232 pruebas ejecutadas, 1 error por Namespace de un test legado sin atributo quick, 1 SKIP. Se corrigió el acceso opcional en `930d528f686513823c8d4f459d6f499c108d253b0f185f8cd38d6176f5c48c48`, preservando el test original. Se añadieron pruebas de plan, rechazo sin inferencia, A/B/A sintético y delegación.
- **Pendientes:** CI completa del nuevo HEAD, verificación nativa del catálogo en el HP OMEN, GPU-only A/B/A auténtico, integración dual exacta, LAB formal, RFC019 durable, UX humana, offline y rollback. 71.77% histórico no recalculado; 0/8 gates; NO-GO. No se autoriza ejecución física del incremento hasta CI exacta revisada.

Fuentes primarias: [SignTool verify](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool), [Driver Store](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/driver-store), [SetupGetInfDriverStoreLocationW](https://learn.microsoft.com/en-us/windows/win32/api/setupapi/nf-setupapi-setupgetinfdriverstorelocationw), [INF Version](https://learn.microsoft.com/en-us/windows-hardware/drivers/install/inf-version-section), [Git attributes](https://git-scm.com/docs/gitattributes).

## INT-003 / RFC019 + MCF-DIR-PHYSICAL-CLOSE-001 — revisión ejecutiva 15/12/2026

**CI exacta de entrada** `e1bce9b865488a8592f4a8b4e3a211ee6c1b1e6e1fd65d53593ed0feccd30285`: [Candidate 49608052869](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052869) / job 152769388199 y [Quality 49608052905](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052905) SUCCESS. Logs: 199 Python ejecutadas (**198 PASS / 1 SKIP**), 95 JS PASS, 78 Rust PASS / 2 ignored, 1 CTest PASS = **372 PASS**, 0 FAIL; no contar skip ni checks E2E como pruebas independientes adicionales. E2E auténtico 108 sin modelo / 171 GGUF / 15 restart PASS; CPU 8192, 1 slot, frontera 8144+16+32; build, C#, staging, auditoría y SBOM PASS. No transferir al SHA sucesor.

**Recepción independiente en entorno de ingeniería:** [ZIP CPU de entrada](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052869/artifacts/16912887254) interno 31,423,157 bytes, 61 miembros, SHA-256 `3a46ea8372d75e8dec28dfb4f4dd5aa41c549c8ce66e97ccdba0a13466431a37`, MATCH, publisher_verified=false; VERSION identifica el SHA de entrada, GPU=false, Cargo.lock idéntico. Contenedor Actions SHA-256 `642aae67b8a4eac561f753518ff943be9cd53365f266648f5029304dcffc8315`, distinto al interno. [SBOM de entrada](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052905/artifacts/16913846127) CycloneDX, 290 pares nombre/versión únicos, todos incluidos en los 434 pares del lock, SHA-256 `987345f765c86c9d09f175b2b5d2e249a3b1329b15a9e0a9205cab3aa1809995`; no es SBOM completa de DLL nativas. [Recibos E2E](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052869/artifacts/16914905256) y [49 PNG nativos](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052869/artifacts/16915035049), 49/49 hashes contrastados. Se revalidó también el ZIP previo MCF-UX-002 (61 miembros, 31,423,155 bytes y SHA d50d9d83c8a3ad5c9be18b9505afa91d743c736dadc5a2a80f880e075f2903cc).

| Paquete / requisito | Incremento | Evidencia y residual |
|---|---|---|
| AC09 / R06, R07, T22 | Acuse perdido de save_chat: lectura IPC de SQLite del mismo UUID, título y secuencia exacta; fallo de lectura, prefijo o divergencia no autorizan generación; sin repetición automática de escritura | RED 7 casos, GREEN 9 casos JS añadidos (8 flujo, 1 comparación); 3 checks nativos nuevos en E2E pendientes del SHA sucesor. No cubre respuesta aún no escrita ni crash previo a commit. RFC019 continúa abierto. |
| AC12b / R12, R15, R18 | Rechazar enlaces/reparse points del camino de solicitud, artefactos, recibos, staging y raíz de salida antes de normalizar; helper compartido con R3 | 4 casos RED y 6 nuevos Python PASS Linux (incluye atributo Win32 simulado). Junction real y carreras concurrentes no acreditadas. |
| AC07 / R10 | Inspección visual focal de capturas nativas actuales y MCF-UX-002 | OBSIDIAN PREMIUM conserva conversación dominante y biblioteca separada; en 800×560 el panel lateral reduce ancho y al 200% la barra inferior ocupa área visible, verificar foco, scroll, contraste y Narrator físicamente. No afirmar WCAG ni aceptación humana. |

**Regresión del incremento local:** 205 Python (202 PASS, 3 SKIP Windows) en el primer árbol ensayado; tras integrar el avance concurrente Mega `926afbe8b31692239aeb4b95bbb68e498a11a4f7add23a0e59df94cddadc9457` sin destruir cambios, 223 Python (220 PASS, 3 SKIP), 104 JS PASS, 1 C header test PASS compilado directamente con GCC; también C++20 inspector compilado con avisos como errores; SDLC 16 familias/19 requisitos PASS. 325 PASS locales en conjunto integrado, 0 FAIL finales; no son CI Windows. No se modifican Rust, dependencias, permisos IPC, criterios de aceptación ni motor. `PhysicalFull` conserva ocho fases y requiere la cuenta LAB, insumos verificados y raíz externa nueva. Madurez **71.77% (2225/3100), residual 875; 0/8 gates; NO-GO**. El próximo SHA requiere CI propia y nueva recepción de candidato antes de congelar.


## Corte CI verificado de la corrección de arranque (15/12/2026)

Revisión `e1bce9b865488a8592f4a8b4e3a211ee6c1b1e6e1fd65d53593ed0feccd30285`: [Candidate checks](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052869) SUCCESS, job 152769388199, [audit](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052905) SUCCESS. Logs exactos: 199 Python ejecutadas, 1 skip (198 PASS); 95 JavaScript PASS; 78 Rust PASS, 2 ignored; 1 CTest PASS; **372 PASS, 0 FAIL**. Desktop real 108 sin modelo / 171 GGUF / 15 reinicio PASS (checks solapados), CPU_LAB_PASS 8192, build Windows/C#/empaquetado/staging y auditoría PASS. [Candidato CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052869/artifacts/16912887254): ZIP interno 31,423,157 bytes, 61 archivos MATCH, SHA-256 `3a46ea8372d75e8dec28dfb4f4dd5aa41c549c8ce66e97ccdba0a13466431a37`, publisher_verified=false; exterior 31,338,870 bytes SHA `642aae67b8a4eac561f753518ff943be9cd53365f266648f5029304dcffc8315`. No atribuir al próximo SHA. Mega aumenta preparación, no requisitos graduados: 2225/3100 = 71.77%, 0/8 aceptados, NO-GO.

## Entrada operativa física MCF-DIR-PHYSICAL-CLOSE-001

Implementación del arranque unificado: maestro Readiness/LocalR3 y PhysicalFull preservado; observadores, control de fuente, fixtures, revisión de recibos históricos y 18 pruebas focales de contrato. Ver [certificación física](CERTIFICATION_PHYSICAL.md) y [QA](12_QA.md). La nueva automatización reduce intervención manual de AC05/AC10/AC11 y preparación AC02b/AC12b, pero no sustituye sus pruebas auténticas. No se recalcula madurez, no se aceptan gates y no se reetiquetan candidatos ni CI. 71.77% / 0 de 8 / NO-GO hasta evidencia física y aceptación.


## MCF-DIR-PHYSICAL-CLOSE-001 — corte verificado MCF-UX-002 (15/12/2026)

Última revisión con CI exacta observada al preparar esta actualización documental: `3b1e9f1eb85c842c4356ae523addcb004aa9775c503012263a6c180743d3f6b4`. [Candidate checks 49598249402](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49598249402), [job Windows 152734061246](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49598249402/job/152734061246) y [Dependency and license audit 49598249614](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49598249614) SUCCESS.

| Suite | Resultado del SHA citado |
|---|---:|
| Python | 180 PASS |
| JavaScript | 95 PASS |
| Rust | 78 PASS, 2 ignored |
| CTest | 1 PASS |
| Total (sin duplicar E2E) | **354 PASS, 0 FAIL** |
| WebView2 sin modelo / GGUF real / reinicio | 108 / 171 / 15 checks PASS (solapados) |
| CPU GGUF | PASS, 8192 efectivo, 1 slot, frontera 8144 entrada |
| Compilación Windows/C#, instalación controlada, auditoría y SBOM | PASS |
| Madurez técnica documentada | **71.77% (2225/3100)** |
| Gates aceptados / comercial | **0/8 · NO-GO** |

[ZIP CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49598249402/artifacts/16908776533): ZIP interno 31,423,155 bytes, 61 archivos, SHA-256 `d50d9d83c8a3ad5c9be18b9505afa91d743c736dadc5a2a80f880e075f2903cc`, MATCH en CI, publisher_verified=false. El contenedor exterior de Actions tiene digest `740ced7c2ec73195eafe8a5256e7e210fdb2c829f9327482ab72b50a3aa6f752`; no son intercambiables. Artefactos temporales hasta 22/12/2026 según metadatos consultados: [build](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49598249402/artifacts/16908772561), [CPU GGUF](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49598249402/artifacts/16907514159), [desktop](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49598249402/artifacts/16909081564), [visual](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49598249402/artifacts/16907229624), [audit/SBOM](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49598249614/artifacts/16908608178).

Este corte reconcilia los resultados publicados, no ejecuta pruebas físicas nuevas ni convierte la revisión documental posterior en un SHA certificado. El nuevo HEAD se consulta con Git y sus workflows deben confirmarse por separado; para el certificador se exige candidato/SBOM exactos y referencias independientes. RFC019 (pendientes volátiles) y la aceptación de UX humana siguen abiertos. No se modifican código de producto, dependencias, gates ni puntuación. Las rutas locales y separación de evidencias tienen su fuente canónica en [CERTIFICATION_PHYSICAL.md](CERTIFICATION_PHYSICAL.md#rutas-canónicas-del-operador-windows). La ruta crítica inmediata es diagnóstico pasivo, revisión del runtime existente, preparación de LAB y ejecución del protocolo MCF-CLOSE-003; no se presupone acceso a la laptop.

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


## MCF-KCP-005 — avance verificable

CI exacta de entrada: `eafecca75138712cf08f57f7c7e8ff786412ef11cb7dc24cd1050d63821793e5`, [Candidate 49464246435](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49464246435) y [Quality 49464246414](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49464246414) SUCCESS. Job 152268635621: 168 Python + 83 JavaScript + 69 Rust + 1 CTest = **321 PASS**, 0 FAIL, 2 Rust ignored. Build Windows, CPU GGUF 8192, desktop real, reinicio, instalación y auditoría PASS. [Artefacto CPU temporal 16843557977](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49464246435/artifacts/16843557977); ZIP interno 31,412,877 bytes/61 archivos, SHA-256 `649576f04f1bd2bbb02e31b96b6b3b8375df0dd7b5ff116f5073fc1d34061600`, MATCH, publisher_verified=false. No transferir estos resultados a la revisión nueva.

Regresión local MCF-KCP-005: **173 Python PASS / 3 SKIP**, 87 JavaScript PASS, SDLC 16 familias/19 requisitos PASS; auditoría del ZIP original 400/400 MATCH. Rust/Windows y E2E nativo modificados pendientes de CI del nuevo SHA. Madurez conservada 71.77% (2225/3100), 0/8 gates, NO-GO.

T01: rechazo de shards y tipos no modelo en Rust/Python; T02/T06: carga y correlación; T10: UI de etapas; T12: recepción de fuentes. Se agregan dos checks E2E nativos al regresivo de GGUF, uno observa DOM real de carga y otro verifica que candidato dividido no descargue modelo previo. Acreditar CI del nuevo SHA antes de congelar candidato; luego seguir campaña física existente, GPU, recuperación, offline/rollback, UX y G7. No sustituir pruebas físicas por fixtures.

## MCF-KCP-004 — incremento de integración

CI exacta de entrada: `41edc90b97656914cadf7b16dff0794350225e97dcdcf345a0da39e55b581ffc`, [candidate 49450819139](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49450819139) y [quality 49450819010](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49450819010) SUCCESS. Log job 152223525538: 157 Python + 83 JS + 69 Rust + 1 CTest = **310 PASS**, 0 FAIL, 2 Rust ignored; build, CPU GGUF 8192, WebView2 real, reinicio, instalación y auditoría PASS. ZIP CPU [artefacto 16838585775](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49450819139/artifacts/16838585775) interior 31,412,707 bytes, 61 archivos, SHA-256 `bb30854c3f34b887eb6d652bb6837b6bae4d0c15dad6a10e5ed2a1c77ec36676`, MATCH, publisher_verified=false. No es release ni certificación.

Regresión local del incremento MCF-KCP-004: 168 Python ejecutadas (165 PASS, 3 SKIP dependientes de Windows), 83 JS PASS; SDLC 16 familias / 19 requisitos PASS. Sin Windows/CUDA físico ni CI del nuevo commit acreditados todavía. Madurez 71.77%, gates 0/8, NO-GO.

T01/T09/T11/T14 reforzados. La evidencia física y aceptación permanecen sin cambio; no se altera requirements.json.


## MCF-KCP-003 · corte de transferencia

Último CI exacto de entrada: `f23c5ae85806e25309bceda44746a962e9594e58649d05a0f9686185856d85b9`, [candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49439948127) y [quality](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49439948180) SUCCESS. 147 Python + 83 JS + 69 Rust + 1 CTest = 300 PASS, 2 Rust ignored; desktop, CPU auténtico 8192, instalación y reinicio PASS. El nuevo incremento importa código upstream con hashes/licencias y añade revisión secundaria R3 automática y de resultados existentes. Ver REUSE_ENGINEERING.md y CERTIFICATION_PHYSICAL.md. No extrapolar CI al nuevo SHA ni confundir diagnóstico con certificación. Ruta crítica y madurez (71.77%, 0/8, NO-GO) no cambian: ensamblar candidato local, corroborar GPU en laptop, E2E/recuperación real, offline, rollback, UX y aceptación.
**Corte acreditado 14/12/2026: revisión de ingeniería 56148f605a88aac99ef80658e3b266b584ff0523f20e9c98407b8f6e090c3661.** Candidate [49373106206](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206) / job 151951003807 SUCCESS; quality [49373105975](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373105975) / job 151951003534 SUCCESS. Logs: 112 Python + 82 JavaScript + 67 Rust + 1 CTest = **262 PASS**, 0 FAIL en esas suites, 2 pruebas Rust ignored. WebView2 desktop sin modelo 103, con GGUF auténtico 158, reinicio 14 checks PASS (suites con solapamiento, no sumar como requisitos únicos). Build Windows, C#, CPU CLI auténtico, CPU_LAB_PASS 8192/1 slot, ZIP, staging y preservación del destino, audit/SBOM PASS. ZIP interno: **31,409,837 bytes, 61 archivos**, SHA-256 **94ffc2e59f728f8120260305ce0f8704766b71cc4163037fcb3007091aa539bd**, MATCH, publisher_verified=false; [artefacto temporal CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16800063711). La descarga externa de Actions tiene su propio digest, no confundir con el ZIP interno. No es release comercial. El commit documental posterior no hereda automáticamente los PASS de SHA distinto.

**Corte CI exacto MCF-KCP-001:** f97922cc1d3cbf420a45f92f4209be9befb088a921270d4473e2a9bc90199d38. [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49421050683) (job 152121247548) y [quality](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49421051584) SUCCESS; 116 Python + 83 JavaScript + 69 Rust + 1 CTest = **269 PASS**, 0 FAIL, 2 Rust ignored. WebView2 103/158/14 checks PASS (solapados); build, CPU GGUF 8192, instalación y reinicio PASS. ZIP interno 31,411,909 bytes, 61 archivos, SHA-256 `61c18d7c21c6bca8f5ccc2644883ac3f6b774adbbe2b09f3d82e1d2b9e3cf244`, MATCH, publisher_verified=false; [artefacto CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49421050683/artifacts/16824442529). No es certificación física ni release comercial.

**R3 vigente:** ejecutar primero plan y luego diagnóstico runtime local explícito en los binarios previamente compilados; no recompilar si coinciden sus hashes. R3 no acepta gates. Tras resultados físicos y candidato integral revisado continuar la campaña canónica MCF-CLOSE-003 (recuperación, E2E, UX humana, offline, rollback y propietario). 71.77%, 0/8, NO-GO.

**CI exacto R3 de entrada:** `d4abf79f93328f6de62048449f70a0532859c70de8327e847dbe5dd3de5aed26`: [Candidate 49424747613](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49424747613) y [Quality 49424747523](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49424747523) SUCCESS. Job 152134078466: Python 125 ejecutadas, JavaScript 83 PASS, Rust 69 PASS/2 ignored, CTest 1 PASS, build Windows, staging, CPU auténtico 8192, WebView2 con A/B/A y reinicio SUCCESS. No se transfiere este resultado al nuevo código.

**Incidente físico R3, 14/12/2026:** fuente y revisión fijada PASS, ambos GGUF (24 bloques, N+1=25) PASS, runtime CPU y sus ocho archivos observados PASS. Los dos archivos de evidencia aportados coinciden con sus SHA en RESULTADOS. GPU estático: inspector PowerShell exit 1 sin stderr preservado; observación NVIDIA: error genérico; CPU: reserva RAM/commit insuficiente sin valores registrados. No hubo inferencia ni certificación. No se ha probado causa raíz exacta de los dos primeros errores.

**R3-HOTFIX-001:** llama directamente a nvcc.exe y cuobjdump.exe de CUDA 12.9, con nombre de DLL relativo y logs stdout/stderr, sin PowerShell para SM61; conserva verificación del ejecutable y DLL observada. Aísla PSModulePath de Windows PowerShell 5.1, codifica comandos Unicode y mantiene firma NVIDIA válida en ruta fija. Control de listener IPv4 por GetExtendedTcpTable (mismo criterio que Rust) sin CIM. Registra memoria/commit inicial y por perfil; admite espera explícita de 0–300 s sin liberar recursos automáticamente, mantiene mínimos 4096 MiB de RAM y commit, y detiene carga ante presión/temperatura. Clasifica admisión BLOCKED; conserva diagnósticos y razones en consola. Cinco tests focales del nuevo helper PASS en Linux, uno Windows nativo SKIP; blobs coinciden exactamente con los probados. Integración Windows y GPU física aún NO_RUN. No se recompila, instala, cambia seguridad, aplica perfiles ni acepta gates. Madurez 71.77%, 0/8, NO-GO.

## 1. Metodología de avance y recálculo
19 requisitos; 12 P0 con peso 2 y 7 P1 con peso 1. Escala: 0 sin evidencia, 25 fuente parcial, 50 mecanismo principal con parte central pendiente, 75 focal relevante aprobada y desarrollo disponible sin aceptación integral, 100 requisito validado integralmente y aceptado. No hay 100 sin aceptación; el denominador ponderado es 3100. El 71.77% es madurez provisional de ingeniería y no probabilidad de éxito, tiempo ni aceptación comercial.
| ID | Prioridad | Peso | Grado | Mecanismo | Evidencia de laboratorio | Pendiente de cierre |
|---|---|---:|---:|---|---|---|
| R01 | P0 | 2 | 75 | catálogo/metadata/referencias | scan/admisión/recientes y reinicio CI | revisión selección en equipo objetivo |
| R02 | P0 | 2 | 75 | modelo único | A/B/A, cancelación y recarga real CI | crash/cierre físico sin huérfanos |
| R03 | P0 | 2 | 75 | contexto 8192 | props 8192/1 slot CI | CPU y GPU física |
| R04 | P0 | 2 | 75 | streaming | validación y nativo real en CI | regresión candidato físico |
| R05 | P0 | 2 | 75 | presupuesto | 8144+16+32=8192, 3 completados | perfil físico exacto |
| R06 | P0 | 2 | 75 | cancel/retry | UUID, cancelación real, no parcial guardada | cancel/crash físico y guardado pendiente |
| R07 | P0 | 2 | 75 | historial | backup, copias, Unicode, 14 checks restart | RFC019 y rollback físico |
| R08 | P0 | 2 | 50 | offline | fuente local/loopback; CI conectado | ensayo desconectado con prerrequisitos |
| R09 | P0 | 2 | 50 | CPU/Pascal | CPU LAB auténtico 8192; GPU no certificada | build y GTX1050 4GB SM61 física |
| R10 | P0 | 2 | 75 | UX | 103/158 checks, 5 tamaños y zoom real | Narrator/DPI/alto contraste y humano |
| R11 | P1 | 1 | 75 | recursos | snapshots RAM/commit, NVML opcional | GPU/VRAM y estabilidad física |
| R12 | P1 | 1 | 75 | inventario runtime | recepción, hash, PE y manifest CI | revisión/atestación candidato físico |
| R13 | P1 | 1 | 75 | búsqueda | historial/copia y búsqueda nativos | flujo físico y error secundario |
| R14 | P1 | 1 | 75 | métricas | TTFT/usage/tasa UI y CLI reales CI | repeticiones en HP OMEN |
| R15 | P1 | 1 | 75 | paquete | MATCH, staging sin sustituir | offline/rollback, ZIP GPU final |
| R16 | P1 | 1 | 75 | Markdown/JSON | renderer y copias E2E reales | revisión UX física |
| R17 | P0 | 2 | 75 | cierre robusto | Job Object/lock, Rust Windows y restart CI | terminación abrupta de procesos propios LAB |
| R18 | P0 | 2 | 75 | supply chain | lock graph/SBOM/audit exacto SUCCESS | revisión candidato definitivo |
| R19 | P1 | 1 | 75 | estimación | unitarias y planner F16 CPU/híbrido | calibración físico-real, no garantía |

**Resultado: 2225/3100 = 71.77419% → 71.77%.** Diecisiete requisitos a 75 y dos (R08/R09) a 50. Incremento 0.00 pp respecto al último 71.77%; 262 pruebas fortalecen grados ya obtenidos pero no cierran física ni aceptación. Brecha ponderada 875/3100 = 28.23 pp: R08/R09 200 puntos; restantes 675 puntos de validación/aceptación. 0/8 gates, NO-GO.

## 2. Gates
| Gate | Evidencia disponible | Falta para aceptar | Estado formal |
|---|---|---|---|
| G0 | build locked, audit/SBOM exactos CI | revisión del candidato definitivo y repetición si cambia SHA | Abierto |
| G1 | contratos auténticos y receptor estricto, IPC 22 | evidencia integral de consola/app exacta y revisión | Abierto |
| G2 | CPU 8192/1 slot cercano al límite en CI | validación en hardware objetivo, modelo/perfil y límites acordados | Abierto |
| G3 | CPU PASS, código build CUDA y campaña | CUDA12 SM61 real, GTX1050 y calibración/benchmark físico | Abierto |
| G4 | WebView2 real 103/158, geometría, temas/zoom | UX humano, teclado, Narrator, DPI, reflow y regresión candidata | Abierto |
| G5 | persistencia, A/B/A, reinicio, backup/copia nativos | RFC019/decisión de riesgo, crash físico y recuperación sin huérfanos | Abierto |
| G6 | ZIP y staging CPU sin sobrescribir | físico offline, previo compatible, rollback y preservación datos | Abierto |
| G7 | documentación disponible | aceptación expresa del propietario tras G0–G6 | Abierto |

## 3. Métricas reales de CI (no HP OMEN)

Corte histórico del runner de la revisión 56148f605a88aac99ef80658e3b266b584ff0523f20e9c98407b8f6e090c3661; no atribuir estos tiempos al HEAD posterior ni al HP OMEN.

| Escenario | Contexto/uso | TTFT | Duración | Tasa E2E |
|---|---|---:|---:|---:|
| CPU contrato corto | 8192, 41 entrada / 3 salida | 0.328 s | 0.359 s | 8.36 tok/s |
| CPU contrato frontera | 8192, 8144 entrada / 3 salida, salida permitida 16 + reserva 32 | 93.344 s | 93.453 s | 0.0321 tok/s |
| Desktop turno 1 | Qwen fixture, 8 salida | 454 ms | 0.59 s | 13.58 tok/s |
| Desktop turno 2 | Qwen fixture, 10 salida | 212 ms | 0.45 s | 22.37 tok/s |
| Desktop cambio B | Q4_0, 47 salida | 254 ms | 1.00 s | 47.05 tok/s |
| Desktop regreso A | Q4_K_M, 32 salida | 413 ms | 1.12 s | 28.50 tok/s |

Medidas de runner exacto, no estimaciones físicas; CPU CLI carga 0.656 s; GPU no observada (null). Decode reportado por motor B 61.71 tok/s, regreso A 43.66 tok/s; no confundir con end-to-end. No comparar tasas de preguntas distintas como speedup. CPU contrato cercano al límite muestra costo real de prefill, no una regresión demostrada. [Evidencia CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16801317733), [desktop](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16802346356), [visual](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16801792306), [build](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16801736398), [audit/SBOM](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373105975/artifacts/16802120410).

## 4. Ruta crítica operativa revisada — dependencias y salidas

No existen duraciones físicas observadas ni estimación validada de recursos; es un DAG de precedencias, no cálculo CPM temporal. No regresar a resolver problemas acreditados de checkout SHA-256, WebDriver DevToolsActivePort ni advisory histórico SQLite; reabrir sólo ante regresión real. Congelar **después** del incremento de recuperación o una decisión explícita de aceptación del riesgo (no afirmar persistencia no implementada). No crear infraestructura paralela ni ramas.

| WBS | Dependencia | Estado acreditado | Acción / salida exigible |
|---|---|---|---|
| AC01 | — | LAB PASS MCF-UX-002 (SHA citado arriba) | CI/audit exactos; repetir al congelar, sin regenerar locks |
| AC02a | AC01 | LAB PASS | W3C y WebView2 real, ventanas/zoom de runner |
| AC03 | AC01 | LAB PASS | 22 IPC, runtime CPU atestado, contrato y tokens auténticos |
| AC04 | AC03 | LAB PASS | CPU 8192/1 slot, frontera, rechazo, retry; repetir físico |
| AC05 | AC01 | BLOCKED físico | CUDA12 + CMake 61-real con jobs acotados, objeto SASS/DLL, hash exacto |
| AC06 | AC03 | LAB PASS | dos GGUF revisados, metadata, identidad, catálogo, A/B/A |
| AC07 | AC02a | LAB PASS focal / humano pendiente | inspección de 5 tamaños/zoom; teclado/Narrator/DPI/piloto y aceptación |
| AC08 | AC03 | PARCIAL LAB | proceso propio: cierre/crash de app y motor, recarga, cero huérfanos |
| AC09 | AC01 | PARCIAL LAB | SQLite, reinicio, backup/restore; RFC019 durable o decisión expresa de alcance |
| AC10 | AC04, AC05, AC06 | BLOCKED físico | preflight HP OMEN, CPU/GPU con modelos y 8192 exactos; calibración y 3 repeticiones |
| AC11 | AC03, AC05 | PARCIAL LAB | diagnosticar recursos, presupuesto RAM/commit/VRAM; límites y estabilidad reales |
| AC12a | AC01, AC03 | LAB PASS CPU | preparar ZIP definitivo CPU/GPU después de revisión y CUDA; más candidato previo verificado |
| AC02b | AC02a,04,06,07,08,09,12a | LAB PASS runner, físico/humano pendiente | repetir E2E desde extracción exacta en entorno autorizado, exigir datos, alternancia y recovery |
| AC12b | AC08,09,10,11,12a,02b | BLOCKED físico | offline manual conservador, instalación y rollback no destructivos con datos LAB |
| AC13 | AC12b | NO_RUN | revisar 8 recibos y SHA; resolución formal G0–G6, ninguna excepción oculta |
| AC14 | AC13 | NO_RUN | propietario G7 y GO sólo 8/8; no activación automática |

### Secuencia de ejecución

```mermaid
flowchart TD
    A["CI + audit LAB PASS"] --> B["RFC019 · decisión y regresión"]
    A --> C["Preparar entorno físico"]
    A --> D["Validación UX humana"]
    B --> E["Congelar candidato"]
    C --> F["SM61 y calibración"]
    E --> F
    E --> G["Crash y recuperación"]
    F --> H["E2E físico + offline"]
    G --> H
    D --> H
    H --> I["Rollback y revisión"]
    I --> J["G0–G6"]
    J --> K["G7 propietario"]
```

### Campañas P0 de entrega, definición de terminado y responsable

| Campaña | Responsable funcional | Acciones y criterio de salida | Dependencia |
|---|---|---|---|
| INT-003 / RFC019 | backend + frontend + QA | especificar política y decisión; si se implementa, mismo SQLite, idempotencia, fallo antes/después commit/ack, recuperación crash/restart y rollback, CI real | AC09 |
| Preparación física | propietario (autoriza), operador LAB | cuenta desechable, inventario Windows/HP OMEN, WebView2, EdgeDriver, Rust/CUDA12/MSVC/caches offline, ZIP actual y previo, dos GGUF lock, SBOM exacto, hashes externos | autorización, AC01 |
| INT-007 | operador físico, IA ingeniería | 01 build/inspección, 03 calibración, 02 benchmark: 8192, CPU independiente y GPU positiva, 3 repeticiones, mediciones/estabilidad sin valores inventados | AC05/10/11 |
| INT-004/006 | UX/QA | native E2E en candidato instalado, prueba humana, 5 tamaños y zoom, teclado/Narrator/contraste/DPI; crash del proceso propio y recuperación | AC07/08/02b |
| INT-008 | QA/operación LAB | 04 recovery, 05 offline, 06 rollback, quality: evidencia transaccional, sin red exterior observada, dos candidatos y originales preservados | AC12b |
| INT-009 | revisión independiente y propietario | 07 certifier, 8 receipts consistentes, auditoría exacta, aceptación separada G0–G7 | AC13/14 |

No instalar ni descargar en HP OMEN sin autorización. Ejecutar el orquestador existente descrito en [CERTIFICATION_PHYSICAL](CERTIFICATION_PHYSICAL.md): Plan antes de datos físicos; PhysicalFull sólo con inputs verificados. 00 preflight; 01 build_cuda (estático); 03 calibrate; 02 benchmark; 04 recovery; 05 offline; 06 rollback; quality; 07 certifier. Exit 80 = evidencia técnica coherente, no aceptación. Si falta un input, BLOCKED; si hay FAIL, corregir y empezar un run nuevo sin editar recibo.

### Riesgos P0 y remedios

| Riesgo | Disparador | Resolución / evidencia |
|---|---|---|
| RSK01 Guardado pendiente volátil | ack ausente / crash | RFC019; decidir y ensayar, no afirmar durabilidad |
| RSK02 GPU incompatible | SM61/driver/DLL o VRAM insuficiente | inspección estática más inferencia física, sin fallback silencioso |
| RSK03 Térmica/recursos | presión RAM/commit/VRAM, temperatura alta o bloqueo | límites acordados antes; compilación acotada y parar ante fallo |
| RSK04 Datos reales | cuenta/DB existente o staging colisiona | BLOCKED, nueva cuenta LAB, preservar originales |
| RSK05 Offline falso | adaptador/ruta externa o prerrequisito faltante | desconexión manual autorizada, loopback disponible |
| RSK06 Evidencia no correspondiente | cambio de código, hash o modelo | congelar revisión y emitir nuevos recibos; no aceptar evidencia cruzada |
| RSK07 UX | tarea no completada o controles recortados | corregir causa, revalidar teclado/DPI/Narrator y humano |
| RSK08 Rollback | versión previa incompatible / ZIP alterado | candidatos verificados, ensayo no destructivo y soporte |
| RSK09 Licencia/procedencia | audit/attestation/reference fallan | bloquear entrega, resolver sin relajar controles |

### Evidencia mínima para aceptación

Registro con revisión Git SHA completa, rama, runtime tag/commit, modelo A/B SHA y licencia, perfil/contexto/slot, hardware/driver, cuenta LAB, ZIP actual y anterior y SHA exterior, build/SBOM, tiempo real, pruebas PASS/FAIL/SKIP/BLOCKED, medidas observadas y manifest SHA. Revisar ocho fases y resultados por scope. Preservar no duplicación de casos y revisar si las metas de TTFT/rendimiento/temperatura son apropiadas antes de ejecución. No inventar fechas, holguras ni RTO/RPO.

---

## Historial de evidencia y revisiones anteriores

# Trazabilidad RC06
19 requisitos; 22 historias; 22 casos QA; 8 gates. Fuente != validación. Evidencia por commit en QA.

| Requisito | Historia | Caso | Gate | Fuente | Estado |
|---|---|---|---|---|---|
| R01 | US01 | T01 | G1 | src-tauri/src/gguf.rs | SOURCE |
| R02 | US02 | T02 | G5 | src-tauri/src/main.rs | SOURCE |
| R03 | US03 | T03 | G2 | src-tauri/src/gguf.rs | SOURCE |
| R04 | US04, US21 | T04, T21 | G1 | frontend/stream.js | SOURCE |
| R05 | US05 | T05 | G2 | src-tauri/src/context.rs | SOURCE |
| R06 | US06, US20 | T06, T20 | G4 | frontend/app.js | SOURCE |
| R07 | US07, US22 | T07, T22 | G4 | src-tauri/src/storage.rs | SOURCE |
| R08 | US08 | T08 | G6 | src-tauri/src/engine.rs | PARTIAL |
| R09 | US09 | T09 | G3 | scripts/build_engine.ps1 | PARTIAL |
| R10 | US10 | T10 | G4 | frontend/index.html | SOURCE |
| R11 | US11 | T11 | G3 | src-tauri/src/gpu_probe.rs | PARTIAL |
| R12 | US12 | T12 | G6 | tools/verify_runtime.py | SOURCE |
| R13 | US13 | T13 | G4 | src-tauri/src/storage.rs | SOURCE |
| R14 | US14 | T14 | G3 | src-tauri/src/engine.rs | PARTIAL |
| R15 | US15 | T15 | G6 | tools/package_release.py | PARTIAL |
| R16 | US16 | T16 | G4 | frontend/renderer.js | PARTIAL |
| R17 | US17 | T17 | G5 | src-tauri/src/process.rs | PARTIAL |
| R18 | US18 | T18 | G6 | src-tauri/src/runtime_integrity.rs | PARTIAL |
| R19 | US19 | T19 | G3 | src-tauri/src/memory_planner.rs | PARTIAL |

# Madurez de ingeniería y ruta crítica — corte 13/12/2026
Corte 13 diciembre 2026 local (14 UTC en Actions). Código auditado: 54ba123e2b818c205f668df6ecbe26baca711f6d059487414ff9618141c10ee1. Revisión previa fff0a866a02e8fe3081c54b91e6498590545a61388ebd00831d7b4951ab2ed36, run 49212862676: 121 PASS (50 Python, 22 JS, 48 Rust, 1 CTest), 1 Rust ignored; build/C#/runtime atestado/CLI/ZIP PASS; E2E FAIL HTTP 500 DevToolsActivePort file doesn't exist. Edge/driver/WebView2 158.0.4370.61; causa raíz no establecida. Run 49212862712 audit y SBOM PASS. Run 49213663556 HEAD auditado: Python/SDLC, JS y Rust success; build/E2E no concluidos al corte. Run 49213663558: locked graph success, auditoría en curso.

## Método provisional
19 requisitos existentes; peso P0=2, P1=1. Escala ordinal: 0 sin evidencia; 25 fuente parcial con carencia central; 50 mecanismo principal en fuente pero validación focal insuficiente o parte relevante pendiente; 75 pruebas focales relevantes aprobadas en revisión identificada y mecanismo principal disponible, falta validación integrada/física; 100 requisito validado integralmente y aceptado. Los grados son juicio de ingeniería sustentado, no esfuerzo medido ni probabilidad. No hay 100 mientras falte aceptación. Los pesos y la escala son decisión provisional de esta auditoría, no ratificados por propietario.
| ID | Prioridad | Peso | Grado % | Fundamento |
|---|---|---:|---:|---|
| R01 | P0 | 2 | 75 | metadata y rechazo probados; persistencia P14 pendiente |
| R02 | P0 | 2 | 50 | mutex/slot en fuente; alternancia real no demostrada |
| R03 | P0 | 2 | 75 | admisión y perfil 8K probados; props real pendiente |
| R04 | P0 | 2 | 75 | sincronización terminal y SSE probados; desktop pendiente |
| R05 | P0 | 2 | 75 | aritmética y fronteras probadas; prompt real pendiente |
| R06 | P0 | 2 | 75 | cancelación por UUID y guardado idempotente probados; E2E pendiente |
| R07 | P0 | 2 | 75 | SQLite, backup e importación probados; reinicio UI pendiente |
| R08 | P0 | 2 | 50 | loopback y cliente sin proxy; desconexión física pendiente |
| R09 | P0 | 2 | 50 | CPU GGUF real 8192 repetida en CI; SM61/GTX1050 pendientes |
| R10 | P0 | 2 | 75 | 20 checks nativos UI/IPC aprobados; historial interactuable; integral pendiente |
| R11 | P1 | 1 | 75 | validaciones NVML sintéticas; medición física pendiente |
| R12 | P1 | 1 | 75 | inventario, hash, PE probados |
| R13 | P1 | 1 | 75 | búsqueda y paginación SQLite probadas |
| R14 | P1 | 1 | 75 | métricas sintéticas probadas; generación real pendiente |
| R15 | P1 | 1 | 75 | ZIP MATCH, instalación Windows y preservación de destino existente probadas; rollback completo pendiente |
| R16 | P1 | 1 | 75 | renderer probado; JSON v1 incorporado y etapa Rust HEAD PASS; UI pendiente |
| R17 | P0 | 2 | 75 | Job Object y Drop probados Windows; crash físico pendiente |
| R18 | P0 | 2 | 75 | audit, SBOM, atestación e integridad previos PASS; release pendiente |
| R19 | P1 | 1 | 75 | cálculo CPU F16/GQA probado; calibración pendiente |
Suma ponderada vigente 2175/3100 = **70.16%** (+1.61 pp en MCF-FS-002; +4.03 pp respecto de 66.13% al inicio de MCF-FS-001). No es avance comercial exacto. Gates aceptados 0/8 (0%), documentos presentes 16/16 (100% presencia, no homologación), rama única 1/1 (100%). Fuente asociada 19/19, no requisitos terminados. Actualización documental no incrementa puntuación.

## Ruta crítica de dependencias vigente — MCF-CLOSE-004 (sin duraciones medidas; no CPM temporal)
El grafo separa habilitación de infraestructura, verificación focal, integración y aceptación del candidato. No se exige cerrar un gate para empezar otro trabajo independiente. Cada resultado se ata al SHA completo de Git (repositorio con formato de objetos SHA-256) y a hashes de artefactos distintos del commit. Congelar por SHA de main para ejecutar certificación, sin ramas adicionales; si cambia código de producto, revalidar el candidato.

| WBS | Predecesor | Trabajo P0 salvo indicación | Evidencia de salida |
|---|---|---|---|
| AC01 | — | CI, lock, auditoría/SBOM, build Windows | logs y artefactos exactos; base G0 |
| AC02a | AC01 | sesión W3C, versión/ventana, documento real, geometría e interacción | PASS de infraestructura, no G4 completo |
| AC03 | AC01 | runtime CPU atestado e IPC/contratos reales, tokenizer, plantilla, autorización local, streaming | contrato reproducible G1 |
| AC04 | AC03 | GGUF LAB fijado; 8K/1 slot, entrada medida próxima al límite, overflow, cancelación y recuperación | muestra CPU G2 en CI |
| AC05 | AC01 | CUDA12, 61-real, inspección SASS/DLL, SHA/licencias | build estático, no G3 físico |
| AC06 | AC03 | catálogo persistente de referencias, revalidación GGUF y modelos A/B elegibles; identidad/licencia/hash | catálogo reiniciable, no carga automática |
| AC07 | AC02a | UX, historial, navegación, búsqueda, accesibilidad, estados y exportación/importación | E2E focal sin modelo y geometría real |
| AC08 | AC03 | supervisor Windows existente, cierre abrupto auténtico, cambio A/B y recuperación ante fallo | prueba de PID propio y ausencia de huérfanos, G5 focal |
| AC09 | AC01 | SQLite existente, prueba de reinicio nativo, backup/restauración no destructiva, integridad | originales y copias verificadas, G5 focal |
| AC10 | AC04,AC05,AC06 | HP OMEN real; perfil CPU independiente y GPU con contexto fijo 8192, barrido acotado, métricas y estabilidad | GTX1050, RAM/VRAM, TTFT y tok/s medidos; G3 |
| AC11 | AC03,AC05 | diagnóstico y planificación de memoria, parámetros conservadores, límites verificables | errores/OOM explícitos, sin truncar ni degradar en silencio |
| AC12a | AC01,AC03 | staging candidato Windows CPU, CUDA opcional verificado cuando disponible, WebView2 prerequisite offline, manifiesto/SBOM/licencias | ZIP válido y ruta nueva; no G6 completo |
| AC02b | AC02a,AC04,AC06,AC07,AC08,AC09,AC12a | E2E integral sobre app instalada, con/sin GGUF auténtico y datos LAB, pruebas de teclado, cancelación, alternancia, reinicio | G4 y evidencia integrada G5 |
| AC12b | AC08,AC09,AC10,AC11,AC12a,AC02b | candidato final integrado, pruebas desconectadas, instalación y rollback LAB no destructivos | G6; confirmar preexistencia o instalador offline de WebView2 |
| AC13 | AC12b | certificar exacto SHA, repetir G0-G6 sobre revisión y entorno aplicables | informes completos, ninguna excepción oculta |
| AC14 | AC13 | aceptación explícita del propietario | G7; GO sólo con los ocho gates aceptados |

AC02a, AC03, AC05 y AC09 avanzan en paralelo después de AC01. AC02b no bloquea las pruebas focales de AC08/09; su aceptación integral sí depende de ellas. AC05 requiere infraestructura CUDA12, AC10 y cierre AC12b requieren el entorno físico autorizado; no descargar pesos ni instalar software físico sin autorización. P14 catálogo, P15 planner, P16 diagnóstico y P22 rollback permanecen pendientes hasta evidencia. No hay justificación para migrar el provider E2E funcional o bajar versiones de SQLite; conservar el arnés W3C real y la arquitectura existente. No usar métricas de GTX1650/RTX como sustituto de GTX1050; 8192 es el contexto mínimo por slot, no una exigencia de 16384 ni offload total. Predefinir con propietario umbrales de TTFT, tok/s, temperatura sostenida, RAM/VRAM y duración de estabilidad antes de aceptación de rendimiento; no inventar mediciones ni CPM/holgura sin duraciones. Referencias https://www.nasa.gov/reference/6-2-requirements-management/ ; https://dora.dev/guides/dora-metrics/ .

## Actualización de evidencia posterior al corte inicial
Para el código 54ba123e2b818c205f668df6ecbe26baca711f6d059487414ff9618141c10ee1, run 49213663556/job 151398984289 concluyó: 57 Python +22 JS +51 Rust +1 CTest = **131 PASS**, 1 Rust ignored, 0 fallos en esas suites. Las tres pruebas portable JSON v1 pasaron. Build desktop, C#, recepción/atestación CPU, CLI y paquete PASS. E2E global FAIL: HTTP 500 session not created: DevToolsActivePort file doesn't exist. ZIP interno 31,275,830 bytes, 61 archivos, SHA256 f0eec900bee89d29d9234a0cebeadfd9c0892a9ef9a6f6762f835cd9931c651e, MATCH, publisher_verified=false; artefacto temporal 16718207831. Run 49213663558/job 151398984382 concluyó SUCCESS (lock/SBOM/policy). No inferencia GGUF auténtica ni aceptación física. Los resultados citados corresponden al código auditado, no a la ejecución completa del commit documental posterior. La valoración 66.13% no cambia: las pruebas nuevas confirman grado focal, no validación integrada. 0/8 gates aceptados.

## MCF-FS-001 — incremento de ingeniería (evidencia parcial)
Entrada exacta: `7f6c212583ba2bf07db2f1a8143c68d9ee0f5e036bbc39bdaf7ee0c8598b443f`. Revalidada API: única rama main. Runs exactos 49214876356 (57 Python, 22 JS, 51 Rust, 1 CTest PASS, 1 Rust ignored; E2E FAIL), 49214876294 (audit/SBOM PASS). Se confirma runner `windows-2025-vs2026` y el defecto textual de `scripts/build_engine.ps1`.
- `d4b11a563089e3eabbc325f424c42931794344d75cd4c1c2f23adbc5f3c37981`: repara construcción Pascal, lock y Release. CI 49218493340 ya pasó parser PowerShell; SM61 real pendiente.
- `cd7ef3a40ffdba5d24267a39d001d239fe54dad549706eef81ff9142f2e579dd`: Windows 2022, diagnóstico de arranque y W3C; quality 49218493484 SUCCESS. E2E sigue pendiente de conclusión.
- `ac46c85862496549d72793fe3a3251811edb42391c6ff0cf442c8e0866c99319`: añade prueba CPU con GGUF oficial (sin modelo de producción), tokenización real casi límite y comprobación del uso; run 49218931935 en curso al corte.
- `d293fb0ed288a4e1503a0f38b05c9f3d5a2a6ed8a4b53da7c80fc99de44fcaf8`: instalación de ZIP exacto en LAB, rechazo de colisión, IPC/JSON no destructivo y SQLite en tareas bloqueantes; 49219299063 en curso al corte.
- Este incremento añade identidad SHA-256 observada del GGUF seleccionado, licencia declarada (no certificada), estimación Granite densa y auditoría estructural de fixture. Sus pruebas Rust y Windows requieren ejecución en CI de la revisión resultante.
Local Linux: 68 pruebas Python ejecutadas (67 PASS, 1 SKIP por instalación Windows); 22 Node PASS; compilación C11/C++20 con -Wall -Wextra -Werror y prueba nativa de cabecera PASS; SDLC 16 familias y 19 requisitos PASS estructural. El lock no cambió. Estas pruebas no son E2E, CUDA ni aceptación física.
La escala de 66.13% (2050/3100) se mantiene por falta de evidencia de grado superior en los requisitos. No se transfieren PASS entre revisiones de forma automática ni se cuentan implementaciones nuevas como integración probada. G0–G7 abiertos, 0/8 aceptados. NO-GO comercial. Recalcular al concluir los runs exactos; actualizar el handoff con estado real, no estimación de métricas.

### Evidencia auténtica posterior — revisión ac46c85862496549d72793fe3a3251811edb42391c6ff0cf442c8e0866c99319
CI 49218931935 / job 151415791308: build Windows, scripts, pruebas, CLI, paquete y `CPU_LAB_PASS`; quality 49218931913 SUCCESS. GGUF Qwen oficial SHA256 `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`. 1 slot, 8192 tokens, prompt cercano al límite 8144, máximo salida 16 y margen 32; usage real 8144 entrada / 3 salida, fin stop. TTFT 38.218 s, tiempo extremo a extremo 38.312 s; carga 0.734 s; prompt corto 41 entrada / 3 salida, TTFT 0.109 s, total 0.140 s. Son muestras del runner Windows CI, no de HP OMEN ni benchmark reproducido tres veces.
En 49218493340 y 49218931935 el arranque directo confirmó la ventana real en 261 ms y 255 ms respectivamente; el fallo pasó a incompatibilidad explícita: EdgeDriver 158 frente a WebView2 131.0.2903.86 sobre windows-2022. Se implementa selección del driver oficial por versión WebView2 y firma Authenticode Microsoft, exclusivamente en CI LAB; resultado E2E pendiente. No se instala ni degrada el runtime WebView2 del propietario.
Revaloración puntual R09 de 25 a 50 por inferencia CPU auténtica con 8K, sin SM61 ni GPU física: +50 ponderados, 2100/3100 = **67.74%** madurez provisional de ingeniería. R03/R04/R05 siguen 75, R10 sigue 50: falta integración/aceptación. La evidencia física y exacta de los commits posteriores permanece pendiente. 0/8 gates aceptados, NO-GO.

### Evidencia posterior — revisión d293fb0ed288a4e1503a0f38b05c9f3d5a2a6ed8a4b53da7c80fc99de44fcaf8
Run [49219299063](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49219299063), job 151416972569, concluyó: 68 Python +22 JS +51 Rust +1 CTest = 142 PASS, 1 Rust ignored; compilación Windows, .NET, CLI CPU, ZIP y verificación de instalación PASS. Candidato ZIP interno 61 archivos, SHA256 `fb3409ab4c27a8858c0bf933846ddecc3f1f2fb28c53421722807f21f152a767`, MATCH, publisher_verified=false, artefacto temporal 16721030262. Instalación en ruta nueva: STAGED_NEW_VERSION; prueba negativa: EXISTING_VERSION_PRESERVED. No activación, rollback integral ni restauración física certificados.
CPU_LAB_PASS repetido, artefacto 16720561538: 8192 contexto, 1 slot, 8144 entrada/3 salida cercanos al límite; TTFT corto 0.172 s, total 0.203 s; TTFT casi límite 59.953 s, total 60.032 s; carga 0.813 s. Medidas del runner, no HP OMEN. E2E FAIL por EdgeDriver 158/WebView2 131, ventana real en 252 ms. R15 sube de 50 a 75 por prueba focal real del mecanismo de paquete e instalación con preservación; R09 permanece 50. Madurez provisional **68.55%** (2125/3100, +2.42 pp). G0–G7 abiertos; 0/8 aceptados.
La revisión de corrección del driver `94e4c2c37b3739458efc54e29a8dfff965d30844073b1976fdeff4a348d44fd5` tiene run [49220115061](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49220115061) y audit [49220115109](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49220115109) aún en curso al registrar este corte; no declarar E2E PASS ni certificar el candidato del nuevo HEAD. El avance anterior está vinculado a sus revisiones exactas.

## MCF-FS-002 — nuevo diagnóstico y refinamiento
Entrada exacta `016e9f731e53f907935c2381d4aeda1033b60254a5383ffd2309ff72263fc932`. Run 49220723863/job 151421499573: 68 Python + 22 JS + 54 Rust + 1 CTest = **145 PASS**, 1 Rust ignored; Windows build/CLI/ZIP/instalación PASS, CPU_LAB_PASS por tercera vez en la campaña. Contexto 8192, un slot, prompt real 8144; TTFT corto 0.297 s, al límite 93.328 s, carga 0.859 s. Audit 49220723687 SUCCESS. ZIP exacto MATCH SHA256 `c53af1cf0b8dbf8d7ee2b1fd8adbd05018cb58e9b3125e1c7c4952686f57f3d5`, artefacto temporal 16721292044. No trasladar resultados a otro código.
El driver Microsoft firmado 131.0.2903.86 coincide con WebView2; ventana confirmada 258 ms y W3C session PASS, browserName webview2. **Fallo posterior** HTTP 404 no such element #prompt. El run 49220115061 tuvo el mismo fallo DOM y una descarga GGUF truncada por timeout, no un fallo de inferencia. No atribuir la causa a elevación/modo navegador sin evidencia.
Revisión `05119f301abd3233b8366dced042b39e9b13bc78e9fcecead86a508a582c9005`: custom-protocol de producción explícito, opciones nativas, selección estricta del documento local, diagnóstico de readiness y descarga con presupuesto acotado ampliado; smoke precedente a contrato CPU. CI 49223530520 y audit 49223530452 en curso al corte.
El incremento posterior extiende la misma suite con backup SQLite y restauración como copias, 2 turnos reales, recarga de modelo y rechazo excedente, métricas de UI, observaciones de RAM/VRAM y selección opt-in F16/Q8_0 GPU, evidencia JSON exclusiva. Las pruebas de control de harness son locales, **no sustituye** E2E ni prueba GPU. 73 Python locales (72 PASS, 1 SKIP instalación Windows) y 22 Node PASS; Cargo.lock intacto. Madurez conservadora **68.55%**, no se incrementa R10 hasta resultado real del documento y controles. Gates aceptados 0/8, NO-GO.

### Refinamiento de inferencia y Pascal (pendiente CI exacto)
Contratos del runtime de producción: comprobación de usage contra tokenización real y presupuesto, rechazo de finalización duplicada y de respuesta sin usage; telemetría de decodificación opcional validada contra tiempos y conteo del motor, separada de la tasa extremo a extremo. Probe local añade repetición explícita con mediana sin caché del prompt (máximo cinco muestras), sin descargar ni lanzar procesos adicionales. CMake GPU usa compilador CUDA12 comprobado, tests/ejemplos desactivados, verifica cache 61-real; cuobjdump se restringe al backend GGML CUDA exacto y no certifica ejecución. Perfil GPU exige capas positivas. 75 tests Python locales (74 PASS, 1 SKIP Windows), 22 Node PASS; tres regresiones Rust nuevas pendientes CI. Sin cambio de grado hasta evidencia real.


### Evidencia real de documento y controles — revisión 05119f301abd3233b8366dced042b39e9b13bc78e9fcecead86a508a582c9005
Run [49223530520](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49223530520), job 151430447787: 73 Python +22 JS +54 Rust +1 CTest = **150 PASS**, 1 Rust ignored; build Windows, CLI, empaquetado, instalación y CPU_LAB_PASS. Quality 49223530452 SUCCESS. CPU 8192/1 slot, entrada 8144/salida 3, TTFT corto 0.156 s y al límite 40.000 s, carga 0.594 s. W3C y readiness local reales PASS. 15 checks aprobados: prompt/controles, contexto, tema, nueva conversación, backup UI, IPC e importación/exportación real JSON Unicode/copia independiente/rechazo. E2E FAIL posterior al clic de conversación (HTTP 400 element not interactable). Corrección de la hipótesis de nav colapsado: el sidebar permite scroll, historial tiene altura mínima y el test verifica geometría antes de clic nativo. No reemplazar por click JS. R10 pasa 50→75 por evidencia focal nativa (peso 2, +50 ponderados), **2175/3100 = 70.16%**. El gate G4 y los demás siguen abiertos; 0/8 aceptados.
El siguiente incremento añade también prueba real de cancelación tras presupuesto in-budget, rechazo sin guardar respuesta parcial y cierre del motor. No declarar resultado hasta CI.

### MCF-CLOSE-004 — actualización real de CI y cierre del fallo de geometría
Revisión exacta `1de841e039c0bf7ac18ee0f8adc62232ed065ac6f4a95f2c4108c1b824b3c994` (Git SHA-256), run [49224787860](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49224787860)/job 151434484306: **155 PASS** (75 Python, 22 Node, 57 Rust, 1 CTest), 1 Rust ignored; build, packaging, staging CPU y contrato real CPU PASS. Quality [49224787852](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49224787852) SUCCESS. CPU_LAB_PASS: 8192/1 slot, 8144 tokens de entrada/3 salida, carga 0.672 s, TTFT corto 0.328 s, TTFT al límite 94.437 s (runner CI, no HP OMEN). ZIP SHA-256 `a0dd88170b2bd98476559eec07a04fcabfadc45172090fcfdb6a65bc01b65219`, no release comercial. W3C y documento real PASS; 20 checks nativos incluyendo geometría (historial 128px, botón 41px, viewport 749px), clic real, contenido inerte, dos copias de historial, backup listado e importado. El fallo se desplazó a `native_backup_original_preserved`: la prueba comparaba JSON serializado, sensible al orden de claves. La actualización concurrente de main corrige la comparación; el incremento focal exige comparación estructural de todos los mensajes en cuatro IDs distintos, incluyendo los dos originales; regresión local cubre reordenación de claves, ausencia de originales, duplicados, alteración y reordenación de mensajes. Veredicto Windows aún pendiente, no afirmar preservación integrada hasta ejecución de la corrección. 76 pruebas Python locales (75 PASS, 1 SKIP instalación Windows), 27 Node PASS tras conservar OBSIDIAN PREMIUM; SDLC estructural PASS.
Cálculo vigente: 12 P0 + 7 P1 = 31 unidades de peso; 3 P0 al 50, 9 P0 y 7 P1 al 75. `(3*2*50 + 9*2*75 + 7*75)/(31*100) = 2175/3100`, **70.16%**; media simple 71.05% no es la escala ponderada. 0/8 gates aceptados, NO-GO. No incrementar madurez por corregir el arnés o redactar la ruta.

### MCF-BE-001 — resultado de CI de la baseline de entrada
La revisión exacta `1c3c7ab670ca7c10b8798e60573a248c5420187ed59f25579ee835f4f9247f5b` concluyó satisfactoriamente en [run 49226774601](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49226774601), job 151440956432, y [audit 49226774645](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49226774645). **161 PASS** (76 Python, 27 Node, 57 Rust, 1 CTest), 1 Rust ignored; build Windows, C#, CLI, paquete y staging no destructivo PASS. ZIP interno 31,342,391 bytes, SHA-256 `6698e0d1c1b06b0910e41200d05ec3be5210caa83635b4e044cabcfe825ea726`, MATCH; artefacto temporal 16722973615. E2E sin modelo **30 checks PASS**; E2E real modelo LAB **48 checks PASS**, incluyendo los dos originales y copias independientes, dos respuestas, recarga del mismo GGUF, rechazo de contexto y cancelación. Los 30 checks comunes no deben contarse como 78 requisitos distintos. Evidencia desktop 16724225638, CPU 16724006884.
CPU LAB Qwen SHA `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`, 8192/1 slot, carga 0.687 s; corto 41+3 tokens, TTFT 0.312 s, total 0.343 s; frontera 8144+3 tokens, TTFT 93.953 s, total 94.047 s. Tasa extremo a extremo 8.746 y 0.0319 tok/s; decode desconocido. No es HP OMEN ni velocidad representativa del equipo. E2E UI real: TTFT 459/213 ms, 8/10 tokens, 13.33/21.74 tok/s extremo a extremo en dos turnos de CI.
Revaloración conservadora R02 (modelo único) 50→75, +50 ponderados por descarga/recarga real del mismo modelo con un slot y cancelación acreditadas, aún sin alternancia auténtica A/B ni cierre abrupto. R08 y R09 permanecen al 50, otros 17 al 75. Suma **2225/3100 = 71.77%**, +1.61 pp. No se atribuye al nuevo código sin ejecución. G0–G7 no aceptados (0/8); el candidato de entrada sí superó las etapas de laboratorio indicadas. AC02b integral y AC08/09 aún requieren A/B, reinicio, cierre abrupto y aceptación. G3 y AC10 hardware físico; AC12b prueba offline/rollback; AC13/14 candidato exacto y propietario. NO-GO.

### Diagnósticos de rendimiento de MCF-BE-001
Se conserva el motor fijado; herramientas LAB independientes comparten parser SSE/contrato real y requieren uso correlacionado en el benchmark de servidor. Se añade estimación F16 híbrida explícita separando RAM, commit y VRAM libre observada, presupuestos de pesos y capas KV indicados, sin asumir distribución por número de capas. El auditor GGUF informa bytes almacenados por bloques de tensor reconocidos y fuera de bloque, no residencia VRAM. Reservas de ejemplo son hipótesis, no umbrales térmicos o certificación. R19 no aumenta por estos cálculos sintéticos; falta calibración GPU física y planificación integrada en Rust. Referencia NVML: https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html .

### MCF-BE-001 — primer cambio de motor validado
Revisión `9f60526170b5549c86a66db7c4d9ed7a05171733c29bfb7b26b15933476b8a2f`: [candidate 49228331175](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49228331175), job 151445993015 SUCCESS y [audit 49228331309](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49228331309) SUCCESS. 76 Python +27 Node +58 Rust +1 CTest = 162 PASS, 1 Rust ignored. Desktop sin modelo 31 PASS y desktop GGUF auténtico 53 PASS; pruebas nuevas current_model vacío, selección inválida preserva modelo, rechazo contextual preserva, no recarga y generación recuperada sin recargar PASS. Candidato ZIP interno 31,351,666 bytes, SHA-256 `dc39a1629dd3861831f7713d4d3211621bc88af5ca807e0c8fa65859c4ea264a`, MATCH, staging y colisión preservada PASS. CPU contrato 8192 real, 8144+3, TTFT corto/al límite 0.297/93.344 s; tasas extremo a extremo 8.721/0.0321 tok/s en CI, no HP OMEN. La mejora refuerza grados 75 de R02/R05/R06; no incrementar por encima sin aceptación. 71.77%, 0/8 gates aceptados.

### MCF-BE-001 — alternancia LAB A/B/A
Se fija segunda cuantización GGUF Qwen 0.5B oficial (Q4_0) independientemente de Q4_K_M; fuente: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/commit/6dd44a1fb35d11b5d1b28902876ce3cc9e882d0e y puntero LFS https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/raw/main/qwen2.5-0.5b-instruct-q4_0.gguf. CI valida tamaño y SHA de cada variante. El desktop E2E exige identidad distinta, 8192 efectivos, generación real en B y retorno a A, ambas referencias ready y conservación de los dos historiales originales. Misma familia/arquitectura, no dos familias ni prueba física. No acredita ausencia de huérfanos, reinicio, G5 ni avance por sí solo; pendiente CI del commit exacto.

Reinicio nativo CI: tras el cierre de la sesión A/B/A, una sesión WebDriver nueva ejecuta el mismo candidato sin modelos y verifica por UUID/digest los cuatro chats LAB (sin registrar su texto) y las dos referencias listadas, sin carga automática. No borra ni altera SQLite; pendiente ejecución exacta. No equivale a terminación abrupta ni rollback entre versiones.

Prueba Win32 adicional de Job Object: fixture de propietario explícito y descartable crea un miembro mediante el supervisor real; el test obtiene handle sólo de sincronización/consulta antes de terminar abruptamente su propio Child y confirma que el miembro se vuelve señalizado. No finaliza PIDs ajenos ni toca procesos de usuario. El fixture auxiliar queda ignorado en el listado normal y se ejecuta exclusivamente mediante su prueba supervisora. Es evidencia del mecanismo OS, no de caída completa de la aplicación/llama-server; pendiente Windows CI.


### Corte MCF-BE-001 — evidencia y continuidad
- Revisión `46b4f5d32735ee2f8b0b9a0e51b981575119ac10edbd77cf110788074cb5adb1`: [candidate 49229074125](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49229074125) job 151448460066 SUCCESS; audit 49229074091 SUCCESS. 87 Python +29 JS +58 Rust +1 CTest = **175 PASS**, 1 Rust ignored. Desktop sin modelo 35 checks PASS y GGUF auténtico 64 checks PASS; en ambas sesiones el subensayo de matriz responsive quedó BLOCKED (no identificación inequívoca de ventana); no constituye aceptación integral. Candidato ZIP interno SHA-256 `0f6e66be3fa8b772dec47ccafb3e06fae632d14ae2e85522f91059030a6b34c0`, 31,353,861 bytes MATCH, instalación no destructiva PASS. CPU 8192/1 slot, 8144+3 tokens uso real, carga 0.609 s, TTFT corto 0.171 s, cercano al límite 67.422 s, tasas extremo a extremo 14.778/0.0444 tok/s, decode no observado. CI no representa la HP OMEN.
- `d93ed3fc5784`: catálogo persistente, audit SUCCESS y Rust tests SUCCESS; E2E completo pendiente al corte.
- `47c28cb38735`: directorio tensorial y planner F16; audit SUCCESS y Rust tests SUCCESS; E2E completo pendiente al corte.
- `a551b4de949a`: segunda variante oficial Qwen Q4_0 fijada y arnés A/B/A real; CI 49231066201 pendiente al corte.
- `4b7fe2fb92db`: reinicio real y comprobación estructural de cuatro chats sintéticos mediante UUID/digest y dos referencias GGUF; CI 49231297344 pendiente al corte.
- `41e8e464a34b`: prueba OS de terminación abrupta de propietario sintético mediante Job Object y observación de handle del miembro propio; CI 49231493438 pendiente al corte.
- Madurez acreditada conservadora **71.77% (2225/3100)**, +1.61 pp desde 70.16%; **0/8 aceptados, NO-GO**. No subir por cambios no ejecutados ni transferir PASS entre revisiones. Pendiente G3/AC05/AC10 CUDA Pascal y HP OMEN reales; AC08 caída auténtica de llama-server y aplicación, AC12b ensayo desconectado/rollback binario y datos entre candidatos, G7 aceptación del propietario. Cierre de CI exacta, sin nuevas ramas ni cambios a runtime/lock requeridos.

### MCF-UX-001 — evidencia exacta y rediseño de experiencia
Revisión `465257f0291dcebe8cf42ebad878139c9fa21fb90723d90c54a73efb56a4b050`, candidate 49314552029 SUCCESS, audit 49314551987 SUCCESS. 189 pruebas focales (92 Python +29 Node +67 Rust +1 CTest), 2 Rust ignored; 49 checks nativos sin modelo, 85 con GGUF auténtico y 11 reinicio PASS; alternancia A/B/A e identidad, 5 tamaños de ventana y preservación de catálogo/chats comprobados. Fortalece R02/R06/R07/R10/R13/R16 ya graduados 75; no constituye aceptación G4/G5/G7 ni habilita GPU física. Conserva 17 requisitos al 75 y R08/R09 al 50: **2225/3100 = 71.77%**; no inflar por conteo de pruebas. Incremento frontend OBSIDIAN PREMIUM: auditoría visual de PNG real y 10 heurísticas, rediseño, zoom nativo acotado, nuevas pruebas UX y captura real en CI. Ver docs/12_QA.md. Pendientes ejecución del nuevo SHA, comprobación iterativa de capturas, validación humana de usabilidad, Narrator/DPI/contraste alto, física HP OMEN, offline/rollback y G7. Sin nuevas ramas ni dependencias.

### MCF-UX-E2E-SIM — recuperación de guardado

`tests/test_ux_simulation.cjs` (27 escenarios de DOM/IPC simulados) enlaza el mandato de prevención de pérdida, control del usuario, estados fieles, modelos, reflow lógico y operaciones conversacionales con el código real. Dos defectos detectados en la baseline `e57094533621` fueron corregidos: bloqueo/reintento o borrador recuperable cuando la escritura inicial no se confirma; presentación Markdown aunque la persistencia terminal no se confirme. El harness no reemplaza pruebas físicas ni nativas. 61 JS + 23 Python focalizadas PASS en local; requisitos de aceptación y nueva CI separados.


## MCF-CLOSE-003 — physical campaign automation
Implementation increment only, not evidence of physical execution. Nine named entry points in scripts/certification and tools/certification, with shared evidence contract, pinned model/candidate identities, strict phase policy and no network modification. See [CERTIFICATION_PHYSICAL.md](CERTIFICATION_PHYSICAL.md). G0–G7 remain open for independent exact-candidate acceptance. AC01–AC14/weighted maturity unchanged until new evidence is accepted. Python unit tests exercise malformed, missing, inconsistent and tampered receipts, context and structural SQLite comparison; Windows CI parses PowerShell recursively and runs certification Plan/CI in NOT_RUN physical scope. Physical CUDA, runtime memory, crash/orphan, offline, rollback and owner acceptance remain to be executed on isolated HP OMEN.

### UX-003 — paridad de tareas y control contextual

Inspección de evidencia nativa real `49352657202/16792760707`: detectados CTA recortado a zoom 200% y foco doble, y fallo de habilitación de envío tras clear. Composer compacto, sincronización de edición y borrado por teclado, selección reciente automática de referencia (sin carga automática), acciones de edición y generación de variante en rama no destructiva por turno. Pruebas ampliadas: 32 simulaciones/66 JS, 23 Python focalizadas PASS; gate visual y E2E nativo del nuevo SHA pendiente. Las mediciones humanas y del HP OMEN no se deducen de los fixtures.

### MCF-INT-001 — corte de integración contractual

Entrada `76d2f7aeda327603822540d203e72cdc490e4cc2d1112c83de3aed6abf8d5248`: candidate 49358004234 y quality 49358003968 SUCCESS en la revisión exacta. El incremento refuerza R04/R05/R06/R07/R13: orden y validación de eventos de Channel, paridad de registro/firmas/documentación IPC, advertencia de recuperación volátil y coherencia de guardado/cancelación. Evidencia local nueva: 82 JS +111 Python +1 C = **194 PASS**, 1 Python SKIP Windows; 16 familias/19 requisitos SDLC estructural PASS. Sin Rust/Windows/GGUF/CUDA ejecutados localmente; los nuevos binarios y métricas no se certifican. Ver docs/12_QA.md.

Revaloración: 17 requisitos mantienen 75 y R08/R09 mantienen 50; **2225/3100 = 71.77%**, sin cambio por incremento de pruebas aisladas. 0/8 gates aceptados; NO-GO. AC01/AC02b deben repetirse para el commit del cambio; AC05/08/10/12b siguen sujetos a CUDA Pascal, recuperación física, operación desconectada y rollback. Se mantiene AC13 exacto y AC14 aceptación del propietario. No se declara durabilidad de guardados pendientes ante cierre abrupto. Evaluar próxima fase un mecanismo transaccional local con política explícita de privacidad y pruebas de migración, reinicio, reenvío idempotente y rollback antes de implementarlo.

## MCF-KCP-001 — ingeniería transferida, sin incremento de madurez
P0 por orden del propietario. R09/R11/R14/R19 conservan niveles vigentes: código y fixtures sintéticos no cierran G3 ni G4. Se añaden recomendación F16 con reserva, aplicación voluntaria y registro exacto de offload reportado. Próxima evidencia: candidato Windows exacto; 8192 auténtico CPU/GPU en hardware, comparación del perfil en tres repeticiones, recuperación y offline/rollback. G0–G7 siguen abiertos, 71.77%, NO-GO.

## MCF-REF-001 — ampliación de producto
Se incorporan recuperación léxica de fuentes con vista previa y perfiles aplicados explícitamente. [Registro individual de referencias](REFERENCE_CAMPAIGN.md). Sin cambio en las pruebas históricas ni en los gates; CI exacta, WebView2 y SM61 físicos pendientes. El nuevo frontend requiere nuevo build del escritorio; R7.3 y MCF_INICIAR.py fijado al SHA anterior son históricos, no contienen estas funciones.
