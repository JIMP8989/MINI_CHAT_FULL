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
