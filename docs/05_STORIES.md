# User stories y aceptación
US01/R01: dado directorio local, al explorar se listan GGUF con cabecera válida y tamaño; no recorrer otros directorios.
US02/R02: al cambiar modelo finaliza anterior antes de iniciar siguiente.
US03/R03: si runtime anuncia 4096, no se habilita chat; si confirma 8192, se muestra.
US04/R04: fragmentos SSE UTF-8 parciales se reconstruyen y contenido aparece como texto, sin HTML activo.
US05/R05: si tokens+salida+margen exceden ventana, rechazar antes de inferir.
US06/R06: detener interrumpe solicitud y descarga motor; no declarar finalización.
US07/R07: reiniciar y abrir chat conserva Unicode; eliminación requiere confirmación.
US08/R08: sin red externa ni shell accesible desde la UI.
US09/R09: CPU funciona sin CUDA; GPU solo después de verificación de Pascal, parámetros visibles.
US10/R10: tabulación, Enter/Shift+Enter, foco visible, contraste y mensajes comprensibles; validación humana pendiente.
