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
