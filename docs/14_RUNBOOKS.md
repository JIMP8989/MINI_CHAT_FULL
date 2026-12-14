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

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Playbooks operativos vigentes
| Incidente | Diagnóstico | Recuperación / salida |
|---|---|---|
| E2E 500 DevToolsActivePort | versiones coinciden en log previo; causa no establecida | inicio app LAB, logs, sesión real |
| SQLite advisory | lock y versión efectiva | audit y tests corregidos |
| Licencia | crate/version/obligación | revisar notices; no allow global |
| Modelo no carga | metadata/runtime/RAM | CPU o menor modelo, mantener 8192 |
| OOM GPU | VRAM libre medida | detener, liberar recursos propios |
| SSE incompleto | terminal/EOF/cancelación | no guardar parcial, recargar |
| DB fallo | estado pendiente | reintentar/copiar, preservar original |
| Backup inválido | integridad | rechazar, recuperar copia válida |
| ZIP alterado | SHA externo/manifest | rechazar |
| Conflicto Git | HEAD inesperado | releer, no force push |
Registro: fecha, SHA, entorno, síntoma, acción, resultado y evidencia; sin secretos ni chats. RTO/RPO no medidos. No reemplazo destructivo DB sin autorización. Referencias https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/webdriver ; https://tauri.app/develop/tests/webdriver/manual-setup/ .
