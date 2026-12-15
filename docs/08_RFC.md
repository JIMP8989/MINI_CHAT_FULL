# 08 · RFC — Propuestas y control de evolución

## RFC019 — actualización focal 15/12/2026 (sin cierre)
INT-003 reduce la ambigüedad de un acuse IPC perdido **después de una escritura existente**: tras rechazo de save_chat se consulta get_chat una sola vez y se exige igualdad exacta de UUID, título y secuencia ordenada de roles/textos. Una lectura ausente/divergente no modifica el DB ni libera la generación; la copia pendiente sigue volátil. No hay escritura automática adicional, nuevo almacenamiento, migración ni permiso nuevo. La solución no persiste contenido jamás escrito; sigue pendiente resolver la ventana entre terminal + retorno y commit, y probar crash/rollback/errores de disco reales. RFC019 continúa PROPUESTO/PARCIAL, sin aceptación ni disminución del criterio de G5.

**14/12/2026.** RFC no autoriza implementar un cambio mayor; registrar problema, alternativas, decisión, compatibilidad, riesgo, plan de pruebas, reversibilidad y aprobación. Consultar ADR y TRACEABILITY.

| RFC | Problema / alternativas | Estado y criterio |
|---|---|---|
| 001 | Electron/WPF/Tauri | Tauri adoptado; medir árbol WebView2 |
| 002 | binding/sidecar | sidecar adoptado; crash físico pendiente |
| 003 | CPU/CUDA/Vulkan | CPU baseline, CUDA12 Pascal; no incorporar Vulkan sin aprobación |
| 004 | contexto adaptativo/fijo | fijo >=8192; preflight auténtico |
| 005 | portable/instalador | ZIP validado en LAB; rollback físico pendiente |
| 006 | terminal/retorno | ambos; receptor estricto integrado |
| 007 | borrar/duplicar/retry | reutilizar usuario y conservar original |
| 008 | extensión/metadata | GGUF acotado y admisión Rust |
| 009 | kill_on_drop/Job Object | asociación en creación; evidencia física pendiente |
| 010 | hash declarado/referencia | inventario y recepción oficial, revisión independiente |
| 011 | texto/Markdown | renderer inerte |
| 012 | VRAM nominal/observada | NVML pasivo, no auto-fit |
| 013 | sólo escaneo / catálogo | SQLite model_catalog_v1 aditivo; reinicio CI previo PASS |
| 014 | manual / tensorial / calibrado | planner conservador; calibrar físico |
| 015 | logs completos / limitados | diagnósticos acotados; sin chats |
| 016 | E2E nativo / puente alternativo | WebDriver real funciona en CI anterior; no añadir servidor |
| 017 | reemplazo de DB / copia | backup/restore como copia; rollback LAB |
| 018 | filesystem / portapapeles | JSON v1, copias no destructivas |

## RFC019 — Durabilidad de respuesta completa con escritura no confirmada (P0 propuesto)

**Problema reproducido:** frontend conserva copia pendiente en memoria y bloquea navegación; terminación inesperada puede perderla. Ack perdido no determina si SQLite confirmó. La entrada confirmada debe preservarse; no debe repetirse inferencia ni duplicarse una respuesta si hubo commit previo.

| Alternativa | Ventaja | Riesgo / requisito |
|---|---|---|
| Sólo estado volátil con aviso | mínimo cambio; privacidad actual | no recupera después de cierre abrupto |
| localStorage o archivo duplicado | sobrevive algunos cierres | copia adicional de texto sensible, inconsistencia, no recomendado |
| Registro local transaccional en misma SQLite | autoridad única y recuperación idempotente | diseño de schema/rollback, límites y privacidad; disco lleno puede impedir cualquier escritura |
| Backend persiste dentro de operación antes de ack | menor ventana frontend/SQLite | cambia semántica IPC, exige correlación y pruebas del flujo completo |

Recomendación para decisión técnica futura: evaluar el último enfoque junto con registro transaccional limitado a operaciones completas e identidad de turno, sin introducir otra base ni guardar razonamiento/secretos. Preservar tabla chats v1 y compatibilidad de lectura antigua; no definir el esquema definitivo hasta diseñar migración. En caso de imposibilidad de escritura, indicar explícitamente copia volátil; nunca prometer cero pérdida de contenido no confirmado ante disco lleno o pérdida de energía.

DoR: requisitos R04/R06/R07, privacy review, API versionada compatible, política de retención, tamaño máximo, estado terminal y criterio previo de recuperación. DoD: pruebas de fallo antes/después commit, ack perdido, retry repetido, divergencia, crash en cada fase, disco lleno, import/backup, rollback y E2E real. No simular persistencia física con fixtures. Reversibilidad por commit y restauración como copia en LAB; ninguna intervención sobre datos personales. **PROPUESTO; no implementado ni aceptado.**

## RFC020 — Criterios de aceptación física

Ratificar hardware/modelo/driver exactos, perfiles CPU/GPU, límites RAM/commit/VRAM, TTFT y tasas por tarea, umbral térmico validado y duración de estabilidad antes de campaña definitiva. El orquestador existente ofrece probes acotados; no garantiza soak ni provisioning offline de Windows limpio. Complementar con evaluación humana y revisión exacta, sin nueva infraestructura. Estado: propuesta operativa, espera propietario.
