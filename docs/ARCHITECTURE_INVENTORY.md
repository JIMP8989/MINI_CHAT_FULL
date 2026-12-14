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

| `config/runtime.lock.json` | JSON | Asset oficial CPU y atestación fijados |
| `tools/receive_runtime.py` | Python | Recepción del ZIP CPU fijado |
| `tests/test_receive_runtime.py` | Python | Pruebas de recepción |
| `scripts/acquire_runtime.ps1` | PowerShell | Recepción explícita y atestación upstream |
| `src-tauri/src/context.rs` | Rust | Presupuesto contextual comprobado |
| `src-tauri/src/sampling.rs` | Rust | Parámetros opcionales validados |
| `src-tauri/src/gpu_probe.rs` | Rust | NVML nativo pasivo System32 |
| `tests/e2e/desktop_smoke.py` | Python | WebDriver nativo de LAB sin modelo |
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
| `.github/workflows/merged-branch-cleanup-once.yml` | YAML | limpieza puntual de ramas integradas |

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
