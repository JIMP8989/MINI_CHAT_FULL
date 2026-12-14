# PRD — producto y requisitos | RC03
Producto independiente de NEXUSAGENT, Windows 11 x64; interfaz Tauri v2, Rust, HTML/CSS/JS, SQLite y llama.cpp GGUF. C/C++ núcleo upstream e inspector; C#/Python herramientas optativas. No Electron, Docker, WSL, Node residente ni nube obligatoria.
| ID | Prioridad | Resultado verificable |
|---|---|---|
| R01 | P0 | catálogo local nombre/tamaño/arquitectura/contexto |
| R02 | P0 | un modelo, un slot, una generación |
| R03 | P0 | metadata nativa ≥ contexto ≥8192; props confirma |
| R04 | P0 | SSE Unicode íntegro y terminal confirmado |
| R05 | P0 | plantilla/tokenizador real, entrada+salida+32≤ventana |
| R06 | P0 | cancelar y reintentar sin duplicar usuario |
| R07 | P0 | historial SQLite, nuevo/abrir/eliminar explícito |
| R08 | P0 | offline, loopback, sin ejecución de herramientas |
| R09 | P0 | CPU independiente y GPU Pascal compatible |
| R10 | P0 | teclado, estados, copia, tema persistente |
| R11 | P1 | RAM observada, VRAM desconocida si no medida |
| R12 | P1 | inventario SHA/PE sin ejecutar |
| R13 | P1 | filtro títulos recientes |
| R14 | P1 | TTFT/tok/s reales; no contar chunks |
| R15 | P1 | paquete portátil con rollback |
| R16 | P1 | Markdown seguro y exportación explícita |
| R17 | P0 | terminación normal/abrupta sin huérfanos |
| R18 | P0 | dependencias y runtime autenticados |
| R19 | P1 | estimación F16 CPU sin reducir contexto |
## NFR y aceptación
Metas propuestas: assets ≤100 KiB, UI+orquestador idle ≤150 MiB incluyendo WebView2, arranque P95≤3s (10 repeticiones), TTFT P50≤5s para modelo pequeño con prompt 128 tokens (3 repeticiones). No son resultados. NFR privacidad, no HTML activo, durabilidad, accesibilidad WCAG 2.2 AA aplicable. R14–R18 no completos; evidencia en QA. MVP exige todos P0 y G0–G7. No agentes, RAG, OCR, voz, LAN, fine-tuning, multiusuario ni descarga automática. Registro estructurado requirements.json.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Alcance actual y criterios de producto
MVP: explorar GGUF, metadata, único modelo, contexto efectivo mínimo 8192, streaming multivuelta, cancelar/reintentar, historial, búsqueda, respaldo/recuperación, Markdown y JSON v1. R01 escaneo no equivale a catálogo persistente P14. R15 paquete no equivale a rollback probado.
| Bloque | Criterio verificable |
|---|---|
| Admisión | metadata y ruta válidas, runtime verificado |
| Motor | un slot, CPU independiente, GPU compatible |
| Contexto | plantilla completa tokenizada; entrada+salida+32 <= ventana |
| Respuesta | terminal válido, texto y éxito IPC antes de persistir |
| Datos | Unicode tras reinicio, importación con ID nuevo |
| UX | teclado, foco, estado y contenido inerte |
| Distribución | inventario, licencia, instalación limpia, offline |
| Rendimiento | TTFT, tokens reales, RAM/VRAM y tres repeticiones |
NFR anteriores son metas, no mediciones. Excluir RAG, agentes, voz, multiusuario, descargas automáticas y nube. R01–R19 y gates G0–G7 se conservan; puntuación en TRACEABILITY.md.
