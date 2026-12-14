# MINI CHAT FULL

**IA conversacional local para Windows · OBSIDIAN PREMIUM · 0.1.0 candidato**

Aplicación independiente de NEXUSAGENT, diseñada para HP OMEN i7-7700HQ AVX2, RAM 16 GiB y GTX 1050 4 GiB Pascal. Un motor llama.cpp, modelos GGUF seleccionables, contexto efectivo mínimo 8192, historial SQLite, operación local. Sin nube obligatoria, API de pago, Docker, WSL, Ollama, Electron ni Node residente.

## Estado real — 14/12/2026

| Indicador | Resultado |
|---|---|
| Rama autorizada | main (única) |
| Fuente de ingeniería acreditada | f97922cc1d3cbf420a45f92f4209be9befb088a921270d4473e2a9bc90199d38 |
| Madurez técnica ponderada | **71.77% (2225/3100)** |
| Tests automatizados exacta revisión | **269 PASS**, 2 Rust ignored, 0 FAIL en suites |
| Desktop real WebView2 | 103 checks sin modelo, 158 con GGUF, 14 reinicio (solapan) |
| CPU GGUF | PASS, 8192 contexto, 1 slot, 8144 tokens entrada al límite |
| Build/audit/SBOM | SUCCESS |
| Gates formalmente aceptados | **0/8** |
| Estado comercial | **NO-GO** |

**Corte CI exacto MCF-KCP-001:** f97922cc1d3cbf420a45f92f4209be9befb088a921270d4473e2a9bc90199d38. [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49421050683) (job 152121247548) y [quality](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49421051584) SUCCESS; 116 Python + 83 JavaScript + 69 Rust + 1 CTest = **269 PASS**, 0 FAIL, 2 Rust ignored. WebView2 103/158/14 checks PASS (solapados); build, CPU GGUF 8192, instalación y reinicio PASS. ZIP interno 31,411,909 bytes, 61 archivos, SHA-256 `61c18d7c21c6bca8f5ccc2644883ac3f6b774adbbe2b09f3d82e1d2b9e3cf244`, MATCH, publisher_verified=false; [artefacto CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49421050683/artifacts/16824442529). No es certificación física ni release comercial.

CI Windows no acredita hardware del propietario. GTX1050 física, crash/recuperación física, offline/rollback, UX humana y G7 pendientes. Guardados no confirmados conservan copia volátil, no recuperación garantizada ante cierre abrupto; RFC019 propuesto.

## Prioridad P0 · MCF-KCP-001

Transferencia de patrones de KoboldCpp mediante implementación propia: sugerencia explícita de capas híbridas F16 según RAM/commit/VRAM libre, reserva adicional de 256 MiB y barrido físico que distingue offload parcial de completo (bloques + capa de salida). Se conservan el motor llama.cpp y las licencias existentes; no se incluye código AGPL. Véase [matriz de transferencia](docs/REUSE_ENGINEERING.md). Resultado local de este incremento: 115 Python PASS/1 SKIP, 83 JavaScript PASS, checker SDLC PASS. Rust y Windows CI de MCF-KCP-001 posteriormente SUCCESS; inferencia GPU física y aceptación del propietario pendientes; no se actualiza la madurez por código nuevo.

## Prioridad P0 · Megacampaña R3

Nuevo ejecutor integrado [runtime_r3.py](tools/certification/runtime_r3.py), sin descargas, instalación o recompilación. Plan por defecto; ejecución sólo por consentimiento explícito con HEAD y hashes independientes de los servidores ya compilados. Reutiliza probe auténtico y monitor de la campaña existente: CPU y CUDA 8192, offload exacto y buffer CUDA0, perfiles completo/parcial, tres repeticiones, opción de comparación de hilos/batch/KV, A/B/A cuando existe fixture B. Registra logs, muestras y SHA en `EVIDENCIAS/` ignorado por Git. Si falta B preserva A sin certificar. Local R3: 124 Python PASS/1 SKIP Windows, 83 JS PASS y checker SDLC PASS. CI de esta nueva implementación y ejecución física aún pendientes. Consultar [procedimiento](docs/CERTIFICATION_PHYSICAL.md).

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

130 archivos versionados en 19 directorios, 22 comandos IPC, 19 requisitos, 22 historias y casos QA. Ver [Inventario completo con descripción por archivo y lenguaje](docs/ARCHITECTURE_INVENTORY.md).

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
