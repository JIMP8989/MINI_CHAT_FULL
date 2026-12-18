# Inventario canónico — arquitectura, carpetas, archivos y software

## FUSION-002 · Decisiones de integración

| Procedencia | Decisión aplicada | Límite |
|---|---|---|
| MINI CHAT FULL | Conservar Tauri, SQLite, FTS5, ManagedChild, control de cancelación y RRF | Un único supervisor y modelos de fuentes sucesivos |
| NEBULA-OMEN, research_evidence.py | Adaptar selección extractiva acotada y trazabilidad | Sin navegación ni segundo frontend |
| NEXUSAGENT R6, approved_retrieval.py y physical_e2e.py | Adaptar identificación del contenido aprobado y conservar evidencias parciales | Sin importar bases ni campañas |
| OMEN AI PACK, KcppAgent/Agent.cs | Mantener los documentos como datos no confiables y exigir revisión visible | Sin comandos del modelo ni SDK residente |

Implementación propia. Sin incorporar archivos de los donantes, sin validación integral de sus dependencias y sin permiso de retiro.

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

Módulos nuevos `src-tauri/src/memory_formal.rs`, `memory_hybrid.rs`, `memory_v6.sql`, `tools/memory_neural_contract.py`, `tools/memory_neurosymbolic_campaign.py`. IPC explícito `memory_formal_assess`. Los modelos nuevos son sondas diagnósticas, no parte del runtime distribuido.


## MCF-KCP-006
| Ruta | Lenguaje | Función |
|---|---|---|
| src-tauri/src/stream_contract.rs | Rust | Máquina de estados del protocolo SSE fijado |
| src-tauri/src/engine.rs, main.rs | Rust | MIME, adaptador IPC y reserva GGUF RAII |
| src-tauri/src/storage.rs | Rust/SQL | Validación tablas/filas y título autoritativo |
| tools/probe_contract.py | Python | Verificador LAB real estricto |
| tests/fixtures/stream_contract.json | JSON | Corpus compartido de 30 secuencias sintéticas |
| tools/certification/audit_upstream.py | Python | Recepción y copia segura opt-in de 400 archivos |
| tests/test_probe_contract.py, test_upstream_intake.py, e2e/desktop_smoke.py | Python | Regresión adversarial y nuevo check nativo renombrado |

## MCF-KCP-005
| Ruta | Lenguaje | Función |
|---|---|---|
| src-tauri/src/gguf.rs | Rust | Admisión de identidad unitaria y tipo declarado |
| src-tauri/src/engine.rs, main.rs | Rust | Lectura SHA-256 observada y etapa IPC |
| frontend/app.js, stream.js | JavaScript | Estado de carga correlacionado y catálogo de incompatibles |
| tools/check_model.py | Python | Admisión estructural LAB equivalente |
| config/upstream_intake.lock.json | JSON | Identidad y política de recepción 33 repositorios |
| tools/certification/audit_upstream.py | Python | Verificador de ZIP completo offline, solo lectura |
| tests/test_upstream_intake.py | Python | Fixtures hostiles de recepción |
| tests/test_tools.py, test_stream.cjs, test_ux_simulation.cjs | Python/JS | Admisión, protocolo y estados |
| tests/e2e/desktop_smoke.py, tools/certification/desktop.py | Python/JS | Consumidores del nuevo Channel y checks nativos |

## MCF-KCP-004 — incremento de integración

| Archivo | Responsabilidad |
|---|---|
| tools/certification/offload_evidence.py | Parser compartido y reconciliación acotada log/telemetría |
| tools/certification/vendor/lemonade/benchmark_regression.py | Funciones puras originales Apache-2.0 |
| tools/certification/vendor/koboldcpp/gguf_adversarial.py | Fixture original MIT GGUF hostil |
| tools/certification/review_runtime.py | Adaptador y verificación contextual |
| tests/test_upstream_review.py, tests/test_tools.py | Contratos de regresión y admisión sintética |

Regresión local del incremento MCF-KCP-004: 168 Python ejecutadas (165 PASS, 3 SKIP dependientes de Windows), 83 JS PASS; SDLC 16 familias / 19 requisitos PASS. Sin Windows/CUDA físico ni CI del nuevo commit acreditados todavía. Madurez 71.77%, gates 0/8, NO-GO.

**Corte 14/12/2026.** Árbol Git exacto de entrada: 56148f605a88aac99ef80658e3b266b584ff0523f20e9c98407b8f6e090c3661. 134 archivos y 19 directorios versionados; Megacampaña R3 incorpora un ejecutor de observación local. Cada ruta tiene descripción; no se confunden con artefactos generados.
## 1. Capas y herramientas
| Capa | Software/lenguaje | Uso |
|---|---|---|
| UI | WebView2, Tauri v2, HTML/CSS/JavaScript | residente, OBSIDIAN PREMIUM |
| Núcleo | Rust 1.100.1/Tokio, serde, reqwest | IPC, estados, lifecycle, HTTP local |
| IA local | llama.cpp b13171 C/C++, GGUF, CPU AVX2 y CUDA12 SM61 | único motor residente cuando se carga |
| Datos | SQLite bundled/rusqlite 0.41.0 | archivo local v1 |
| Ingeniería | Python, PowerShell, CMake, C/C++20, C#/.NET, Node | build, QA, diagnóstico y certificación, no residentes |
| Config | TOML, JSON, YAML y Git locks | versiones, políticas y evidencia |
| SDLC | Markdown, OpenAPI YAML y registro JSON | 16 familias más evidencia técnica |

## 2. Estructura real de carpetas
| Carpeta raíz | Archivos versionados | Responsabilidad |
|---|---:|---|
| (raíz) | 7 | README, AGENTS, licencia, locks/políticas e higiene Git |
| .github | 3 | automatización Windows y auditoría |
| clients | 2 | doctor C# auxiliar |
| config | 4 | locks y request física |
| core | 6 | herramienta C/C++ y CMake |
| docs | 32 | 16 familias y soporte/trazabilidad |
| frontend | 6 | UI y módulos JS |
| scripts | 14 | PowerShell, certificación |
| src-tauri | 20 | Rust, recursos y configuración desktop |
| tests | 18 | unitarias, contratos, E2E y simulación |
| tools | 22 | Python de ingeniería y certificación |

Subdirectorios relevantes: .github/workflows, clients/HardwareDoctor, docs/history, scripts/certification, src-tauri/src, src-tauri/capabilities, src-tauri/icons, tests/e2e y tools/certification.

## 3. Inventario por lenguaje/formato
| Lenguaje/formato (incluye QA) | Archivos |
|---|---:|
| C | 3 |
| C# | 1 |
| C++20 | 1 |
| CMake | 1 |
| CSS | 1 |
| HTML | 1 |
| ICO | 1 |
| JSON | 7 |
| JavaScript (incluye CommonJS QA) | 8 |
| Markdown | 33 |
| PowerShell | 14 |
| Python (incluye QA) | 36 |
| Rust | 15 |
| TOML | 4 |
| Texto | 3 |
| Texto YAML | 1 |
| XML/MSBuild | 1 |
| YAML | 3 |

## 4. Descripción archivo por archivo (134/134)

### (raíz)
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `.gitattributes` | Texto | preservación binaria del lock |
| `.gitignore` | Texto | exclusiones Git |
| `AGENTS.md` | Markdown | reglas de ingeniería |
| `LICENSE` | Texto | licencia MIT propia |
| `README.md` | Markdown | Guía de entrada/construcción |
| `deny.toml` | TOML | política dependencias |
| `rust-toolchain.toml` | TOML | Rust fijado según runner RC04 |

### .github
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `.github/pull_request_template.md` | Markdown | plantilla de revisión |
| `.github/workflows/ci.yml` | YAML | pipeline Windows |
| `.github/workflows/quality.yml` | YAML | auditoría y SBOM |

### clients
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `clients/HardwareDoctor/HardwareDoctor.csproj` | XML/MSBuild | configuración .NET |
| `clients/HardwareDoctor/Program.cs` | C# | diagnóstico C# opcional |

### config
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `config/certification.request.example.json` | JSON | Plantilla de solicitud física: rutas y hashes independientes, nunca credenciales |
| `config/lab_model.lock.json` | JSON | Identidad y licencia de un GGUF oficial para CI LAB, nunca distribuido |
| `config/lab_model_b.lock.json` | JSON | Segundo GGUF A/B auténtico fijado para CI y LAB |
| `config/runtime.lock.json` | JSON | Asset oficial CPU y atestación fijados |

### core
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `core/CMakeLists.txt` | CMake | construcción nativa y CTest |
| `core/README.md` | Markdown | Guía de entrada/construcción |
| `core/gguf_header.c` | C | validador de cabecera C |
| `core/gguf_header.h` | C | contrato ABI C |
| `core/header_test.c` | C | prueba de cabecera |
| `core/inspect.cpp` | C++20 | inspector GGUF C++20 |

### docs
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `docs/01_MRD.md` | Markdown | Oportunidad, segmento, alternativas/piloto |
| `docs/02_BRD.md` | Markdown | Reglas económicas, RACI y gobernanza |
| `docs/03_PRD.md` | Markdown | Requisitos R01–R19 y NFR |
| `docs/04_FSD.md` | Markdown | Flujos, estados y casos borde |
| `docs/05_STORIES.md` | Markdown | Historias US01–US22 y aceptación |
| `docs/06_UX_UI.md` | Markdown | OBSIDIAN PREMIUM y accesibilidad |
| `docs/07_SDD.md` | Markdown | Arquitectura, datos y stack |
| `docs/08_RFC.md` | Markdown | Propuestas y decisiones pendientes |
| `docs/09_ADR.md` | Markdown | Decisiones arquitectónicas y sucesiones |
| `docs/10_API.md` | Markdown | 22 IPC, eventos y HTTP upstream |
| `docs/11_SECURITY.md` | Markdown | Modelo de amenazas, límites y política |
| `docs/12_QA.md` | Markdown | Casos T01–T22 y evidencia nativa |
| `docs/13_DEPLOYMENT.md` | Markdown | Build, CI, entornos y distribución |
| `docs/14_RUNBOOKS.md` | Markdown | Incidentes, mitigación y recuperación |
| `docs/15_CHANGELOG.md` | Markdown | Historial de cambios y cortes no comerciales |
| `docs/16_MANUAL.md` | Markdown | Operación usuario y administrador LAB |
| `docs/ARCHITECTURE_INVENTORY.md` | Markdown | inventario por ruta y lenguaje |
| `docs/CERTIFICATION_PHYSICAL.md` | Markdown | Protocolo ya implementado para certificación Windows física, recibos y gates |
| `docs/DIRECTOR_MASTER_PROMPT.md` | Markdown | mandato director |
| `docs/HANDOFF_MAIN.md` | Markdown | Traspaso vigente y evidencia histórica |
| `docs/RC04_ENGINEERING.md` | Markdown | Revisión fuentes, decisiones y evidencias RC04 |
| `docs/RC05_ENGINEERING.md` | Markdown | Evidencia y backlog restante |
| `docs/RC06_ENGINEERING.md` | Markdown | Incremento RC06, fuentes y evidencia |
| `docs/RC07_ENGINEERING.md` | Markdown | evidencias RC07 |
| `docs/REUSE_ENGINEERING.md` | Markdown | Opciones y decisiones de reutilización tecnológica |
| `docs/SDLC_SOURCES_RC03.md` | Markdown | fuentes públicas RC03 |
| `docs/SOURCES.md` | Markdown | fuentes originales |
| `docs/THIRD_PARTY_NOTICES.md` | Markdown | avisos de dependencias |
| `docs/TRACEABILITY.md` | Markdown | Matriz requisito/grado/evidencia, gate y WBS de cierre |
| `docs/history/sqlite-repair-lab.yml.txt` | Texto YAML | workflow de reparación histórico, no activo |
| `docs/openapi.yaml` | YAML | OpenAPI 3.1 subconjunto upstream llama-server, no IPC |
| `docs/requirements.json` | JSON | Registro 19 requisitos, historias/test/gate y corte ponderado |

### frontend
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `frontend/app.js` | JavaScript | Coordinación UI/IPC, modelo, historial, guardado y cancelación correlacionada |
| `frontend/conversation.js` | JavaScript | Estado, etiquetas, validación informativa y ramas no destructivas |
| `frontend/index.html` | HTML | Estructura semántica OBSIDIAN PREMIUM |
| `frontend/renderer.js` | JavaScript | Markdown inerte, código, tablas y exportación textual |
| `frontend/stream.js` | JavaScript | Validación orden/payload Channel, terminal+IPC, batching visual |
| `frontend/style.css` | CSS | Tokens de tema, reflow, foco y layout |

### scripts
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `scripts/acquire_runtime.ps1` | PowerShell | Recepción explícita y atestación upstream |
| `scripts/build_engine.ps1` | PowerShell | build llama.cpp CPU/Pascal con revisión |
| `scripts/build_windows.ps1` | PowerShell | Build Rust locked y empaquetado ZIP candidato |
| `scripts/certification/00_PREFLIGHT.ps1` | PowerShell | Entrada explícita de preflight e inicialización de run LAB |
| `scripts/certification/01_BUILD_CUDA_PASCAL.ps1` | PowerShell | Build opcional 61-real y entrada de revisión estática |
| `scripts/certification/04_TEST_RECOVERY.ps1` | PowerShell | Fase recuperación y ciclo de procesos propios LAB |
| `scripts/certification/05_TEST_OFFLINE.ps1` | PowerShell | Fase operación desconectada sin cambiar red |
| `scripts/certification/06_TEST_ROLLBACK.ps1` | PowerShell | Fase rollback no destructivo de candidatos LAB |
| `scripts/certification/MCF_BACKEND_MASTER.ps1` | PowerShell | Único orquestador de campaña Plan/CI/PhysicalCPU/PhysicalFull |
| `scripts/inspect_hardware.ps1` | PowerShell | inventario pasivo NVIDIA/CPU/RAM |
| `scripts/inspect_pascal.ps1` | PowerShell | Comprobar objetos CUDA sm_61 estáticos |
| `scripts/install_candidate.ps1` | PowerShell | entrada explícita de staging |
| `scripts/resolve_webview_driver.ps1` | PowerShell | Resuelve y valida firma/versión EdgeDriver para WebView2 del LAB CI |
| `scripts/run_e2e.ps1` | PowerShell | Lanzador de campaña aislada |

### src-tauri
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `src-tauri/Cargo.lock` | TOML | lock auténtico RC05 |
| `src-tauri/Cargo.toml` | TOML | dependencias Rust y perfil release |
| `src-tauri/build.rs` | Rust | recursos de compilación Tauri |
| `src-tauri/capabilities/default.json` | JSON | capacidades IPC sin shell |
| `src-tauri/icons/icon.ico` | ICO | icono Windows |
| `src-tauri/src/context.rs` | Rust | Presupuesto contextual comprobado |
| `src-tauri/src/engine.rs` | Rust | supervisor, admisión, presupuesto y streaming HTTP |
| `src-tauri/src/gguf.rs` | Rust | Metadata GGUF y auditor tensorial acotado |
| `src-tauri/src/gpu_probe.rs` | Rust | NVML nativo pasivo System32 |
| `src-tauri/src/instance.rs` | Rust | Lock de instancia por datos |
| `src-tauri/src/listener.rs` | Rust | comprobar propiedad del listener local |
| `src-tauri/src/main.rs` | Rust | Registro 22 comandos IPC, mutex, lifecycle, init DB |
| `src-tauri/src/memory_planner.rs` | Rust | Estimación F16 CPU/híbrida, recursos observados y límites |
| `src-tauri/src/operations.rs` | Rust | Cancelación con identidad por operación y RAII |
| `src-tauri/src/process.rs` | Rust | Job Object en creación y control árbol |
| `src-tauri/src/resources.rs` | Rust | lectura Win32 de RAM |
| `src-tauri/src/runtime_integrity.rs` | Rust | Verificación obligatoria SHA/PE del runtime |
| `src-tauri/src/sampling.rs` | Rust | Parámetros opcionales validados |
| `src-tauri/src/storage.rs` | Rust | SQLite chats y catálogo, validación transaccional, backups/import/export |
| `src-tauri/tauri.conf.json` | JSON | ventana, frontend, CSP, bundle |

### tests
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `tests/e2e/desktop_smoke.py` | Python QA | E2E WebView2 nativo sin modelo y con GGUF, A/B/A, zoom, backup y reinicio |
| `tests/test_benchmark_metrics.py` | Python | Pruebas de métricas y terminal |
| `tests/test_capacity.py` | Python | unitarias estimador |
| `tests/test_certification.py` | Python QA | Prueba contratos, recibos, criterios y falta de evidencia física |
| `tests/test_conversation.cjs` | JavaScript | Pruebas de ramas |
| `tests/test_ipc_contract.py` | Python QA | Paridad estática 22 comandos Rust, documentación y llamadas JS |
| `tests/test_package_release.py` | Python | Pruebas de paquete |
| `tests/test_probe_contract.py` | Python | contratos de inferencia |
| `tests/test_receive_runtime.py` | Python | Pruebas de recepción |
| `tests/test_renderer.cjs` | JS | Pruebas renderer |
| `tests/test_runtime_inventory.py` | Python | unitarias inventario runtime |
| `tests/test_stage_runtime.py` | Python | Pruebas de staging e integridad |
| `tests/test_stream.cjs` | JavaScript QA | Recepción, terminal/retorno, orden, payload y batching |
| `tests/test_tools.py` | Python | unitarias herramientas GGUF |
| `tests/test_ux_simulation.cjs` | JavaScript QA | Harness DOM/IPC reducido, casos negativos de estado y recuperación |
| `tests/test_webdriver_response.py` | Python | respuestas WebDriver |
| `tests/test_assemble_local.py` | Python QA | Integridad de recibos y ensamblaje dual sintético |
| `tests/test_windows_observation.py` | Python QA | Regresiones de aislamiento PS, logs, CUDA estático, RAM y listener Win32 |

### tools
| Ruta exacta | Lenguaje/formato | Responsabilidad |
|---|---|---|
| `tools/benchmark.py` | Python | benchmark TTFT y uso |
| `tools/capacity.py` | Python | estimación memoria F16 CPU |
| `tools/certification/02_BENCHMARK_CPU_GPU.py` | Python | Entrada benchmark repetido CPU/GPU con uso real |
| `tools/certification/03_CALIBRATE_MEMORY.py` | Python | Entrada calibración de memoria por perfil explícito |
| `tools/certification/07_CERTIFY_CANDIDATE.py` | Python | Entrada revisión de recibos/certificación sin GO comercial |
| `tools/certification/campaign.py` | Python | Orquestación central, preflight, fases y calidad |
| `tools/certification/desktop.py` | Python | Pruebas desktop, reinicio, crash y recuperación LAB |
| `tools/certification/evidence.py` | Python | Identidad de run, manifest SHA y validación recibos |
| `tools/certification/physical.py` | Python | Observación hardware, memoria, proceso, red y CUDA acotadas; núcleo compartido R3 |
| `tools/certification/runtime_r3.py` | Python | Plan por defecto, diagnóstico de runtime local explícito, matriz y evidencia no certificante |
| `tools/assemble_local.py` | Python | Ensamblador local del candidato desktop CPU/CUDA con recibos y ZIP verificado |
| `tools/certification/windows_observation.py` | Python | Captura nativa Windows, SM61 directo, aislamiento de módulos PowerShell, listener Win32 y admisión RAM/commit |
| `tools/check_model.py` | Python | cabecera y SHA GGUF |
| `tools/check_sdlc.py` | Python | verificador estructural SDLC |
| `tools/install_candidate.py` | Python | staging no destructivo |
| `tools/package_release.py` | Python | ZIP candidato de inputs revisados |
| `tools/probe_contract.py` | Python | prueba contrato HTTP local |
| `tools/receive_runtime.py` | Python | Recepción del ZIP CPU fijado |
| `tools/smoke_runtime.py` | Python | Smoke CLI de runtime auténtico previamente atestado |
| `tools/stage_runtime.py` | Python | Staging nuevo desde referencia revisada |
| `tools/verify_candidate.py` | Python | Verificador independiente de inventario ZIP |
| `tools/verify_runtime.py` | Python | inventario PE/SHA |

## 5. Layout de ejecución y artefactos excluidos del repositorio
```text
<destino-nuevo>/mini-chat-full.exe
<destino-nuevo>/runtime/cpu/llama-server.exe + DLL + manifiesto
<destino-nuevo>/runtime/gpu/llama-server.exe + DLL + manifiesto (si aprobado)
<destino-nuevo>/runtime/trusted/cpu.json y gpu.json (perfil preparado)
<carpeta GGUF externa seleccionada>
<app-local-data>/history.sqlite3 (+ WAL/SHM, backups)
<evidence-root>/run-nuevo (recibos, hashes y capturas LAB)
```
Los productos compilados, core/upstream, core/build-*, target, runtime, dist, ZIP, evidencias temporales, pesos y datos de usuario no son archivos fuente versionados. No añadirlos a Git. El formato Git SHA-256 es distinto del hash del ZIP. Los archivos listados arriba se derivan del árbol remoto, no de una estimación. La app requiere WebView2; CUDA sólo GPU.

## MCF-DELIVERY-001 — candidato gráfico y ensamblaje local CPU/CUDA sin recompilar motores

Se recuperó el artefacto exacto [16831409121](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49437998225/artifacts/16831409121) del CI Windows de `781e97b42f0630b5348b9873c5169843b3971ca8b1b121d14923bcbc8ead195d`: ZIP exterior 31,328,303 bytes SHA256 `0dfcd3898dda057ccfc463859c76089bde2d75e57da63796afe72fca702d4cec`; ZIP de candidato CPU interior 31,412,074 bytes SHA256 `f38f616b48c83806041f6db9fa27865d8dcd507d8cdd0e418b835be47d45462c`, CRC correcto, inventario 61 entradas MATCH y revisión exacta. Build desktop, Rust, Python, JavaScript, CPU CLI y staging del CI observados SUCCESS; las demás pruebas dependen del resultado final de CI. Se dispone del candidato gráfico CPU real, no de un mockup. Aún no es release comercial.

`tools/assemble_local.py` reutiliza ese EXE (ZIP SHA independiente y equivalencia de fuente de producto) o permite build desktop explícito con Cargo.lock, sin recompilar llama.cpp. Verifica inventarios CPU/GPU previamente aportados, los hashes de todos sus binarios, AMD64 PE y el recibo estático SM61. Copia únicamente tres DLL CUDA 12.9 instaladas y con firma válida del editor autorizado, registra hashes y prueba --version/--list-devices con PATH limitado al candidato y Windows. Conserva manifiestos separados, empaqueta y verifica el ZIP, extrae a una ubicación nueva `EVIDENCIAS/MCF_ENTREGA_*/APP`, no abre la app ni historial. Un fallo GPU preserva el candidato CPU (exit 3) si las demás fases pasan. Plan inerte por defecto, exit 2 incompleto, exit 0 candidato dual ensamblado, ninguno equivale a certificación. Sin descargas, cambios de driver o copia de pesos. WebView2, VC++ runtime y driver NVIDIA compatibles siguen siendo prerrequisitos del sistema; no se declara zero-install universal. Las DLL locales no se publican ni se certifica su redistribución. Cinco pruebas sintéticas focales PASS en Linux; Windows físico aún NO_RUN. El ensamblador no modifica la aplicación Rust/JS del commit de entrada.

Uso local con el ZIP interior de CI: `python -I -B tools/assemble_local.py --execute --expected-head <HEAD_EXACTO> --receipt EVIDENCIAS/MCF_MEGACAMPANA_R3_20261214_181452_4a6ae812 --desktop-zip <ZIP_CPU_781e97b> --desktop-sha256 f38f616b48c83806041f6db9fa27865d8dcd507d8cdd0e418b835be47d45462c`. Mantener la cuenta de LAB y datos sintéticos antes de abrir INICIAR.cmd; revisar RESULTADOS.json. No publicar ni activar comercialmente. Gates 0/8, última madurez documentada 71.77%.

### MCF-KCP-003 · adiciones al inventario

| Archivo | Lenguaje | Responsabilidad |
|---|---|---|
| tools/certification/review_runtime.py | Python | Adaptador secundario R3, revisión de artefactos offline y delegación a scripts originales |
| tools/certification/vendor/manifest.json | JSON | Procedencia, blobs, revisión, SHA-256, transformación y licencias |
| tools/certification/vendor/koboldcpp/speed_bench_compare.py | Python | Comparador original, también publicado bajo MIT en llama.cpp fijado |
| tools/certification/vendor/koboldcpp/speed_bench.py | Python | Dos funciones de formato originales extraídas sin dependencias de datasets |
| tools/certification/vendor/koboldcpp/gguf_hash.py | Python | Inspección opcional hashes tensores GGUF, MIT |
| tools/certification/vendor/koboldcpp/gguf_dump.py | Python | Inspección opcional metadatos GGUF, MIT |
| tools/certification/vendor/koboldcpp/LICENSE-LLAMA y LICENSE-GGUF | Texto | Licencias originales de ambos ámbitos |
| tools/certification/vendor/lemonade/check_gpu_offload.py y LICENSE | Python / Texto | Gate GPU literal y licencia Apache-2.0 |
| tools/certification/vendor/chimera/test_diff.py y LICENSE | Python / Texto | Medición regresiones literal y licencia MIT |
| tests/test_upstream_review.py | Python | Contratos sintéticos, ejecución scripts upstream y protección contra evidencia incompleta |
