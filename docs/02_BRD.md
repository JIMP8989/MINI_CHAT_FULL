# BRD — negocio y gobernanza | RC03
Misión: IA conversacional local, privada, compacta y gratuita en licencias obligatorias. Visión: experiencia desktop de calidad para hardware modesto. Propietario conserva decisión final.
| Regla | Obligación | Control |
|---|---|---|
| B01 | Cero suscripciones y API de pago obligatorias | G6 offline |
| B02 | Un modelo y una generación | mutex, slot G1/G5 |
| B03 | Nunca reducir contexto bajo 8192 | G1/G2 |
| B04 | No alterar modelos ni instalaciones ajenas | catálogo lectura |
| B05 | Verificar licencias y procedencia | G6 |
| B06 | Datos bajo control usuario | SQLite y respaldo |
| B07 | No declarar release aceptada sin evidencia | PR draft, G7 |
Costo incremental = almacenamiento + energía marginal + preparación/soporte + licencias optativas. Beneficio = gasto alternativo realmente evitado + horas ahorradas × valor hora. ROI=(beneficio-costo)/costo si costo>0; con costo cero informar beneficio neto. No inventar MXN ni retorno. Escenarios sin ahorro/moderado/alto requieren insumos. WebView2/CUDA gratuitos de plataforma, no íntegramente OSS; CPU no necesita CUDA.
RACI: propietario A para alcance/release/datos; ingeniería R implementación; QA R evidencia; seguridad C; piloto C. Roles pueden coincidir sin convertir implementación en aceptación. Indicadores: flujo exitoso, 8K físico, cero pérdida de turnos confirmados, cero hijos huérfanos, coste obligatorio de licencias cero. Riesgos y controles en 11_SECURITY.md. No autoriza descargas, gastos, drivers ni publicación comercial.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Gobierno, viabilidad y negocio vigente
Una rama main, Windows 11 x64, cero suscripción/licencia obligatoria, datos locales. B07 sucede política PR draft: commits directos revisados, sin ramas nuevas. Propietario aprueba alcance/gastos/publicación/G7; ingeniería ejecuta y QA contrasta evidencia; no personas ficticias.
| Insumo | Unidad | Estado |
|---|---|---|
| Ingeniería/soporte | horas | no medido |
| Energía | kWh × tarifa MXN | no medido |
| Almacenamiento | GB/MXN | no medido |
| Licencias obligatorias | MXN | objetivo cero |
| Gasto evitado | MXN/mes | no medido |
TCO = inversión inicial + energía + almacenamiento + mantenimiento + licencias. ROI sólo con costo positivo y beneficio observado. Escenarios sin ahorro/moderado/alto requieren insumos reales. Registrar riesgos, dependencias, decisión y reversibilidad. WIP propuesto 1 P0 por responsable. DORA: lead time, frecuencia, recuperación, fallos y retrabajo; sin despliegues no hay serie válida. https://dora.dev/guides/dora-metrics/ . No confundir commits con valor o ingresos.
