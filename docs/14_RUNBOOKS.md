# 14 · Runbooks y Playbooks operativos

**Vigente 14/12/2026 · candidato no comercial.** No ejecutar con historial personal; preservar archivos originales y datos. No asumir acceso a HP OMEN desde CI. Toda intervención física debe estar autorizada.

## 1. Matriz de incidente y respuesta

| Incidente | Diagnóstico inmediato | Acción segura | Salida |
|---|---|---|---|
| HEAD cambió | rama, SHA, diff | detener nueva escritura, releer, integrar de forma no forzada | SHA exacto |
| CI/checkout | revisar paso, versión y log | corregir causa, reejecutar sólo cuando proceda | evidencia exacta |
| Driver WebView2 | verificar versiones compatibles, sesión, documento real | usar arnés existente, nunca mock ni bajar seguridad | W3C y clic real |
| GGUF ausente/inadmisible | carpeta, metadata, SHA | reexplorar; seleccionar candidato válido | estado correcto |
| Runtime ausente/alterado | manifiesto/referencia PE/SHA | no ejecutar; preparar copia aprobada | inventario exacto |
| OOM/recursos | RAM/commit/VRAM observados | cancelar operación, liberar sólo recursos propios; CPU/modelo menor, mantener 8192 | prueba real |
| Contexto excedido | presupuesto backend | reducir salida/historial mediante acción del usuario o elegir otro modelo | rechazo explícito/retry |
| SSE inválido/timeout | estado nativo, terminal y retorno | no guardar parcial; recargar si motor no disponible, reintentar user | historial sin duplicados |
| Cancelación tardía | identidad UUID, fase real | esperar reconciliación; no inferir fin por aceptación | resultado y estado real |
| Descarga fallida | current_model | no marcar Ready sin autoridad, recargar si procede | UI coincide con backend |
| SQLite ocupado/fallo | guardado pendiente/estado confirmado | copiar texto si lo desea, reintentar o recuperar; no deducir transacción del ack | commit confirmado o copia explícita |
| Refresh historial falla | escritura vs consulta | refrescar búsqueda, conservar conversación | datos confirmados no se pierden |
| Backup/JSON inválido | validación/integridad | rechazar sin sustituir; copia independiente válida | originales preservados |
| Crash motor/app | identificar procesos propios y versión | usar ensayo físico de supervisión; no matar todos por nombre | ausencia huérfanos y restart |
| ZIP/rollback | hash/compatibilidad, previo verificado | staging nuevo, no sobrescribir original | evidencia no destructiva |
| Privacidad/licencia/audit | sospecha o advisory | aislar candidato, no ejecutar, revisar y corregir sin excepciones amplias | audit exacta y aprobación |
| Offline bloqueado | adaptadores/rutas observados | no cambiar configuración automáticamente; solicitar intervención autorizada | aislamiento conservador |
| UX inaccesible | foco, tamaño, zoom, lector | reproducir y documentar; conservar acciones visibles | revisión física/humana |

## 2. Protocolo de incidente

Registrar ID, fase, commit, entorno, modelo hash/driver/perfil, timestamp real, síntoma, estado, acción reversible, resultado y evidencia. No incluir conversaciones, secretos, rutas personales ni claves. Prioridad P0 para pérdida de datos, falso éxito, acceso a datos reales, crash no recuperable y riesgo de supply chain. Preservar logs LAB, versiones anteriores y copias; no borrar bases ni pesos. Cerrar incidente sólo con causa suficientemente comprobada, regresión y verificación de la revisión exacta.

## 3. Operación física

Seguir CERTIFICATION_PHYSICAL.md y su orquestador (Plan, PhysicalCPU, PhysicalFull); no crear otra campaña. El director revisa recibos, no edita rellena ni reutiliza PASS. Si falta herramienta, cuenta desechable, hash, modelo, GPU, cache o aislamiento, registrar BLOCKED. Si se observa fallo, FAIL y nuevo run limpio tras corrección. No editar recibos históricos.

RTO/RPO, estabilidad térmica y rendimiento sostenido no medidos en HP OMEN. Medir en LAB y ratificar metas antes de aprobación del propietario. Guardado no confirmado puede perderse al cerrar; no cerrar la aplicación antes de resolver/copiar cuando sea posible.

## R3 · Recuperación de observaciones locales
Plan por defecto con `python -I -B tools/certification/runtime_r3.py --tune`. Ejecutar sólo con hashes del reporte de compilación, HEAD exacto y consentimiento, según CERTIFICATION_PHYSICAL.md. No borrar EVIDENCIAS ni recompilar por un fallo de B; completar A y revisar `RESULTADOS.json`, `monitor.json`, logs y telemetría. Ante temperatura/recursos o muestreo incompleto se detiene la carga; enfriar y resolver causa antes de nuevo run. No sustituir datos del usuario ni aceptar gates.
