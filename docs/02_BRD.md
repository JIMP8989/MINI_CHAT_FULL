# 02 · BRD — Negocio, gobernanza y viabilidad

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

Objetivo N01: memoria abstencionista y verificable en el dominio medido. La entrega incremental no satisface aún aceptación comercial ni elimina alucinaciones universales; mantener simultáneamente los objetivos del mandato maestro.


**Vigente 14/12/2026 · MINI CHAT FULL.** Objetivo: propiedad y operación local de una IA conversacional Windows, intuitiva y recuperable, sin costo adicional obligatorio de licencia. Visión: herramienta personal confiable en hardware existente, con evidencia objetiva de utilidad. No se presume monetización, ventas o ROI positivo.

## 1. Reglas de negocio vinculantes

| ID | Regla y control | Gate |
|---|---|---|
| B01 | Sin suscripción/API remota obligatoria; preparar dependencias autorizadas por separado | G6 |
| B02 | Una instancia por datos, un modelo/slot y una operación de inferencia | G1/G5 |
| B03 | Contexto efectivo >=8192; no auto-reducir ni truncar silenciosamente | G2 |
| B04 | No alterar GGUF, instalaciones ni conversaciones ajenas; copias independientes | G5/G6 |
| B05 | Runtime con procedencia, SHA e inventario, dependencias/licencias revisadas | G0/G6 |
| B06 | Datos locales, copia y recuperación explícitas, sin telemetría propia | G5/G6 |
| B07 | main única; cambios pequeños no forzados; release sólo 8/8 y propietario | G7 |
| B08 | Un resultado no confirmado no es un guardado; no inventar métricas | G1/G5 |
| B09 | Presupuesto adicional cero; ninguna instalación o descarga física implícitamente autorizada | G6/G7 |

## 2. TCO, ROI y medición económica

| Variable | Unidad | Obtención | Estado |
|---|---|---|---|
| Licencias obligatorias | MXN/mes | dependencias, notices y proveedor | objetivo 0 |
| Tiempo ingeniería/soporte | h | bitácora real | no medido |
| Energía marginal | kWh × tarifa MXN | medición durante perfil y uso | no medido |
| Almacenamiento | GB × coste unitario | pesos, runtime, copias y logs | no medido |
| Gasto alternativo evitado | MXN/mes | facturas comparables | no medido |
| Productividad atribuible | h × valor hora | comparación tareas con/sin MCF | no medido |

TCO = inversión incremental + energía + almacenamiento + mantenimiento + licencias. Beneficio neto = gasto evitable verificable + valor del tiempo ahorrado − TCO. ROI = beneficio neto/TCO sólo si TCO positivo. Con costo marginal cero mostrar beneficio neto, no división entre cero. El equipo existente puede tener costo de oportunidad y consumo de energía. Escenarios conservador/base/optimista necesitan datos reales y horizonte común; no son cifras fabricadas.

## 3. RACI y control de cambios

| Actividad | Responsable funcional | Aprobador | Consulta/evidencia |
|---|---|---|---|
| Alcance, gasto, datos y release | dirección técnica | propietario | BRD/PRD, ADR |
| Código y contratos | ingeniería | dirección técnica, sin aceptar comercialmente | diff y CI |
| QA y certificación física | operador LAB/QA | revisión independiente y propietario según gate | receipts, SHA, logs |
| Seguridad/licencias | revisión técnica | propietario para cambios de licencia | auditoría/SBOM |
| UX y aceptación | piloto/propietario | propietario | tareas, observaciones |

Roles funcionales, no personas ficticias. Kanban: WIP P0 acotado; primero bloquear falsos PASS, luego cerrar dependencias; no nuevas ramas. Cambios destructivos, publicación, gastos y descargas físicas requieren permiso expreso. DORA se registra por aplicación: tiempo de entrega de cambios, frecuencia de despliegue, tiempo de recuperación de despliegue fallido, tasa de fallos y retrabajo de despliegues; todavía sin serie de producción válida. https://dora.dev/guides/dora-metrics/

## 4. KPI y decisión

KPI de producto: 8K real, cero pérdida de escritura confirmada en ensayos, cero hijos propios huérfanos, éxito de tareas, costo obligatorio cero, TTFT/tok/s físicos, RAM/VRAM y estabilidad medidos. No confundir actividad de desarrollo con valor ni convertir 71.77% en probabilidad de éxito. La matriz oficial está en TRACEABILITY.md. G0–G7 abiertos, NO-GO comercial.
