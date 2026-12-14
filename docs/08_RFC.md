# RFC — propuestas de cambio | RC03
Formato: problema, alternativas, decisión candidata, impacto, migración, riesgo, pruebas, rollback y aceptación. No confundir propuesta con código probado.
| RFC | Alternativas | Propuesta y prueba |
|---|---|---|
| 001 | Electron/WPF/Tauri | Tauri estático; medir árbol WebView2 |
| 002 | embebido/sidecar | llama-server separado; probar cierre |
| 003 | CPU/CUDA/Vulkan | CPU baseline, CUDA12 Pascal, Vulkan LAB |
| 004 | contexto adaptativo/fijo | fijo ≥8192, preflight |
| 005 | paquete manual/portable | manifiesto, licencias, rollback |
| 006 | retorno IPC o terminal | exigir ambos; test orden/timeout |
| 007 | borrar/duplicar/reintentar | reutilizar último usuario; DB E2E |
| 008 | nombre/metadata | lector acotado; rechazar desconocido |
| 009 | kill_on_drop/Job Object | evaluar asociación segura al crear; crash |
| 010 | hash local/referencia autenticada | enforcement antes de spawn |
| 011 | texto/Markdown | mantener texto hasta parser seguro |
| 012 | VRAM nominal/observada | observación validada; no auto-fit todavía |
006–008 incorporadas parcialmente en fuente; 009–012 pendientes según alcance. Para cambios de datos, runtime, licencias y contexto revisar explícitamente; registrar ADR y prueba negativa. Reversión por commit y respaldo, nunca borrar datos del usuario. No se autoriza producción.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Propuestas y dependencias actuales
| RFC | Alternativas | Recomendación candidata / criterio |
|---|---|---|
| 013 catálogo persistente | escaneo vs SQLite aparte | inventario incremental separado; invalidación por cambio |
| 014 offload | manual vs tensorial vs calibrado | estimación conservadora, medir hardware; no prometer cabida |
| 015 diagnóstico | logs completos vs acotados | errores clasificados sin secretos ni bloqueo de pipes |
| 016 E2E | driver externo vs alternativa LAB | reproducir inicio y WebView2 compatible; no debilitar CSP |
| 017 rollback | reemplazo DB vs copia | conservar original, probar recuperación |
| 018 JSON | archivos arbitrarios vs portapapeles | v1 implementado, sin plugin FS; prueba UI pendiente |
RFC requiere problema, alternativas, impacto, migración, riesgos, pruebas, reversión y aprobación. No copiar propuestas que omitan Job Object, límites o integridad. Priorizar E2E y CPU real antes de ampliar alcance. No crear ramas Git ni ejecutar descargas del propietario.
