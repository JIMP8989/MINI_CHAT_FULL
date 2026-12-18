# 09 · ADR — Registro de decisiones arquitectónicas

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

Decisión N01: integrar en los módulos canónicos y separar consulta formal de generación; migración v6 aditiva sobre v5 real, sin sumar puntuaciones como verdad. Conservar la revocación tras vaciado para evitar resurrección en restauración portable. Los hashes pueden seguir siendo sensibles; se acepta esa limitación frente a resurrección.


## MCF-MEM-004 — incremento de memoria (16/12/2026)

Se conserva SQLite BLOB y llama.cpp CPU E5, sin ONNX/sqlite-vec/NLI/WebdriverIO adicionales. Para revisión, se opta por UUID estable y archivo no indexado; aprobación y restauración transaccionales, borrado explícito prevalece sobre conservación de versiones. [Evidencia y criterios](TRACEABILITY.md#mcf-mem-004--aprobación-durable-reversión-y-evaluación-ampliada-16122026).

 


**Vigente 14/12/2026.** Decisiones de arquitectura registradas, no certificación ni aprobación comercial. Los commits históricos preservan razones y evidencia original. No cambiar sin RFC, revisión y evidencia.

| ADR | Decisión vigente / histórica | Motivación y consecuencia |
|---|---|---|
| 001 | Tauri v2 + frontend estático | pocos componentes residentes; WebView2 prerrequisito |
| 002 | llama-server exclusivo sidecar | proceso aislado y supervisable; HTTP local autenticado |
| 003 | contexto real >=8192 y 1 slot | sin degradación silenciosa; rechazo explícito |
| 004 | SQLite local v1 | sin servidor DB; plaintext y backup |
| 005 | Python/C#/PowerShell/C/C++ auxiliares | no runtime extra obligatorio |
| 006 | MIT fuente, release sujeta a gates | licencias de dependencias y pesos por separado |
| 007 | Done + retorno IPC | evita falso terminal; espera acotada |
| 008 | cancel por UUID | obsoleta no afecta sucesor |
| 009 | reintentar mismo usuario | idempotencia y original preservado |
| 010 | tokens y métricas reales | no conteos por caracteres/chunks |
| 011 | CUDA12/SM61 | hardware Pascal; CPU independiente |
| 012 | 16 familias SDLC canónicas | no duplicar árboles |
| 013 | PR draft histórico | supersedido por ADR014; preservar historial |
| 014 | main única, avance no forzado | propietario; sin ramas de respaldo |
| 015 | rusqlite 0.41.0 y libsqlite3-sys 0.39.1 lock | guard SQLite corregido; audit exacta |
| 016 | licencias delimitadas | notices/SBOM; no allow global |
| 017 | Job Object al crear y lock | unidad Windows; validar crash físico |
| 018 | CPU atestado y referencia externa | staging previo; identidad no sólo hash autogenerado |
| 019 | JSON portable v1 | UUID nuevo, conservar original |
| 020 | auditor GGUF tensorial limitado | no reemplaza validador upstream |
| 021 | CPU y GPU perfiles separados | no fallback silencioso, calibración física |
| 022 | catálogo model_catalog_v1 aditivo | conservar chats/user_version; referencia no carga automática |
| 023 | recepción Channel valida orden y payload | MCF-INT-001, pruebas negativas; no modificar SSE |
| 024 | separar commit SQLite de refresh de historial | escritura confirmada no depende de vista; aviso de refresh |
| 025 | certificación física con orquestador existente | receipts/hash/datos LAB; sin aceptación automática |
| 026 | transferencia de conceptos KoboldCpp sin copiar código AGPL | conserva licencia y motor MIT, perfiles estimados y opt-in; acredita rendimiento sólo por medición |
| 027 | Contrato SSE fijado estricto y corpus compartido | rechazar desorden y uso discrepante; no cambia IPC público |
| 028 | Reserva GGUF read-share Windows | mantener identidad normal durante vida del motor; prohibir nueva escritura/rename |
| 029 | SQLite append preserva título; límites de lectura por bytes | rename explícito es autoridad, preservar esquema v1 |
| 030 | Intake opt-in de fuentes a EVIDENCIAS | 400 archivos exactos separados, no ejecución ni distribución automática |

RFC019 (durabilidad de pendientes) y RFC020 (criterios físicos) **no son decisiones aprobadas**. No prometer cifrado ni migración no probada. Rollback por revisión/commit correctivo y candidato previo con respaldo verificado, no reset, force push ni borrado de datos. Aceptación G7 exclusiva del propietario.
