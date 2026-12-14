# User stories y aceptación | RC03
| ID | Dado / Cuando / Entonces | Test |
|---|---|---|
| US01 | carpeta válida / explorar / catálogo GGUF metadata | T01 |
| US02 | modelo activo / cambiar / termina anterior | T02 |
| US03 | contexto insuficiente / cargar / rechaza | T03 |
| US04 | flujo Unicode / recibir / texto íntegro e inerte | T04 |
| US05 | presupuesto excedido / enviar / no inferir | T05 |
| US06 | generación / cancelar / no guardar parcial final | T06 |
| US07 | chat guardado / reiniciar / recuperar Unicode | T07 |
| US08 | red desconectada / usar / sin nube | T08 |
| US09 | CPU sin CUDA / cargar / funciona a 8K | T09 |
| US10 | teclado y tema / operar / controles accesibles | T10 |
| US11 | RAM observada / actualizar / lectura o desconocido | T11 |
| US12 | runtime modificado / comparar / rechazo | T12 |
| US13 | historial / buscar título / filtra sin borrar | T13 |
| US14 | inferencia real / medir / TTFT y tok/s separados | T14 |
| US15 | ZIP limpio / arrancar / recuperación comprobada | T15 |
| US16 | código generado / mostrar / inerte; exportar a elección | T16 |
| US17 | motor activo / cierre abrupto / no huérfanos | T17 |
| US18 | runtime no confiable / cargar / no ejecutar | T18 |
| US19 | presión RAM / estimar / contexto fijo | T19 |
| US20 | turno incompleto / reintentar / un usuario y final | T20 |
| US21 | Done tardío / retorno IPC / espera o timeout | T21 |
| US22 | disco lleno / guardar / aviso sin falso éxito | T22 |
Definition of Ready: ID, prioridad, criterio, dependencias, caso negativo. DoD: revisión, pruebas ejecutadas, evidencia por commit y entorno, docs, no P0 abierto. WBS: catálogo→motor→UI/DB→paquete y seguridad→Windows físico→aceptación. No estimación de esfuerzo ficticia; estados SOURCE/PARTIAL/PLANNED no prueban ejecución.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Criterios Given/When/Then vigentes
| Historia | Caso positivo | Caso negativo / salida |
|---|---|---|
| US01 | explorar carpeta GGUF | inválido/desconocido no admitido |
| US02 | cambio de modelo | nunca dos motores |
| US03, US05 | 8192 y presupuesto exacto | menor/exceso rechazado |
| US04, US21 | Unicode y terminal | EOF no éxito |
| US06, US20 | cancelar/reintentar | sin duplicar ni guardar parcial |
| US07, US22 | persistir y recuperar | error DB no falso éxito |
| US08 | red desconectada | sin dependencia externa |
| US09 | CPU y Pascal 8K | perfil incompatible falla |
| US10 | teclado, tema, copia | foco y exclusión |
| US11, US19 | recursos medidos/estimados | desconocido no cero |
| US12, US18 | runtime de referencia | alteración rechazada |
| US13 | título/cuerpo paginado | vacío sin modificar |
| US14 | TTFT y usage real | desconocido si ausente |
| US15 | ZIP limpio, recuperación | no sobrescribir |
| US16 | Markdown inerte, JSON v1 | import inválido no escribe |
| US17 | cierre/cancelación | verificar árbol propio |
DoR: ID, dependencias, alcance y datos ficticios. DoD: revisión, prueba relevante, evidencia SHA, manual, riesgos; aceptación separada. Mantener 22 historias, no crear requisitos sin aprobación. P14 catálogo persistente y P15 offload calibrado siguen pendientes.
