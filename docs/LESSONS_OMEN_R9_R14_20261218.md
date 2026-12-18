# Lecciones transferibles verificadas: OMEN AI PACK SUPREMO R9–R14.3 (18/12/2026)

> **Documento de transferencia hacia MINI_CHAT_FULL.** Evidencias procedentes de ejecuciones Windows comunicadas por el propietario y de artefactos examinados en la conversación de OMEN. **No implica que estas capacidades estén implementadas o verificadas en MINI_CHAT_FULL.** No modificar el motor exclusivo de MCF, sus umbrales, memoria, SQLite, código, modelos, ramas ni requisitos. Fuente canónica MCF: `main`; estado comercial MCF **NO-GO, 0/8 ACCEPTED** según `AGENTS.md` y `docs/OPERATIVE_CONTINUITY.md` consultados el 18/12/2026.

## Resumen ejecutivo

La secuencia OMEN R12→R13→R14 expuso **cuatro fallos de proceso evitables**: (1) hotfix funcional fuera del binario/lanzador principal; (2) construcción .NET con restauración y publicación de propiedades incompatibles, lockfiles y origen NuGet mal resueltos; (3) manifiesto firmado de una versión anterior aplicado a archivos ya actualizados; (4) runners físicos y fixtures incompatibles con su propia versión, provocando FAIL antes de medir el hardware. La respuesta correcta es **preservar el producto funcional, inspeccionar fuente/artefactos/runners reales y reparar el contrato exacto**, no repetir reinstalaciones o relajar gates. Un `PASS` de inferencia aislada no aprueba GUI, seguridad ni campaña integral.

## Evidencia OMEN observada y límites

| Evento | Evidencia | Interpretación admisible |
|---|---|---|
| R12 | Formulario gráfico /api/engine/start HTTP 400; inferencia directa del servidor llama.cpp CPU y conversación HTTP completadas en Windows | CPU GGUF real PASS focal, integración de inicio gráfico FAIL |
| R4 | Hotfix en `SDK_MAESTRO_IA_WINDOWS/HOTFIX_R12_...`; HTTP 200 y respuesta CPU en backend de publicación aislada | No corrige automáticamente binarios ni lanzador principal |
| Auditoría Windows 18/12 11:51 | `INICIAR_SDK_MAESTRO.cmd` → `INICIAR_STUDIO.cmd` → `BIN/WIN_X64/OmenStudio.exe`; `SRC/Ui/index.html` y `app.js` principales sin referencia `engineContext`, carpeta R4 sí corregida | **R4 no estaba integrado en la instalación principal**, aunque existía código corregido |
| R13 18/12 11:54 | Restauración/publicación .NET 10.0.405 y verificación SHA de fuentes `index.html`/`app.js` y output publicado PASS | Consolidación de archivos real; **no** E2E ni manifiesto global |
| R13 GUI | Modelo externo MiniCPM5-2B, motor administrado en 127.0.0.1:8080, chat generado | E2E funcional focal con ese modelo; no implica memoria/streaming/MCP enteros |
| Vulkan 18/12 13:05 | GTX 1050 reconocida como `Vulkan0`; llama.cpp `offloaded 4/43 layers to GPU`, GPU model buffer 294.84 MiB, KV 24 MiB, compute 68 MiB; inferencia real | **Offload real en GTX 1050 PASS** sólo para MiniCPM5, 4 capas, contexto configurado 8192; **no** full-offload, ni prueba física de 8192 tokens usados ni comparación controlada CPU/GPU |
| R14.1 | Runner R12 rechazó `--out` bajo raíz del paquete (`NEW directory outside pack required`) | Fallo de preflight, no fallo de GPU ni modelo |
| R14.2 | Reconstrucción local de integridad: 9936 archivos PASS y 1015 archivados, recovery externo; gate `integrity_after` PASS | Integridad **local reconciliada**, no autenticidad independiente de los nuevos archivos ni certificación de release; conservar recovery |
| R14.2 campaña | `app_real_CPU_E2E PASS`, `app_E2E FAIL`, `CPU_A/GPU_B/CPU_A2 FAIL`, `browser_OS_egress NOT_RUN`; status INCOMPLETE/NO_GO | No convertir campaña global FAIL a éxito; consultar logs de cada gate por SHA antes de atribuir causas |
| R14.3 | Se preparó un ejecutor correctivo que pretende adaptar `PHYSICAL_CHECK.py`, TEMP MCP e instrumentación CLI | **IMPLEMENTADO/REPORTADO**, sin ejecución física R14.3 aportada en esta secuencia; resultado aún NOT RUN |

Las rutas físicas de OMEN pertenecen a otro proyecto. **Nunca copiarlas a MCF**; MCF tiene su propio repositorio, configuración, modelos y rutas canónicas. Conservar SHA, salida y entorno asociados a cada corrida. Evitar difundir rutas de perfil personales o contenido de conversaciones en CI público.

## Lecciones operativas aplicables a MINI_CHAT_FULL

### 1. Compilación, despliegue y cadenas de dependencia

- Tratar **fuente, assets/UI, binario, runtime, lanzador, configuración y manifiesto como un único release coherente**. Una corrección de DOM/JS en directorio temporal no acredita el ejecutable de producción; comprobar el recurso efectivamente servido y binario real invocado.
- IDs DOM deben ser únicos. El defecto OMEN `id="context"` duplicado entre sección e input hizo que JS recuperase el elemento incorrecto, generase un valor numérico no válido y terminara en HTTP 400. Probar interacción desde navegador real con payload inspeccionado, no sólo unidad JS. En MCF aplica como patrón frontend, **no como defecto observado en su UI**.
- Si se cambia perfil MSBuild (RID, FDD/SCD, target), **alinear propiedades entre restore/build/publish**. Confirmar dependencias offline, `NuGet.Config` válido y lockfile para el mismo contrato; investigar NU1101/NU1301/NU1004 antes de improvisar flags. MCF usa principalmente Rust/Tauri: equivalentes son `Cargo.lock`, `pnpm/npm` locks y dependencias WebView2; **no añadir .NET ni NuGet a MCF** por esta lección.
- Publicaciones framework-dependent deben incluir los assemblies/assets necesarios y localizar explícitamente el runtime. Comprobar `--version`, `--list-runtimes` y arranque real; no asumir que copiar un EXE basta.

### 2. Integridad y migraciones

- Un manifiesto de R9 sobre R13 produjo FAIL legítimo: distinguir **corrupción** de **modificaciones autorizadas** comparando manifiesto de origen, diff exacto de archivos, publicación verificada y backups. No regenerar hashes a ciegas ni debilitar un verificador fail-closed.
- Producir manifiesto *del nuevo release* tras consolidación, con política explícita para temporales, cachés, backups externos y logs; preservar manifiesto histórico inmutable y ledger de cambios. Un verificador que prohíbe archivos extra requiere ubicación de trabajo fuera del paquete, compatible con el contrato de seguridad.
- Evitar que el reparador rompa la procedencia: revisar hashes de las entradas **antes** de generar el inventario nuevo, respaldar, aplicar en staging, verificar byte a byte, publicar con rollback y verificar postcondiciones. Un `PASS LOCAL INTEGRITY` sólo acredita consistencia bajo la nueva línea base.

### 3. Pruebas físicas y runners

- **Preflight del runner real**: leer implementación y CLI `--help`, contrato de directorio de salida, flags del verificador subyacente, puerto libre, versión de runtime, modelo SHA y ubicación permitida de TEMP. Un `--help` PASS aislado no acredita que la cadena de scripts use flags compatibles.
- Cuando CPU→GPU→CPU falló con código 2, fue atribuida una incompatibilidad de CLI de `PHYSICAL_CHECK.py`; **tratar esa atribución como diagnóstico de la campaña, no como hardware FAIL**. Registrar stderr y códigos exactos de subprocesos.
- Las políticas de sandbox/antisymlink deben permanecer estrictas. Si un test MCP usa `tempfile.TemporaryDirectory()` en `AppData` bloqueada, ubicar fixtures en raíz temporal permitida con validación de containment; **no eliminar protección `Protected root or link` para hacer verde el test**.
- Prohibir `return` desde `finally` que oculta fallos. Emplear runner reproducible, etapas, timeout real, retención de logs al fallar, clasificación `PASS/FAIL/BLOCKED/NOT_RUN` y códigos terminales fiables.
- La evidencia funcional debe distinguir **mock, servicio real, modelo real, equipo Windows físico y aceptación**. En MCF tres gates semánticos de calidad siguen FAIL aunque CI funcional pase: jamás reducir recall, abstención, precisión o cobertura para producir verde.

### 4. IA local: compatibilidad, aceleración y rendimiento

- Para GTX 1050 Pascal SM 6.1, Vulkan se demostró físicamente mediante dispositivos y asignación explícita de 4/43 capas; `nvidia-smi` detectando GPU o driver reportando «CUDA Version 13.0» **no demuestra CUDA Toolkit ni un binario compatible**. Evaluar compatibilidad de toolchain Pascal antes de compilar, sin introducir CUDA 13 para sm_61.
- Acreditar offload mediante líneas como `layer N assigned to device Vulkan0`, `offloaded 4/43 layers to GPU`, pesos/KV/compute buffers, junto con generación real; **VRAM elevada por sí sola es sólo indicio**. Si regex de un verificador no detecta una variante de logs, investigar trazas, no relajar aceptación sin sustento. Un nivel de logging más alto puede revelar prueba focal, pero controlar PII y tamaño.
- Un `n_ctx_slot = 8192` confirma **configuración**, no consumo correcto de un prompt cercano a 8192. Para probar contexto largo usar `/apply-template`, `/tokenize`, uso real reportado, no truncamiento, coherencia del dato objetivo y recuperación correcta, con repetición.
- Comparar velocidades sólo bajo diseño controlado: mismo modelo SHA, prompt y tokenización, mismas capas/contexto/slots, mismos límites, temperatura y concurrencia; calentamiento y sesiones A/B/A. No inferir ventaja de GPU comparando dos corridas de 4 capas o de modelos distintos.
- Para multiagentes, distinguir **roles lógicos**, inferencias secuenciales/slots simultáneos y auténtica concurrencia; no afirmar múltiples modelos, paralelismo ni beneficio por tener interfaz con agentes.

### 5. Seguridad, memoria y UX

- Servidor local en loopback reduce superficie, pero no implica que CORS abierto sin clave sea seguro. Aplicar token/autoridad por proceso donde corresponda, origen permitido, políticas de navegación, límites de acceso, red y SSRF; cubrir negativas, errores y recuperación.
- Persistencia en SQLite ≠ memoria semántica fiable. MCF requiere propuesta→revisión→aceptación, evidencia literal, revocación, borrado/reinicio y no resurrección por backup gestionado. No portar automatismos de OMEN sin contrato y gate de calidad de MCF.
- En la UI mostrar motor **instalado/verificado**, identidad GPU, capas efectivas, uso RAM/VRAM, contexto configurado/efectivo, tokens/s, error accionable; deshabilitar CUDA ausente sin presentarlo como GPU incompatible. Corregir encoding Unicode de rutas/logs sin manipular nombres reales.
- Auditar UX **desde el binario publicado**: formulario→HTTP→engine→modelo→streaming→persistencia→reapertura→borrado→falla/recuperación; una captura o compile PASS no equivale a flujo E2E.

## Aplicación priorizada a MCF sin cambio de alcance

1. **Preservar HEAD y gates MCF.** Leer `AGENTS.md`, `docs/OPERATIVE_CONTINUITY.md`, `docs/HANDOFF_MAIN.md` y evidencia CI exacta; mantener `main` única y sin modificaciones a código, locks, modelos, umbrales o SQLite en este commit documental.
2. **Añadir a preflight futuro**: prueba del contrato de CLI en cadena (runner→subrunner), políticas de TEMP, ubicación de artefactos fuera de directorio protegido, verificación de assets efectivamente servidos, manifiesto de release y rollback íntegro.
3. **Cerrar P0 semántico**: reproducir separadamente `native_gguf_review_model_quality`, `native_encoder_prospective_quality`, `native_encoder_v3_quality`; resolver causas con oráculos/holdout sin modificar umbrales, sin confundir fallos de harness con calidad de modelo.
4. **Sólo después**, ejecutar pruebas OMEN físicas propias de MCF: CPU 8192 efectivo, GPU Vulkan/CPU A/B/A con contratos reproducibles, streaming, memoria/olvido, UIA, seguridad y UX, manteniendo G0–G7 en 0/8 hasta aceptación formal.

## Control de evidencia y aceptación

**Esta transferencia documental no implementa ni integra código de OMEN en MINI_CHAT_FULL.** No certifica Windows físico para el HEAD MCF; no modifica parámetros de modelo ni registra resultados de pruebas nuevas del repo. El criterio de aceptación de este documento es que el repositorio publique un archivo nuevo dedicado, con commit SHA verificable, sin alterar otras rutas ni cambiar gates. La documentación existente de MCF prevalece ante conflictos.

**Referencias primarias:** [llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md), [documentación GitHub para contenidos](https://docs.github.com/en/rest/repos/contents), [NVIDIA CUDA toolkit](https://docs.nvidia.com/cuda/), [NuGet lockfiles](https://learn.microsoft.com/en-us/nuget/consume-packages/package-references-in-project-files).