# Manual
1. Preparar runtime CPU oficial y construir siguiendo README. No requiere cuenta ni API de pago.
2. Abrir mini-chat-full.exe. Modelos y ajustes: escribir carpeta con archivos GGUF, Explorar, seleccionar. Elegir 8192 y CPU primero. GPU requiere runtime dedicado, seleccionar capas y F16 inicialmente. Cargar.
3. Cuando el encabezado muestre contexto confirmado, enviar. Enter envía; Shift+Enter salta línea. El presupuesto muestra tokens de entrada y reserva de salida. Ventana total no equivale a 8192 de entrada más salida.
4. Detener cancela y descarga motor; volver a cargar. Nueva conversación para continuar tras turno incompleto. Historial local, eliminar con confirmación. Tema y copia disponibles.
5. No descargar pesos desde fuentes no verificadas. Elegir modelos instruct GGUF de 2–4B, Q4_K_M como candidatos, contexto nativo ≥8192; modelos 7B pueden necesitar CPU/offload parcial, sin velocidad garantizada. No aceptar licencias desconocidas.
