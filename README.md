# MINI CHAT FULL

**IA conversacional local para Windows · OBSIDIAN PREMIUM · 0.1.0 candidato**

Aplicación independiente de NEXUSAGENT, diseñada para HP OMEN i7-7700HQ AVX2, RAM 16 GiB y GTX 1050 4 GiB Pascal. Un motor llama.cpp, modelos GGUF seleccionables, contexto efectivo mínimo 8192, historial SQLite, operación local. Sin nube obligatoria, API de pago, Docker, WSL, Ollama, Electron ni Node residente.

## Estado real — 14/12/2026

| Indicador | Resultado |
|---|---|
| Rama autorizada | main (única) |
| Fuente de ingeniería acreditada | 56148f605a88aac99ef80658e3b266b584ff0523f20e9c98407b8f6e090c3661 |
| Madurez técnica ponderada | **71.77% (2225/3100)** |
| Tests automatizados exacta revisión | **262 PASS**, 2 Rust ignored, 0 FAIL en suites |
| Desktop real WebView2 | 103 checks sin modelo, 158 con GGUF, 14 reinicio (solapan) |
| CPU GGUF | PASS, 8192 contexto, 1 slot, 8144 tokens entrada al límite |
| Build/audit/SBOM | SUCCESS |
| Gates formalmente aceptados | **0/8** |
| Estado comercial | **NO-GO** |

**Última evidencia de producto (no del posterior commit documental):** [Candidate checks](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206), [auditoría y SBOM](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373105975). [ZIP CPU candidato](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16800063711): 31,409,837 bytes, 61 archivos, SHA-256 del archivo interno 94ffc2e59f728f8120260305ce0f8704766b71cc4163037fcb3007091aa539bd. MATCH; no atestación de publisher del ZIP de producto; no release. No confundir digest externo de Actions con SHA del ZIP interno. [Evidencia real GGUF](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16801317733), [desktop y reinicio](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16802346356), [capturas](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49373106206/artifacts/16801792306).

CI Windows no acredita hardware del propietario. GTX1050 física, crash/recuperación física, offline/rollback, UX humana y G7 pendientes. Guardados no confirmados conservan copia volátil, no recuperación garantizada ante cierre abrupto; RFC019 propuesto.

## Prioridad P0 · MCF-KCP-001

Transferencia de patrones de KoboldCpp mediante implementación propia: sugerencia explícita de capas híbridas F16 según RAM/commit/VRAM libre, reserva adicional de 256 MiB y barrido físico que distingue offload parcial de completo (bloques + capa de salida). Se conservan el motor llama.cpp y las licencias existentes; no se incluye código AGPL. Véase [matriz de transferencia](docs/REUSE_ENGINEERING.md). Resultado local de este incremento: 115 Python PASS/1 SKIP, 83 JavaScript PASS, checker SDLC PASS. Rust, Windows CI, inferencia GPU física y aceptación del propietario pendientes para esta revisión; no se actualiza la madurez por código nuevo.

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

129 archivos versionados en 19 directorios, 22 comandos IPC, 19 requisitos, 22 historias y casos QA. Ver [Inventario completo con descripción por archivo y lenguaje](docs/ARCHITECTURE_INVENTORY.md).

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
