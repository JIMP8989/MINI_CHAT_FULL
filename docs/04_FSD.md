# 04 · FSD — Especificación funcional vigente

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

Entrada explícita de afirmación controlada; salida de resolución o estado Belnap con IDs de fuentes aprobadas. El usuario debe revisar su evidencia. El borrado masivo bloquea restauraciones de notas conocidas sin eliminar los archivos históricos.


**14/12/2026 · MINI CHAT FULL.** El código fuente de main y los contratos en 10_API.md son autoridad de comportamiento implementado; las condiciones de cierre no se declaran completas por diseño.

## 1. Flujos funcionales

| Flujo | Evento y precondición | Secuencia/resultado | Recuperación |
|---|---|---|---|
| F01 Biblioteca | carpeta GGUF explícita | explorar no recursivamente, hasta 4096 entradas; mostrar metadata, elegibilidad 8K; referencias recientes consultadas sin cargar | ruta no disponible/metadata desconocida se explica; reexplorar |
| F02 Cargar | selección vigente, perfil válido, no operación activa | validar GGUF, tensor layout cuando aplicable, SHA, runtime y contexto antes de detener anterior; único motor; health, props y listener propio confirman Ready; catálogo registra intento | candidato preliminar inválido conserva anterior; fallo posterior puede dejar vacío; consultar current_model |
| F03 Enviar | modelo Ready, último turno cerrado y texto no vacío | guardar usuario, tokenizar plantilla real, validar budget, generar SSE, emitir Channel, requerir Metrics/Done y retorno IPC, guardar texto completo | contexto rechazado conserva modelo; fallo de motor/cancelación reconcilia estado; parcial no guardada |
| F04 Retry/guardado | turno incompleto o respuesta completa no confirmada | repetir guardado explícito y comprobar SQLite; retry reutiliza el último usuario; bloquear navegación destructiva hasta resolver | copiar, reintentar o recuperar; no presumir fallo transaccional por fallo de IPC |
| F05 Historial | lista de 50 resúmenes por página | buscar título/cuerpo literal; abrir por UUID; renombrar/borrar con acción explícita; duplicar, rama y variante conservan original | lista secundaria no invalida escritura confirmada; error de refresh no bloquea variante guardada |
| F06 Backup | usuario acciona respaldo | copia online SQLite independiente, integridad; import como nuevas conversaciones | respaldo inválido se rechaza; nunca sustituir original |
| F07 JSON/Markdown | operación explícita | copiar Markdown/JSON; pegar JSON v1, validar roles/secuencia/versión y límites, asignar nuevo UUID | no escribir en error ni ejecutar texto; limpiar panel tras importación |
| F08 Recursos/ajustes | usuario solicita diagnóstico | RAM/commit/hilos, VRAM NVML, estimación F16; tema, preferencias y zoom; no autocarga | desconocido explícito, no inferir consumo; CPU/modelo menor cuando procede |
| F09 Cierre | petición normal o incidente | supervisión Job Object y cierre de árbol propio; SQLite preserva confirmados | crash físico y rollback todavía pendientes de certificación |

## 2. Estados coordinados

```mermaid
stateDiagram-v2
    [*] --> SinModelo
    SinModelo --> Cargando
    Cargando --> Listo
    Cargando --> SinModelo
    Listo --> GuardandoEntrada
    GuardandoEntrada --> Generando
    GuardandoEntrada --> GuardadoPendiente
    Generando --> GuardandoSalida
    Generando --> Recuperacion
    GuardandoSalida --> Listo
    GuardandoSalida --> GuardadoPendiente
    GuardadoPendiente --> Recuperacion
    Recuperacion --> Listo
    Recuperacion --> SinModelo
    Listo --> SinModelo
```

Cancelación es una solicitud correlacionada, no éxito terminal; durante su vuelo la UI impide duplicados. Ready sólo proyecta estado validado; descarga fallida consulta current_model. Los eventos tardíos no mutan otra fase. Guardado pendiente es copia volátil: al reiniciar sólo se acredita lo confirmado en SQLite. No prometer durabilidad de la copia que sólo existe en RAM.

## 3. Restricciones de datos y casos borde

Historial con máximo 256 mensajes y 1 MiB cuerpo serializado; entrada de inferencia 512 KiB de texto, salida 1–4096 tokens, temperatura 0–2. JSON portable entrada <=2 MiB. Roles alternos user/assistant, system inicial opcional; último user antes de generar. El presupuesto auténtico no se calcula por caracteres. Entrada inválida, ruta Unicode, contexto pequeño, OOM, GGUF corrupto, referencia obsoleta, cancelación temprana/tardía, terminal ausente/duplicado, payload inválido, SQLite ocupado, refresh fallido, backup incorrecto, reinicio, disco lleno, crash: clasificar y conservar datos confirmados; no truncar ni anunciar éxito sin evidencia.

## 4. Contrato de estados para soporte

| Presentación | Significa | No significa |
|---|---|---|
| Referencia reciente | arranque histórico registrado | modelo activo o identidad actual |
| Motor listo | identidad/contexto confirmados por backend | cualquier prompt cabe |
| Generando | operación nativa activa | respuesta guardada |
| Cancelación solicitada | petición aceptada por UUID | proceso ya terminado |
| Respuesta completa | texto terminal + IPC correcto | SQLite confirmó |
| Guardado confirmado | transacción confirmada | refresh del historial necesariamente correcto |
| Pendiente | confirmación ausente, copia en memoria | recuperación garantizada tras crash |

Ver QA T01–T22, mapeo INT-01–30 y evidencia exacta. No modificar código ni datos para obtener un PASS.
