# Inventario de arquitectura RC07
Árbol real observado + este documento. No incluye binarios ni modelos. Cada ruta corresponde a fuente versionada; no implica compilación.

| Ruta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `.github/workflows/ci.yml` | YAML | pipeline Windows |
| `.gitignore` | Texto | exclusiones Git |
| `LICENSE` | Texto | licencia MIT propia |
| `README.md` | Markdown | Guía de entrada/construcción |
| `clients/HardwareDoctor/HardwareDoctor.csproj` | XML/MSBuild | configuración .NET |
| `clients/HardwareDoctor/Program.cs` | C# | diagnóstico C# opcional |
| `core/CMakeLists.txt` | CMake | construcción nativa y CTest |
| `core/README.md` | Markdown | Guía de entrada/construcción |
| `core/gguf_header.c` | C | validador de cabecera C |
| `core/gguf_header.h` | C | contrato ABI C |
| `core/header_test.c` | C | prueba de cabecera |
| `core/inspect.cpp` | C++20 | inspector GGUF C++20 |
| `docs/01_MRD.md` | Markdown | Documento SDLC de fase 01 |
| `docs/02_BRD.md` | Markdown | Documento SDLC de fase 02 |
| `docs/03_PRD.md` | Markdown | Documento SDLC de fase 03 |
| `docs/04_FSD.md` | Markdown | Documento SDLC de fase 04 |
| `docs/05_STORIES.md` | Markdown | Documento SDLC de fase 05 |
| `docs/06_UX_UI.md` | Markdown | Documento SDLC de fase 06 |
| `docs/07_SDD.md` | Markdown | Documento SDLC de fase 07 |
| `docs/08_RFC.md` | Markdown | Documento SDLC de fase 08 |
| `docs/09_ADR.md` | Markdown | Documento SDLC de fase 09 |
| `docs/10_API.md` | Markdown | Documento SDLC de fase 10 |
| `docs/11_SECURITY.md` | Markdown | Documento SDLC de fase 11 |
| `docs/12_QA.md` | Markdown | Documento SDLC de fase 12 |
| `docs/13_DEPLOYMENT.md` | Markdown | Documento SDLC de fase 13 |
| `docs/14_RUNBOOKS.md` | Markdown | Documento SDLC de fase 14 |
| `docs/15_CHANGELOG.md` | Markdown | Documento SDLC de fase 15 |
| `docs/16_MANUAL.md` | Markdown | Documento SDLC de fase 16 |
| `docs/ARCHITECTURE_INVENTORY.md` | Markdown | inventario por ruta y lenguaje |
| `docs/REUSE_ENGINEERING.md` | Markdown | patrones de ingeniería reutilizados |
| `docs/SDLC_SOURCES_RC03.md` | Markdown | fuentes públicas RC03 |
| `docs/SOURCES.md` | Markdown | fuentes originales |
| `docs/TRACEABILITY.md` | Markdown | matriz requisito/historia/prueba/gate |
| `docs/openapi.yaml` | YAML | contrato HTTP upstream |
| `docs/requirements.json` | JSON | 19 requisitos trazables |
| `frontend/app.js` | JavaScript | interacción, historial y control de turnos |
| `frontend/index.html` | HTML | estructura de interfaz |
| `frontend/stream.js` | JavaScript | sincronización de terminal y retorno IPC |
| `frontend/style.css` | CSS | design system y layout |
| `scripts/build_engine.ps1` | PowerShell | build llama.cpp CPU/Pascal con revisión |
| `scripts/build_windows.ps1` | PowerShell | build y staging EXE |
| `scripts/inspect_hardware.ps1` | PowerShell | inventario pasivo NVIDIA/CPU/RAM |
| `src-tauri/Cargo.toml` | TOML | dependencias Rust y perfil release |
| `src-tauri/build.rs` | Rust | recursos de compilación Tauri |
| `src-tauri/capabilities/default.json` | JSON | capacidades IPC sin shell |
| `src-tauri/icons/icon.ico` | ICO | icono Windows |
| `src-tauri/src/engine.rs` | Rust | supervisor, admisión, presupuesto y streaming HTTP |
| `src-tauri/src/gguf.rs` | Rust | lector acotado de metadatos GGUF |
| `src-tauri/src/main.rs` | Rust | IPC, mutex, ciclo de vida y configuración inicial |
| `src-tauri/src/resources.rs` | Rust | lectura Win32 de RAM |
| `src-tauri/src/storage.rs` | Rust | SQLite historial |
| `src-tauri/tauri.conf.json` | JSON | ventana, frontend, CSP, bundle |
| `tests/test_capacity.py` | Python | unitarias estimador |
| `tests/test_runtime_inventory.py` | Python | unitarias inventario runtime |
| `tests/test_stream.cjs` | JavaScript QA | cinco casos de orden IPC |
| `tests/test_tools.py` | Python | unitarias herramientas GGUF |
| `tools/benchmark.py` | Python | benchmark TTFT y uso |
| `tools/capacity.py` | Python | estimación memoria F16 CPU |
| `tools/check_model.py` | Python | cabecera y SHA GGUF |
| `tools/check_sdlc.py` | Python | verificador estructural SDLC |
| `tools/probe_contract.py` | Python | prueba contrato HTTP local |
| `tools/verify_runtime.py` | Python | inventario PE/SHA |

| `docs/RC04_ENGINEERING.md` | Markdown | Revisión fuentes, decisiones y evidencias RC04 |
| `src-tauri/src/process.rs` | Rust | Job Object en creación y control árbol |
| `src-tauri/src/runtime_integrity.rs` | Rust | Verificación obligatoria SHA/PE del runtime |
| `src-tauri/src/instance.rs` | Rust | Lock de instancia por datos |
| `scripts/inspect_pascal.ps1` | PowerShell | Comprobar objetos CUDA sm_61 estáticos |
| `tools/stage_runtime.py` | Python | Staging nuevo desde referencia revisada |
| `tests/test_stage_runtime.py` | Python | Pruebas de staging e integridad |

| `src-tauri/src/operations.rs` | Rust | Cancelación con identidad por operación y RAII |
| `src-tauri/src/memory_planner.rs` | Rust | Estimación informativa CPU F16 |
| `frontend/renderer.js` | JS | Markdown inerte y exportación textual |
| `tests/test_renderer.cjs` | JS | Pruebas renderer |
| `tools/package_release.py` | Python | ZIP candidato de inputs revisados |
| `tests/test_package_release.py` | Python | Pruebas de paquete |
| `tests/test_benchmark_metrics.py` | Python | Pruebas de métricas y terminal |
| `rust-toolchain.toml` | TOML | Rust fijado según runner RC04 |
| `docs/RC05_ENGINEERING.md` | Markdown | Evidencia y backlog restante |

| `config/lab_model.lock.json` | JSON | Identidad y licencia de un GGUF oficial para CI LAB, nunca distribuido |
| `config/runtime.lock.json` | JSON | Asset oficial CPU y atestación fijados |
| `tools/receive_runtime.py` | Python | Recepción del ZIP CPU fijado |
| `tests/test_receive_runtime.py` | Python | Pruebas de recepción |
| `scripts/acquire_runtime.ps1` | PowerShell | Recepción explícita y atestación upstream |
| `src-tauri/src/context.rs` | Rust | Presupuesto contextual comprobado |
| `src-tauri/src/sampling.rs` | Rust | Parámetros opcionales validados |
| `src-tauri/src/gpu_probe.rs` | Rust | NVML nativo pasivo System32 |
| `tests/e2e/desktop_smoke.py` | Python | WebDriver nativo de LAB sin modelo |
| `scripts/resolve_webview_driver.ps1` | PowerShell | Resuelve y valida firma/versión EdgeDriver para WebView2 del LAB CI |
| `scripts/run_e2e.ps1` | PowerShell | Lanzador de campaña aislada |
| `frontend/conversation.js` | JavaScript | Ramificación no destructiva |
| `tests/test_conversation.cjs` | JavaScript | Pruebas de ramas |
| `tools/verify_candidate.py` | Python | Verificador independiente de inventario ZIP |
| `tools/smoke_runtime.py` | Python | Smoke CLI de runtime auténtico previamente atestado |
| `docs/RC06_ENGINEERING.md` | Markdown | Incremento RC06, fuentes y evidencia |

| `src-tauri/Cargo.lock` | TOML | lock auténtico RC05 |
| `.gitattributes` | Texto | preservación binaria del lock |
| `.github/workflows/quality.yml` | YAML | auditoría y SBOM |
| `deny.toml` | TOML | política dependencias |
| `docs/RC07_ENGINEERING.md` | Markdown | evidencias RC07 |

| `src-tauri/src/listener.rs` | Rust | comprobar propiedad del listener local |
| `tools/install_candidate.py` | Python | staging no destructivo |
| `scripts/install_candidate.ps1` | PowerShell | entrada explícita de staging |

| `AGENTS.md` | Markdown | reglas de ingeniería |
| `docs/DIRECTOR_MASTER_PROMPT.md` | Markdown | mandato director |
| `docs/HANDOFF_MAIN.md` | Markdown | evidencia y backlog |
| `.github/pull_request_template.md` | Markdown | plantilla de revisión |

| `docs/THIRD_PARTY_NOTICES.md` | Markdown | avisos de dependencias |
| `tests/test_probe_contract.py` | Python | contratos de inferencia |
| `tests/test_webdriver_response.py` | Python | respuestas WebDriver |
| `docs/history/sqlite-repair-lab.yml.txt` | Texto YAML | workflow de reparación histórico, no activo |

## Layout operativo objetivo
```text
dist/mini-chat-full.exe
dist/runtime/cpu/llama-server.exe + DLL + runtime-manifest.json
dist/runtime/gpu/llama-server.exe + DLL + runtime-manifest.json (opcional)
dist/runtime/trusted/cpu.json y gpu.json según perfiles
carpeta GGUF externa elegida por usuario
app-local-data/history.sqlite3 (fuera de Git)
```
Rust/Tauri/WebView2 y un motor C/C++ son el runtime principal; SQLite embebido. C#/Python/CMake/PowerShell/Node QA no residentes. Core/upstream separado, dependencias y licencias exactas por fijar. La compacidad se mide incluyendo árbol de procesos, no solo EXE.

## Inventario exacto del árbol auditado
Commit 54ba123e2b818c205f668df6ecbe26baca711f6d059487414ff9618141c10ee1. 108 archivos versionados; clasificación por extensión:

| Extensión | Archivos |
|---|---:|
| (sin extensión) | 1 |
| c | 2 |
| cjs | 3 |
| cpp | 1 |
| cs | 1 |
| csproj | 1 |
| css | 1 |
| gitattributes | 1 |
| gitignore | 1 |
| h | 1 |
| html | 1 |
| ico | 1 |
| js | 4 |
| json | 4 |
| lock | 1 |
| md | 32 |
| ps1 | 7 |
| py | 22 |
| rs | 15 |
| toml | 3 |
| txt | 2 |
| yaml | 1 |
| yml | 2 |

### Árbol completo (rutas, no carpetas generadas)
```text
.gitattributes
.github/pull_request_template.md
.github/workflows/ci.yml
.github/workflows/quality.yml
.gitignore
AGENTS.md
LICENSE
README.md
clients/HardwareDoctor/HardwareDoctor.csproj
clients/HardwareDoctor/Program.cs
config/lab_model.lock.json
config/runtime.lock.json
core/CMakeLists.txt
core/README.md
core/gguf_header.c
core/gguf_header.h
core/header_test.c
core/inspect.cpp
deny.toml
docs/01_MRD.md
docs/02_BRD.md
docs/03_PRD.md
docs/04_FSD.md
docs/05_STORIES.md
docs/06_UX_UI.md
docs/07_SDD.md
docs/08_RFC.md
docs/09_ADR.md
docs/10_API.md
docs/11_SECURITY.md
docs/12_QA.md
docs/13_DEPLOYMENT.md
docs/14_RUNBOOKS.md
docs/15_CHANGELOG.md
docs/16_MANUAL.md
docs/ARCHITECTURE_INVENTORY.md
docs/DIRECTOR_MASTER_PROMPT.md
docs/HANDOFF_MAIN.md
docs/RC04_ENGINEERING.md
docs/RC05_ENGINEERING.md
docs/RC06_ENGINEERING.md
docs/RC07_ENGINEERING.md
docs/REUSE_ENGINEERING.md
docs/SDLC_SOURCES_RC03.md
docs/SOURCES.md
docs/THIRD_PARTY_NOTICES.md
docs/TRACEABILITY.md
docs/history/sqlite-repair-lab.yml.txt
docs/openapi.yaml
docs/requirements.json
frontend/app.js
frontend/conversation.js
frontend/index.html
frontend/renderer.js
frontend/stream.js
frontend/style.css
rust-toolchain.toml
scripts/acquire_runtime.ps1
scripts/build_engine.ps1
scripts/build_windows.ps1
scripts/inspect_hardware.ps1
scripts/inspect_pascal.ps1
scripts/install_candidate.ps1
scripts/resolve_webview_driver.ps1
scripts/run_e2e.ps1
src-tauri/Cargo.lock
src-tauri/Cargo.toml
src-tauri/build.rs
src-tauri/capabilities/default.json
src-tauri/icons/icon.ico
src-tauri/src/context.rs
src-tauri/src/engine.rs
src-tauri/src/gguf.rs
src-tauri/src/gpu_probe.rs
src-tauri/src/instance.rs
src-tauri/src/listener.rs
src-tauri/src/main.rs
src-tauri/src/memory_planner.rs
src-tauri/src/operations.rs
src-tauri/src/process.rs
src-tauri/src/resources.rs
src-tauri/src/runtime_integrity.rs
src-tauri/src/sampling.rs
src-tauri/src/storage.rs
src-tauri/tauri.conf.json
tests/e2e/desktop_smoke.py
tests/test_benchmark_metrics.py
tests/test_capacity.py
tests/test_conversation.cjs
tests/test_package_release.py
tests/test_probe_contract.py
tests/test_receive_runtime.py
tests/test_renderer.cjs
tests/test_runtime_inventory.py
tests/test_stage_runtime.py
tests/test_stream.cjs
tests/test_tools.py
tests/test_webdriver_response.py
tools/benchmark.py
tools/capacity.py
tools/check_model.py
tools/check_sdlc.py
tools/install_candidate.py
tools/package_release.py
tools/probe_contract.py
tools/receive_runtime.py
tools/smoke_runtime.py
tools/stage_runtime.py
tools/verify_candidate.py
tools/verify_runtime.py
```
Los archivos modificados por la actualización SDLC no alteran el conjunto de rutas. runtime/, dist/, core/upstream/, target/ y datos de aplicación son artefactos locales o generados, no fuente presente en Git. No publicar pesos ni historial.
