# Lecciones transferibles — campaña física NEBULA-OMEN R10 y trabajo cruzado (18/12/2026)

> **Registro documental para MINI CHAT FULL, no implementación ni certificación.** Fuente: resultados de consola y archivos de evidencia de la campaña física NEBULA-OMEN R10 comunicados en SPECIAL ONE el 18/12/2026; alcance limitado a ese proyecto. No se copian sus componentes, modelos, datos personales, tokens, rutas de usuario, binarios ni criterios de aceptación a MINI CHAT FULL. No se alteran los gates de MCF ni sus requisitos. Este registro amplía `docs/OPERATIVE_CONTINUITY.md`; no lo sustituye.

## 1. Hechos discriminados por evidencia y alcance

| Observación | Evidencia reportada y límite | Consecuencia transferible |
|---|---|---|
| ZIP de distribución R10 | SHA-256 externo del ZIP original coincidió; manifiesto de 446 archivos y verificación individual de SHA-256 446/446 PASS. | Separar identidad de artefacto, manifiesto de contenido y metadatos de filesystem. |
| Verificador Windows | `Path.lstat()` frente a `os.fstat()` devolvieron campos de identidad iguales excepto `st_ctime_ns`, con una diferencia observada ~1.010447 s. Tras corrección local específica y actualización controlada de manifiesto, 446/446 PASS. | Diseñar comparación de identidad multiplataforma; `st_ctime_ns` está obsoleto en Windows Python 3.12; no inferir corrupción de bytes por divergencia de timestamps. |
| Defecto repetido en runtime | Un segundo uso de `st_ctime_ns` causó fallos en herramientas de archivos y pruebas de edición, búsqueda y ejecución. | Auditar **todos** los usos de un patrón defectuoso, no solo la primera excepción, y crear regresión común del primitivo. |
| Inventario contaminado | ZIP y posteriormente scripts HOTFIX y carpetas de backup dentro del árbol protegido produjeron errores `no inventariado`; al trasladarlos fuera, el manifiesto volvió a 446/446 PASS. | Distribución, árbol instalado, wheelhouse, backups, pruebas y evidencias fuera del inventario de fuentes; no ignorar entradas inesperadas arbitrariamente. |
| Pruebas de seguridad omitidas | `unittest` mostró 433 tests, 0 fallos de aserción, 0 errores y 3 SKIP; el gate propio bloqueó por `test_symlink` indisponible. Tras habilitación expresa de enlaces simbólicos y prueba focal real, la campaña reportó unidad PASS. | Un `OK (skipped=N)` no acredita controles de seguridad obligatorios; preflight de privilegios antes de suites extensas, distinguir BLOCKED de FAIL. |
| Transporte HTTP MCP | La cancelación tras cabeceras superó el umbral de 1.5 s (observación ~2.5 s); un parche de `shutdown()` no bastó en Windows; se cambió a E/S no bloqueante y pruebas posteriores reportaron PASS. | Separar plazos de conexión/operación/lectura, probar interrupción en cada fase de red, evitar reintento de efectos inciertos, validar en Windows real. No trasladar el PASS al transporte de MCF. |
| Windows paths/texto | Rutas Windows 8.3 y largas discrepaban en aserciones textuales; CRLF/LF y consola mal decodificada afectaron tests; `glob`/`grep` exhibieron diferencias. | Equivalencia por identidad/canonicalización controlada, pruebas Unicode, separadores, CRLF, dispositivos reservados y traversal; no usar comparación textual ingenua como identidad. |
| Benchmark | División entre cero al usar reloj de resolución insuficiente para operación mínima. | Temporizador monotónico de alta resolución, intervalo mínimo y resultado INDETERMINATE cuando no es medible; no inventar throughput. |
| Instalación física de componentes | `venv`, identidad, dependencias, `pip check`, versión Qt, MCP diagnóstico, KoboldCpp y GGUF se verificaron en instalación; más tarde CPU real, Qt real y agente real reportaron PASS. | Preflight diferenciado y reanudación desde fase fallida; preservar venv/modelos, evitar reinstalación/copia redundante. |
| Qt/QThread | Durante E2E se observó `TypeError: 'Event' object is not callable` en `QThread::event()`; conflicto con atributo `self.event` de cancelación y posterior revisión sin esa excepción. | No sombrear métodos virtuales de `QObject`; probar eventos reales, hilos, cierre/cancelación y señales bajo GUI nativa. |
| Multiagente y evidencia | Un marcador literal de DOM (`NEBULA_JS_42`) fue inicialmente sustituido por contenido inventado y propagado entre 4 roles; después el modelo reprodujo el marcador pero omitió `[F1]`, quedando PARTIAL. Parches posteriores de extracción y atribución literal se reportaron PASS focal, sin aceptación final R10 demostrada aquí. | Separar fuentes primarias de mensajes generados; impedir propagación de alucinaciones entre roles; evaluar simultáneamente exactitud, citas y abstención; atribución literal inequívoca no acredita verdad de la fuente ni consulta abierta. |
| Evidencia de CPU/navegador | Una campaña reportó CPU real GGUF, Qt/Chromium JavaScript y captura DOM PASS, pero E2E multiagente FAIL; GPU Pascal, web pública y cierre integral no acreditados entonces. | Evitar sumar PASS de subsistemas como PASS global, mantener matríz de alcance y aceptación por versión/entorno. |

**Nota de trazabilidad:** la mención de una campaña posterior HOTFIX 05 expresa una *corrección candidata* con pruebas focales declaradas, no una certificación independiente del escenario Windows ni una prueba de ningún componente de MINI CHAT FULL. Las cifras aquí citadas pertenecen exclusivamente a NEBULA-OMEN R10 y a sus revisiones locales; no cuentan como tests de MCF.

## 2. Reglas permanentes operativas

1. **Antes de tocar código:** comprobar HEAD, `git status`, rama única `main`, fuentes canónicas, evidencias por SHA, rutas reales y cambios existentes. No `reset --hard`, `clean`, force push ni duplicar checkouts.
2. **Compatibilidad de OS:** definir identidad de archivo según sistema; en Windows Python 3.12 evitar depender de `st_ctime_ns` como fecha de creación o como único comparador de identidad. Mantener controles anti-symlink/reparse, enlaces duros, TOCTOU y hash de contenido.
3. **Inventario protegido:** validar SHA externo del paquete; validar todos los hashes e inventario. Guardar ZIP/backup/venv/logs/hotfixes fuera del árbol inmutable; en modo instalado autorizar solamente rutas generadas **explícitas**.
4. **Parches transaccionales:** reproducir RED; aplicar mínimo cambio; comprobar sintaxis y contratos; respaldo externo y restauración; regenerar únicamente entradas afectadas de manifiesto; validar GREEN y regresión desde copia limpia. Nunca reformar manifiesto para esconder corrupción.
5. **PowerShell robusto:** operaciones autocontenidas, `-LiteralPath`, rutas Unicode y espacios, códigos de salida, no depender del CWD; probar sintaxis con parser real en Windows cuando haya entorno, y evitar complejidad de `-c` inline.
6. **Preflight de seguridad:** capabilities symlink/reparse, permisos, procesos propios, Job Objects, capacidad de cancelar y recuperar; un control obligatorio `SKIP` debe clasificarse BLOCKED, no PASS global.
7. **Procesos/red:** identificar el proceso por ruta/propiedad/sesión y no por nombre; respetar timeout independiente por etapa, generación cancelada, no reintentar operaciones con efecto incierto, evitar interferencia con otros proyectos.
8. **QA físico:** ejecutar CPU real, interfaz WebView2/Tauri, SQLite, reinicio, streaming, cancelación y E2E usuario en el **commit exacto** de MCF; distinguir Linux, Windows CI y HP OMEN físico. CUDA Pascal SM 6.1 requiere prueba específica y logs.
9. **Calidad de IA:** medir afirmaciones contra evidencia primaria, identidad de documentos, modalidad/negación, contradicciones, cita y sufiencia conjunta; no hacer de una cita sintácticamente válida una garantía semántica. Requerir abstención ante ambigüedad o evidencia insuficiente. Mantener muestras ciegas y casos adversariales.
10. **Progreso:** contar pruebas distintas; separar PASS, FAIL, SKIP, BLOCKED, NOT RUN, VERIFIED y ACCEPTED; no copiar estadísticas de proyectos donantes al reporte actual. Cuando falla la suite, preservar ZIP de evidencia que incluya excepción original y entradas suficientes para reproducir.
11. **Coste y autonomía:** reutilizar venv, pesos y caches ya verificados, no exigir gastos/servicios/cloud nuevos, y ejecutar la máxima tarea autorizada reversible sin convertir al usuario en depurador de scripts.
12. **Continuidad:** actualizar fuentes de verdad antes de prometer versiones; los informes de otros proyectos son advertencias y patrones, **no cambios funcionales** en MCF.

## 3. Aplicación concreta a MINI CHAT FULL sin alterar arquitectura

| Prioridad | Acción propuesta | Estado aquí |
|---|---|---|
| P0 | Auditar diferencias Windows de identidad/path y fixtures LF/CRLF en scripts Python/Rust, parser PowerShell y artefactos; añadir tests dirigidos si aparecen defectos reales. | RECOMMENDED; NOT RUN |
| P0 | Reproducir y corregir **los tres gates semánticos actuales de N01**: `native_gguf_review_model_quality`, `native_encoder_prospective_quality`, `native_encoder_v3_quality`; no elevar umbrales por aproximación ni permitir que una cita formal tape contradicciones. | BLOCKED / ruta crítica vigente |
| P0 | Mantener RAM/VRAM reales y contexto >=8192 en la política aprobada; comprobar que `staging`, hashes de fuente y wheelhouse/cachés no se mezclen con entregas inmutables; continuar sólo desde HEAD canónico. | REQUIRED; NOT RUN aquí |
| P1 | Añadir preflight de privilegios a las pruebas físicas (symlink, cancelación de procesos, WebView2); conservar reportes aun en error y configurar recuperación sin reinstalar. | RECOMMENDED; NOT RUN |
| P1 | Ensayar interrupción real de transporte y GUI, ventanas cortas de tiempo y Unicode/CRLF/8.3 en Windows; criterios explícitos de recuperación e idempotencia. | RECOMMENDED; NOT RUN |
| P1 | Someter inferencias formal/neuronal a evaluación de fundamentación con evidencia primaria y citación vinculada a IDs válidos, sin convertir una coincidencia literal en verificación factual. | RECOMMENDED; NOT RUN |

## 4. Estado de MCF que NO cambia por este registro

- Rama canónica: `main`. N01 de referencia `9b0603a46021953043cc8819b0c873009403cab172499adb30e39dca18128eaa`; revisiones documentales posteriores existen y se deben verificar con GitHub antes de actuar.
- CI N01 Candidate `50226527104`: **FAIL global** por tres pruebas de calidad semántica; funcional Windows CI PASS según recibo del paso. Dependency audit `50226527120`: SUCCESS.
- Memoria SQLite v6 y motor formal Rust implementados parcialmente; modelos nuevos de embedding/reranker/NLI y suficiencia factual conjunta no acreditados en producción.
- **G0–G7: 0/8 ACCEPTED; NO-GO.** No cambian requisitos, motores autorizados, pesos, contratos ni gates.
- No se ha certificado MCF físicamente en HP OMEN a partir de la campaña NEBULA-OMEN. No se transfieren resultados de CPU Qt/Chromium/KoboldCpp a la pila MCF Tauri/WebView2/llama.cpp.

## 5. Fuente de procedimiento contrastada

- Python 3.12 `os.stat_result`: https://docs.python.org/3.12/library/os.html — `st_ctime_ns` obsoleto para Windows, `st_birthtime_ns` disponible.
- GitHub REST Contents: https://docs.github.com/en/rest/repos/contents — actualizaciones por SHA de blob; nunca escribir sin identificar estado.
- Evidencias de consola y ZIPs de la campaña física NEBULA-OMEN R10 del 18/12/2026, entregadas en SPECIAL ONE. Las observaciones no sustituyen ejecución/revisión propia en MCF.
