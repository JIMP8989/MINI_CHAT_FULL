# Runbooks | RC03
| Incidente | Respuesta | Verificación |
|---|---|---|
| checkout ref/128 | comprobar rama/commit, reintentar tras causa | checkout PASS |
| runtime ausente/DLL | inventario contra referencia; no ejecutar desconocido | hash/PE |
| OOM | detener, observar memoria, modelo menor o CPU, mantener 8K | ensayo autorizado |
| contexto | modelo nativo suficiente o reducir historial/salida | Budget válido |
| SSE/EOF | parcial no final, recargar y reintentar | único usuario y final |
| DB | aviso, conservar texto visible, cerrar y respaldar copia | quick_check |
| hijo huérfano | identificar PID propio; cierre manual, no matar todos por nombre | PID ausente |
| privacidad | parar y aislar, no publicar prompts | revisión |
| accesibilidad | registrar versión y paso, reproducir con teclado | QA |
Registrar incidente, fecha, commit, modelo sin ruta personal, perfil, síntoma, acción, resultado, evidencia; no logs con secretos. RTO/RPO no garantizados; medir recuperación. No repetir indefinidamente carga fallida. Restaurar únicamente con app cerrada y respaldo verificado; conservar original. Cerrar incidente solo tras prueba reproducible o evidencia de causa y regresión.
