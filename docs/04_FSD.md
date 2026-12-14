# FSD — especificación funcional | RC03
## Flujos
F01 Explorar: carpeta existente, enumeración no recursiva limitada, metadata GGUF. Mostrar desconocido o <8192 deshabilitado; Rust revalida selección y perfil. Cabecera no certifica tensores.
F02 Cargar: validar antes de cambiar anterior, detener anterior, iniciar runtime fijo CPU/GPU, puerto efímero, key privada, health, props, slot y auth. No reducir contexto. Cancelación/fallo detiene hijo en flujo normal; Job Object pendiente.
F03 Enviar: guardar usuario, validar mensajes/parámetros, aplicar plantilla, tokenizar, verificar reserva. Budget informa cálculo efectivo. Transmitir texto y reasoning por Channel. Solo Done y éxito del comando (cualquier orden) admiten final; EOF no equivale a éxito. Guardar asistente después. No contar chunks como tokens.
F04 Recuperar: error/timeout/cancelación muestra parcial no guardada, descarga motor cuando procede, conserva usuario. Recargar y Reintentar turno reutiliza último usuario; sin duplicación. Si final llegó pero falla DB, advertir escritura no confirmada.
F05 Historial: hasta 100 chats recientes; filtro por título en ese conjunto; abrir copia, eliminar con confirmación. Tema localStorage; conversaciones SQLite. No exportación ni borrado masivo aún.
| Estado | Cargar | Enviar/retry | Detener | Historial |
|---|---|---|---|---|
| idle sin modelo | sí | no | no | sí |
| loading | no | no | sí | no |
| ready | sí | sí | no | sí |
| saving | no | no | no | no |
| generating | no | no | sí | no |
| failed/cancelled | recargar | no | no | sí |
## Casos borde
Ruta Unicode, carpeta inexistente, magic incorrecta, metadata truncada/duplicada, contexto nativo insuficiente, runtime/DLL ausente, puerto no disponible, OOM, timeout, JSON inválido, UTF-8 fragmentado, doble envío, cancelación preflight, terminal tardío, disco lleno, cierre abrupto. No guardar parcial como final, no truncar contexto silenciosamente. Identidad listener, crash y multiinstancia pendientes.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Flujos vigentes (prevalecen sobre RC03)
F01: explorar hasta 4096 entradas no recursivas; contexto desconocido/<8192 no admitido. F02: validar perfil y modelo, detener anterior, iniciar motor único con UUID de operación, runtime verificado, health/props/auth/PID; fallo no declara Ready. F03: guardar usuario, tokenizar plantilla, budget, streaming, confirmar terminal y retorno, guardar final. F04: parcial visible no guardada; recargar y retry; fallo de guardado final bloquea navegación. F05: historial de 50 resúmenes por página, búsqueda literal título/cuerpo, detalle por ID, renombrar/borrar explícito, duplicar y ramificar, copia Markdown. F06: backup online e importación como registros nuevos en transacción. F07: JSON v1 desde DB, pegar explícitamente, límite 2 MiB entrada/1 MiB cuerpo, UUID nuevo; rechazo de campos desconocidos, versión y secuencia inválidas. F08: preferencias locales sin cargar automáticamente; RAM/VRAM y estimación F16 informativas.
| Borde | Resultado |
|---|---|
| Ruta/contexto inválido | no cargar |
| Presupuesto excedido | no truncar |
| Cancelación obsoleta | no afecta nuevo turno |
| EOF sin terminal | no éxito |
| Snapshot divergente | conservar original |
| JSON/backup inválido | rechazo sin escritura |
| GPU incompatible | fallo claro, CPU manual |
| E2E HTTP500 | evidencia FAIL, no mock |
Ramas de conversación no son ramas Git; sólo main. Prueba UI auténtica pendiente.

## MCF-BE-001 — precisión de F02/F04
F02: prevalidar perfil, modelo, contexto, huella y runtime sin descargar el modelo anterior. Cambiar durante exclusión de operaciones, sin cargar dos modelos. Si un candidato es rechazado antes de descargar, conservar y consultar el activo; un fallo después de descargar puede dejar el motor vacío. F04: entradas/parametrización/contexto rechazados antes de inferencia permiten corregir y reintentar con el mismo motor. Fallo de transporte, contrato, streaming o cancelación implica descarga y recarga; confirmar estado por IPC. Mantener el último usuario y evitar guardar parciales. La aceptación depende de E2E con GGUF real.

F01 adicional: consultar referencias recientes persistidas por arranques explícitos, seleccionar una referencia y reexplorar su carpeta antes de cargar. No restaurar un perfil ni iniciar inferencia automáticamente. Actualizar SHA tras revalidación; comunicar un fallo de persistencia por separado de un motor listo.
