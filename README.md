# MINI CHAT FULL
Aplicación de escritorio independiente de NEXUSAGENT. Windows 11 x64, HP OMEN i7-7700HQ / RAM 16 GB / GTX 1050 4 GB. Motor único llama.cpp; GGUF seleccionable; 8192 tokens de contexto mínimo por sesión de inferencia. MIT. Sin cuenta, servicios remotos, Electron ni Node.js en ejecución.

**Estado:** candidato de ingeniería 0.1.0; no compilado ni certificado todavía. No incluye pesos ni ejecutables de terceros. No confundir configuración 8192 con una prueba física de capacidad o calidad.

## Inicio desde código
1. Instalar deliberadamente Rust estable MSVC, Visual Studio Build Tools (C++), WebView2 y Git; Python/CMake/.NET solo para herramientas opcionales. No hay instalador silencioso.
2. Obtener una release oficial de llama.cpp compatible con CPU x64; comprobar procedencia, SHA/atestación cuando exista y guardar TODO su directorio de ejecución (DLL incluidas) en runtime/cpu. Para CUDA usar build CUDA 12.x compatible con sm_61, en runtime/gpu; Vulkan es candidato experimental. Nunca copiar solo el EXE si requiere DLL.
3. Desde PowerShell en la raíz: ./scripts/build_windows.ps1. Ejecutar dist/mini-chat-full.exe. En Modelos escribir carpeta GGUF local y pulsar Explorar; seleccionar archivo y perfil CPU o GPU. No se descarga nada automáticamente.
4. Ver contexto confirmado antes de enviar. Una sola generación y un solo modelo; si se cancela una generación, recargar el modelo. Los modelos deben ser de procedencia y licencia conocidas.

## Organización
src-tauri: núcleo Rust/Tauri e IPC. frontend: HTML/CSS/JS estáticos. core: utilidades C/C++ y compilación reproducible del motor upstream. clients/HardwareDoctor: diagnóstico C# independiente. tools: validación/benchmark Python. scripts: build Windows. docs: 16 familias SDLC y trazabilidad. tests: pruebas. runtime y dist: excluidos de Git. Datos del usuario: app-local-data de Tauri, SQLite.
## Límites
8K es ventana total: plantilla+historial+entrada+salida. No hay RAG, agentes, shell, MCP, descarga de modelos ni multiusuario. No se garantiza que cualquier GGUF quepa. CPU primero; GPU requiere prueba. No se incluyen tiempos de rendimiento inventados. Consultar docs/12_QA.md y docs/15_CHANGELOG.md.

## Preflight RC02
Modelos sin contexto nativo verificable o inferior al solicitado se rechazan. Inspección de metadatos no equivale a integridad tensorial. Antes de iniciar, revisar runtime con `python tools/verify_runtime.py runtime/cpu --reference REFERENCIA_CONFIABLE.json`; la referencia debe provenir de un inventario independiente confiable. No es aún enforcement dentro de la app. `tools/probe_contract.py` prueba un servidor local de laboratorio iniciado voluntariamente. No ejecuta ni instala nada. Véase docs/REUSE_ENGINEERING.md.

Diagnóstico: botón Actualizar memoria en Modelos; PowerShell `./scripts/inspect_hardware.ps1` para inventario pasivo NVIDIA (VRAM desconocida si no puede medirse). `python tools/capacity.py --help` para estimación CPU de atención densa; no es autorización de carga ni auto-offload.

## RC03 — desarrollo y SDLC
16 documentos ampliados, registro de 19 requisitos y 22 escenarios QA; ver docs/ARCHITECTURE_INVENTORY.md, docs/TRACEABILITY.md y docs/SDLC_SOURCES_RC03.md. UI incorpora búsqueda de títulos recientes, tema persistente, progreso contextual y reintento; cierre exige Done y retorno IPC. Ejecutar node --test tests/test_stream.cjs y python tools/check_sdlc.py. No se afirma que hayan pasado hasta ejecución. Código candidato en PR draft; sin release ni binario validado.

Evidencia RC03: cinco pruebas Node del módulo stream.js PASS en Linux aislado con blobs coincidentes; revisión estructural de 62 archivos y trazabilidad sin omisiones. CI 49199641996 FAIL en checkout, no compilación. Detalles en docs/12_QA.md. Gates abiertos.

## RC04 — requisitos de arranque actualizados
**No ejecutar runtime sin referencia aprobada.** Rust ≥1.89, runtime x64 y manifiesto exacto. Preparar carpeta nueva con `python tools/stage_runtime.py CARPETA_EXTRAIDA REFERENCIA_REVISADA.json runtime/cpu` (o `runtime/gpu`). El manifiesto no autentica al proveedor; verificar procedencia y licencias por separado. La aplicación rechaza paquetes sin referencia o modificados. `scripts/inspect_pascal.ps1 -Directory runtime/gpu` inspecciona objetos sm_61 sin cargar GGUF. Historial schema v1 conservado, WAL FULL; reintentar guardado si fallo. Consultar docs/RC04_ENGINEERING.md y QA. Un único proceso de app por carpeta de datos. No distribuir como release aceptada hasta gates.

## RC05
Historial paginado, búsqueda local, backup SQLite, duplicar conversación, copiar Markdown, renderer inerte, cancelación por operación y estimación CPU/F16. `scripts/build_windows.ps1 -OutputZip RUTA_NUEVA.zip` exige Cargo.lock y runtime/cpu revisado; `-IncludeGpu` opcional. `-AllowUnpinnedCandidate` solo laboratorio. Se fija Rust 1.100.1 observado en RC04; no se afirma lock versionado ni paquete funcional sin motor real. Véase docs/RC05_ENGINEERING.md.

## RC06
RC05 CI completo PASS, 70 casos activos. Runtime CPU candidato fijado en config/runtime.lock.json; `scripts/acquire_runtime.ps1 -OutputDirectory RUTA_NUEVA` obtiene sólo asset oficial fijado, exige atestación y prepara runtime/cpu y runtime/trusted/cpu.json. CI intenta producir ZIP candidato tras CLI smoke y auditoría independiente. No copiar manifest local como evidencia de autenticidad. Recuperación de backups importa nuevas copias, rama último turno, editar en rama, ajustes explícitos, muestreo y NVML pasivo. Smoke E2E exige LAB aislado y Edge Driver compatible. Ver docs/RC06_ENGINEERING.md; ningún gate aceptado.

## RC07
Cargo.lock auténtico versionado y obligatorio. RC06 91 pruebas activas PASS y adquisición/CLI CPU auténtico PASS; empaquetado falló por tipo de archivo. RC07 preserva inventario revisado y añade auditoría dependencias/SBOM y E2E opcional con GGUF explícito. Ver docs/RC07_ENGINEERING.md. No producto comercial certificado.

## Línea canónica de desarrollo: main
RC07 consolidado por orden del propietario. **NO-GO comercial**: consulte [Handoff](docs/HANDOFF_MAIN.md), [dirección del proyecto](docs/DIRECTOR_MASTER_PROMPT.md) y [reglas de ingeniería](AGENTS.md). Último RC07 previo a consolidación: 98 tests activos PASS; paquete CPU auténtico PASS; WebDriver FAIL y auditoría dependencias FAIL. No usar datos reales hasta resolver el advisory SQLite y verificar revisión corregida.

## Política definitiva del propietario: sólo main
PR #2 y avances posteriores integrados en main. No crear ramas adicionales. Commits pequeños, no forzados, CI y preservación de historial. Los gates y NO-GO comercial siguen vigentes. Ver HANDOFF_MAIN.md.

## Estado de dirección — 13/12/2026
Rama única main. 16 documentos SDLC actualizados; inventario docs/ARCHITECTURE_INVENTORY.md; avance y ruta docs/TRACEABILITY.md; evidencias docs/HANDOFF_MAIN.md. Madurez provisional 66.13%; 0/8 gates. E2E anterior falla DevToolsActivePort. Sin release comercial.
