# 05 · User stories y criterios de aceptación

**14/12/2026.** Mantener 22 historias existentes; la matriz requirements.json enlaza R01–R19 con T01–T22. Los escenarios INT son cobertura de esos casos y no nuevas historias contables.

| ID | Dado / Cuando / Entonces | Negativo y aceptación | Test |
|---|---|---|---|
| US01 | carpeta local / explorar / GGUF y recientes visibles | referencia obsoleta o 4K no carga, sin autocarga | T01 |
| US02 | A listo / cargar B / modelo B confirmado | A/B/A; candidato preliminar inválido preserva A; no dos motores | T02 |
| US03 | GGUF elegible / solicitar 8192 / props confirma | contexto inferior/desconocido rechazado | T03 |
| US04 | flujo real / recibir / texto Unicode ordenado | evento desconocido, presupuesto/métricas inválidos rechazados | T04 |
| US05 | entrada próxima a límite / enviar / presupuesto exacto | exceder entrada+salida+32 rechaza antes de inferir | T05 |
| US06 | operación activa / detener / resultado nativo reconciliado | petición vieja no cancela nuevo UUID; sin parcial persistida | T06 |
| US07 | chat y catálogo guardados / reiniciar / datos correctos | guardar snapshot divergente no sobrescribe | T07 |
| US08 | LAB realmente desconectado / conversar / inferencia local | adapter/ruta externa observada bloquea offline | T08 |
| US09 | CPU o GPU explícito / cargar / 8K real | GPU sin SM61/VRAM/driver compatible no acredita | T09 |
| US10 | usuario teclado / navegar / operaciones comprensibles | zoom/reflow, foco y Narrator no deben ocultar funciones esenciales | T10 |
| US11 | diagnóstico / medir / unidades y disponibilidad reales | desconocido se representa como desconocido | T11 |
| US12 | runtime recibido / inventariar / coincidencia referencia | archivo extra, SHA/PE incorrectos rechazados | T12 |
| US13 | historial / buscar / resultados título/cuerpo y paginación | búsqueda fallida no modifica chat ni invalida commit | T13 |
| US14 | inferencia real / medir / TTFT, usage y tasas distintas | fragmentos no se cuentan como tokens | T14 |
| US15 | ZIP verificado / staging y rollback LAB / versiones preservadas | colisión/SHA incorrectos no sustituye datos | T15 |
| US16 | conversación / copiar/importar / Markdown inerte y copia UUID nueva | JSON inválido no escribe, sin HTML activo | T16 |
| US17 | motor / cerrar o provocar fallo LAB / sin huérfanos propios | identificar procesos propios, no matar otros | T17 |
| US18 | runtime no confiable / cargar / se rechaza | key/puerto no expuestos, audit exacta | T18 |
| US19 | presión memoria / estimar / presupuesto orientativo | no auto-reducir 8192 ni garantizar carga | T19 |
| US20 | último user pendiente / retry / usuario único | variantes y edición en ramas independientes | T20 |
| US21 | stream / terminal y retorno / éxito sólo con ambos | terminal prematuro/tardío, rechazo IPC, timeout | T21 |
| US22 | fallo DB o ack / reintentar o recuperar / estado explícito | no marcar persistido, conservar copia en memoria y originales | T22 |

## DoR y DoD

Ready: requisito, prioridad, dependencia, criterio positivo y negativo, datos LAB, riesgo/reversibilidad y entorno. Done de ingeniería: cambio pequeño en main, revisión del diff, pruebas ejecutadas, docs, log/commit exacto y ausencia de regresión abierta en el alcance. Done de producto: validación real, gate y aprobación correspondiente. Las historias no se marcan aceptadas por pruebas de fixtures.

## Backlog de cierre

P0 inmediato: terminar CI exacto; resolver recuperación durable pendiente y diseño de reenvío idempotente (RFC019); congelar revisión final; preparar entorno físico autorizado y ejecutar campaña existente; revisar UX humano y gates. P1: calibración ampliada y rendimiento, accesibilidad adicional y simplificación de diagnóstico antes de cierre. No añadir funciones ajenas. Enlace [ruta crítica](TRACEABILITY.md).
