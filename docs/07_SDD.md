# 07 · SDD/TDD — Diseño técnico y de sistema

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

`memory_formal.rs`: compilador estricto, predicados registrados, valores exactos, modalidad, polaridad, provenance, Belnap y fórmulas acotadas. `memory_v6.sql`: observaciones por nota aprobada (FK cascade), revisiones con tiempos de conocimiento y checksum; validez real desconocida se conserva NULL. `memory_hybrid.rs`: RRF conectado al ranking actual; PageRank y coseno con identidad de espacio no conectados. Sin nuevo crate ni dependencia productiva.


**Vigente 14/12/2026.** Una aplicación desktop local, no microservicios ni infraestructura distribuida. Inventario de todas las rutas/versiones en ARCHITECTURE_INVENTORY.md.

## 1. Arquitectura canónica

```mermaid
flowchart TD
    U["WebView2 / OBSIDIAN PREMIUM"] --> I["IPC Tauri v2"]
    I --> R["Rust · main / operations"]
    R --> E["Engine / supervisor"]
    R --> S["SQLite v1"]
    R --> M["Recursos y planner"]
    E --> L["llama-server b13171"]
    L --> C["CPU AVX2"]
    L --> G["CUDA12 SM61"]
    S --> H["Historial y catálogo"]
```

Frontend estático (HTML/CSS/JS) → IPC autenticado por contexto de app → Rust/Tokio con mutex de motor e identidad UUID → llama-server HTTP loopback con key privada, sin proxy/redirect, supervisor Job Object. SQLite embebido con rusqlite bundled. No red externa requerida en operación preparada. No shell/herramientas privilegiadas desde UI. C/C++ utilitario y upstream, Python/PowerShell/C#/Node/CMake sólo ingeniería.

## 2. Versiones, dependencias y límites

| Elemento | Fuente de verdad |
|---|---|
| App 0.1.0, MIT, Rust edition 2021, MSRV declarado 1.89 | src-tauri/Cargo.toml |
| Toolchain Rust 1.100.1 | rust-toolchain.toml |
| Tauri 2, Tokio 1, reqwest 0.12, serde, eventsource-stream, uuid | Cargo.toml y Cargo.lock exactos |
| rusqlite =0.41.0, SQLite bundled/backup; guard versión >=3.54.0 | storage.rs y lock |
| windows-sys =0.61.2, sha2 =0.10.9 | Cargo.toml |
| llama.cpp b13171 · 88405c1afe4557e6e90e078650d94d61a3a568aa | config/runtime.lock.json |
| GGUF A/B Qwen 0.5B Q4_K_M/Q4_0, sólo LAB | config/lab_model*.lock.json |
| CPU x64; CUDA 12.x y CMake 61-real para Pascal | build_engine.ps1 |
| WebView2 Windows; prerrequisito del host, .exe portable | tauri.conf.json |

## 3. Subsistemas y ownership

| Módulo | Responsabilidad | Invariante |
|---|---|---|
| main.rs | 22 comandos, instancia/DB, exclusión | estado nativo autoritativo |
| operations.rs | UUID/flag y RAII | cancel obsoleto no alcanza sucesor |
| engine.rs / context.rs / sampling.rs | selección, plantilla, budget, HTTP,SSE,métricas | contexto real, un motor, retorno/terminal confirmados |
| process.rs / instance.rs / listener.rs | Job Object, lock, PID/listener propio | cerrar árbol propio, no procesos ajenos |
| runtime_integrity.rs | manifiesto, SHA, PE e inventario | no ejecutar binario sin preparación verificada |
| gguf.rs | metadata y auditor tensorial limitada | unknown no asumido, backend revalida |
| memory_planner.rs / resources.rs / gpu_probe.rs | CPU/RAM/commit/NVML e híbrido | presupuesto no es medición ni garantía |
| storage.rs | historial, catálogo, import/export y backup | transacciones no destructivas |
| frontend/app.js / stream.js | proyección de estados y recepción estricta | no mostrar guardado sin SQLite |
| renderer.js / conversation.js | texto inerte y copias | original preservado |

Startup hasta 180 s; connect 2 s; preflight HTTP 30 s; timeout HTTP de generación 900 s; espera terminal tras retorno IPC 5 s. Límites JSON HTTP 4 MiB, SSE acumulado 8 MiB, evento/fragmentos agregados 1 MiB. Budget real: T_entrada + T_salida + 32 <= T_contexto; contexto 8192–32768 seleccionado, máximo salida 4096. Offload/KV solicitado no implica medición. F16 KV densa estimada a partir de capas/cabezas/dimensiones K/V y alineación; no extrapolar a todas arquitecturas.

## 4. Persistencia y ciclo de vida

```mermaid
erDiagram
    CHATS {
        TEXT id PK
        TEXT title
        TEXT body
        INTEGER updated
    }
    MODEL_CATALOG_V1 {
        TEXT id PK
        TEXT path UK
        TEXT metadata
        TEXT sha256
        TEXT profile
        TEXT last_result
        INTEGER updated
    }
```

Misma base app-local-data/history.sqlite3, user_version=1. Tablas independientes, **sin relación FK**; catálogo máximo 256, histórico no permiso de lanzamiento. Cuerpo JSON 1 MiB / 256 mensajes. WAL y synchronous FULL, BEGIN IMMEDIATE, busy_timeout 3s; rechazo de versión futura y snapshots divergentes, reenvío idéntico idempotente. Backup online; import como nuevas conversaciones con UUID, no reactiva modelos. Plaintext: no cifrado ni garantía de borrado forense. Preferencias/tema/zoom en almacenamiento local del frontend, no chat durable. No guardar reasoning como mensaje. Fallo de IPC no prueba si commit ocurrió; recuperación volátil actual; propuesta RFC019 no implementada.

## 5. Despliegue y observabilidad

Runtime CPU y GPU en directorios separados, manifiestos y referencias independientes. Git contiene fuente y locks, no pesos, DLL, EXE, dist ni datos de usuario. Logs/evidencia LAB acotados sin conversaciones privadas. Candidato Windows portable; WebView2 debe estar presente o prepararse independientemente con autorización. Python y herramientas de build no residentes. No IaC de nube: infraestructura local y preflight declarativos. Diseño físico y evidencia en CERTIFICATION_PHYSICAL.md. Los controles de ciclo de vida requieren ensayo físico, no se certifican por fuente.


### Incremento MCF-KCP-006

`stream_contract.rs` es autoridad de forma y secuencia SSE antes de Channel. Transporte eventsource-stream sigue intacto, ChatEvent no cambia; Python probe comparte fixtures. El supervisor mantiene un handle GGUF de lectura compartida hasta cierre, no un motor adicional. SQLite conserva v1, valida tipo de tabla y materializa sólo campos acotados. La reproducción de upstream va a EVIDENCIAS opt-in, aislada de packaging. Consultar QA, API y ADR 027–030 para alcance y pruebas.
