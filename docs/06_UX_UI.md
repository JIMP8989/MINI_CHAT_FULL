# 06 · UX/UI — OBSIDIAN PREMIUM

## FUSION-002 · 18/12/2026

El selector excluye del chat los encoders reconocidos y GGUF con pooling de recuperación o ranking. Muestra el motivo aunque el contexto declarado supere 8K. El catálogo no garantiza que llama.cpp pueda cargar los demás modelos.

Al elegir archivos se calcula el SHA-256 local de los bytes originales. Las copias idénticas se rechazan juntas y la selección anterior se conserva. La vista previa indica cuántos fragmentos íntegros caben en 6 KiB. Cada registro incluye archivo, huella, líneas y texto. Solo se incorpora al borrador tras pulsar Insertar. Al enviar el mensaje se guarda también esa evidencia.

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

Memoria > Verificar una afirmación: campo independiente, estado accesible aria-live y mensajes diferenciados. El resultado se invalida al editar la consulta o refrescar/modificar memoria. No se publica como respuesta de chat. El aviso de borrado explica revocaciones y copias históricas.


## MCF-MEM-004 — incremento de memoria (16/12/2026)

Panel de pendientes accesible desde memoria y chat: revisión, descarte, evidencia literal, origen de regla o GGUF, comparación y aprobación. MCF-DIR-014: el borrador sólo se abre tras confirmar su vigencia, tiene cancelación visible sin mutación y pierde el texto/evidencia si una actualización confirma que ya no está disponible. Los opt-ins de regla y análisis GGUF se tratan por separado. Se ofrece restaurar versión previa con confirmación. La revisión automática no modifica recuerdos y la incertidumbre se muestra. Validación humana pendiente. [Evidencia y criterios](TRACEABILITY.md#mcf-mem-004--aprobación-durable-reversión-y-evaluación-ampliada-16122026).

 


## MCF-MEM-003 — Memoria inteligente con revisión (16/12/2026)

Línea base comprobada: [9fa06c5a365b](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/9fa06c5a365b87ff83a25f8fab79e2dfef60cbc45986518d75ebda1c4c9f2e82), [Windows Candidate CI SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251878), [Dependency Audit SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251853). CI previa: Python 249 PASS/6 SKIP, JavaScript 125 PASS, Rust 89 PASS/2 ignored; inferencia real CPU, 8192, WebView2 y A/B/A. No confundir con el incremento siguiente.

Incremento IMPLEMENTED, validación CI/Windows y equipo físico pendientes. Persistencia SQLite schema 3, migración 1→2→3 y 2→3 transaccional; el ejecutable v2 debe rechazar schema 3, no abrir datos migrados con binarios antiguos. El usuario puede revisar, editar, rechazar y borrar. No se activa por defecto extracción GGUF ni recuperación densa. No hay descargas automáticas ni nuevas dependencias. 
Controles en memoria: activar análisis, revisar evidencia literal/confianza declarada no calibrada, comparar borrador con nota, guardar como revisión, eliminar versiones, buscar grupos, seleccionar encoder local y evaluar, desactivar/borrar índice. Estados ocupados, cancelación y fallback explícitos. La operación auxiliar no borra una respuesta guardada.


**MCF-MEM-002: memoria personal con búsqueda literal/accent-fold y por relevancia FTS5, filtro de categorías, importancia, lista paginada, similares, fusión confirmada, sugerencias opt-in editables y recibos recientes. Mostrar número y delta real de tokens en chat; no confundir selección con comprensión. Aceptación humana pendiente.**


## Revisión visual focal de OBSIDIAN PREMIUM — 15/12/2026
49 capturas del SHA e1bce9b (artefacto 16915035049) coinciden con los hashes del recibo; se inspeccionaron conversación real y biblioteca en tamaño normal, 800×560 y zoom 200%, además de capturas del corte MCF-UX-002 en ambos temas. La conversación es protagonista y la biblioteca está separada. En 800×560 el lateral consume espacio y al 200% el pie fijo deja menos contenido visible; validar foco no oculto, reflow, desplazamiento, Narrator y alto contraste mediante piloto físico antes de modificar proporciones. No se acredita WCAG ni se sustituye aceptación humana. El incremento mejora feedback de persistencia sin cambiar estética.

**Vigente 15/12/2026.** Diseño original de escritorio conversacional, centrado en tareas. No copia visual de aplicaciones propietarias. Assets locales sin CDN ni framework residente; fuente: frontend/index.html, style.css, app.js, conversation.js, renderer.js, stream.js.

## 1. Arquitectura de información

- Chat como superficie primaria: título, estado del motor, timeline, composer, feedback y acceso discreto a métricas.
- Navegación: nuevo, búsqueda, historial paginado, acciones de datos bajo demanda; sidebar plegable en viewport estrecho.
- Modelos y ajustes: recientes, carpeta y exploración, metadata, selección admitida, contexto y perfil, avanzada (capas/KV/muestreo), memoria y diagnóstico. Nunca carga espontánea.
- Conversación: roles explícitos, razonamiento emitido por el modelo separado, contenido inerte, tablas/código copiable; editar turno o generar variante en copia, preservar original.

```mermaid
flowchart TD
    A["Inicio"] --> B["Modelos y ajustes"]
    B --> C{"Modelo confirmado"}
    C -->|No| D["Explicar y corregir"]
    D --> B
    C -->|Sí| E["Chat"]
    E --> F["Respuesta y estado"]
    F --> G{"Guardado confirmado"}
    G -->|Sí| E
    G -->|No| H["Reintentar o recuperar"]
    H --> E
```

## 2. Sistema de diseño y componentes

El CSS versionado define tokens de superficies, contraste, tipografía, contorno de foco, espaciado y tema claro/oscuro. No duplicar valores hardcoded en documentación como fuente normativa; inspeccionar style.css. Ventana configurada 1200×800 inicial / 800×560 mínima. Zoom nativo 100/125/150/200% y navegación adaptativa. No confundir zoom de WebView2 con DPI físico.

| Área | Comportamiento | Caso negativo |
|---|---|---|
| Sidebar | foco predecible, aria-current, overlay inerte en estrecho, Escape | no abandonar borrador no consentido |
| Modelo | contexto/tipo/tamaño/licencia declarados; carga y Ready separados | selección obsoleta bloquea carga |
| Composer | Enter, Shift+Enter, IME; sugerencia no autoenvía/borra | ocupado/no modelo/turno incompleto deshabilitan envío |
| Texto | agrupación por frame, flush terminal, scroll respetuoso | parcial claramente marcada; jamás HTML activo |
| Estado | aria-live, mensajes claros, recuperación explícita | cancelar solicitado no equivale a cancelado; error de refresh no invalida guardado |
| Datos | confirmaciones de borrado/importación, copiado explícito | datos privados visibles sólo a solicitud; no sustituir originales |
| Ajustes | progresivos, perfil explícito y memoria medida/estimada | desconocido no cero, sin garantía de cabida |
| Accesibilidad | teclado, foco, contraste, reflow, texto sin depender sólo de color | Narrator, DPI y alto contraste físicos pendientes |

## 3. Evaluación y métrica humana

Aplicar HAX: antes de usar, comunicar capacidades y límites; durante, feedback real y control; cuando falle, facilitar corrección y alternativas; después, conservar historial y facilitar edición/variantes. https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/ . WCAG 2.2 como objetivo aplicable: contraste, teclado, foco, mensajes de estado, reflow 320 CSS px para contenido vertical (excepciones justificadas); probar además zoom del producto. https://www.w3.org/WAI/WCAG22/Understanding/reflow . No afirmar conformidad AA por capturas ni fixtures.

Protocolo: tareas selección/carga/primer mensaje/multivuelta/cancelar/retry/búsqueda/exportación/recuperación; medir éxito sin asistencia, tiempo, errores, satisfacción; 5 participantes propuestos y revisión de propietario. Evidencia UI real exacta: CI del HEAD 56148f60, ejecución 49373106206 SUCCESS: 103 checks sin modelo, 158 con GGUF (escenarios compartidos), 14 reinicio; 82 JS de suite focal. Capturas anteriores no demuestran calidad humana ni paridad de todos DPI.

## 4. MCF-UX-002 · Benchmark de patrones y decisiones de producto

| Referencia técnica | Patrón aplicable a MCF | Implementación / límite |
|---|---|---|
| [KoboldCpp: GPU Layers](https://github.com/LostRuins/koboldcpp.net/blob/main/src/content/docs/docs/hardware/gpu-layers.mdoc) y [Context Size](https://github.com/LostRuins/koboldcpp.net/blob/main/src/content/docs/docs/settings/context-size.mdoc) | Configuración rápida frente a técnica; explicar capas y contexto | Motor/contexto visibles; capas, KV y muestreo bajo demanda, conservar estimador y rechazo backend. No importar autofit ni recortar contexto silenciosamente. |
| [Jan](https://github.com/janhq/jan) | Biblioteca y conversación diferenciadas | Selección rápida, recientes, búsqueda y datos técnicos del GGUF; no migrar frontend ni motor. |
| [GPT4All](https://github.com/nomic-ai/gpt4all) | Separar descubrimiento, modelos locales y chat | Archivos/Carga/Ajustes en una biblioteca, sin catálogo remoto obligatorio. |
| [llama.cpp](https://github.com/ggml-org/llama.cpp/tree/master/tools/server) | Estado real de generación y presupuesto de tokens | Contexto sólo tras Budget IPC válido; conservar confirmación terminal y persistencia. |
| [Microsoft HAX](https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/) | Control, límites y feedback durante la IA | Inicio sin modelo con acción directa, estado/cancelación visibles, menos fricción, errores y recuperación. |
| [WCAG 2.2 reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow) / [foco visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible) | Adaptar secuencia al ancho y mantener indicador de foco | Grid de biblioteca sólo en ancho amplio; una columna en estrecho, navegador nativo de lista, regreso de foco al control invocador, contraste/superficies y zoom revisados. |

Auditoría visual de capturas nativas de entrada (artefacto 16906289540): en 1366 y escritorio amplio, la biblioteca original deja hechos y configuración en una columna vertical larga; al 200% exige desplazamiento hasta los controles inferiores. La vista inicial muestra barra de contexto sin medición; acciones Copy/Editar sobre el encabezado compiten con el contenido. El incremento reduce la densidad, mueve acciones debajo del texto y diferencia explícitamente estados y navegación. Capturas anteriores inspeccionadas; las nuevas aún deben obtenerse en CI y en la laptop.

No se copian interfaces, marcas o código de otros productos. Las referencias orientan diseño e ingeniería, no acreditan equivalencia ni compatibilidad CUDA.

### Recorrido de aceptación física (G3/G4/G5/G6)

Ejecutar con candidato del SHA exacto acreditado, cuenta LAB desechable y biblioteca seleccionada. Preservar el historial real. Reutilizar la campaña de [certificación física](CERTIFICATION_PHYSICAL.md), incluir la validación humana además de WebDriver.

| Paso | Acción | Condición observable |
|---|---|---|
| UX01 | Abrir sin modelo, teclado y click en Modelos | Enviar deshabilitado; CTA visible, borrador editable; no presupuesto ficticio. |
| UX02 | Pegar carpeta Unicode entre comillas y Enter | Escaneo explícito, lista con estados de admisión y tamaño; sin carga automática. |
| UX03 | Filtrar 21 archivos, incluir búsqueda sin coincidencias | Conteo, selección previamente confirmada conservada; referencia inválida no disponible para carga. |
| UX04 | Ajustes, Archivos, Carga; Escape | Foco en encabezado y regreso al invocador, controles accesibles. |
| UX05 | Probar 1366×768 y resolución real, temas y zoom 100/125/150/200% | Sin controles esenciales cortados; scroll vertical previsto; comprobar teclado, Narrator, alto contraste y DPI real. |
| UX06 | Cargar fixture A CPU, contexto 8192 | Estado real de hash, progreso indeterminado de inicio, Ready sólo al confirmar el backend. |
| UX07 | Mantener borrador, enviar y cancelar; completar otro turno | Presupuesto real, terminal confirmado y mensaje persistido; parcial no presentada como guardada. |
| UX08 | Abrir otro chat, volver, crear variante; A/B/A | Sin métricas de otro turno; historia intacta; versión de modelo explícita. |
| UX09 | Perfil GPU GTX1050 y generación real | Verificar evidencia de offload físico, contexto y presupuesto; jamás deducir de un selector. |
| UX10 | Guardado pendiente, caída, reinicio, offline y rollback | Estado honesto y recuperación; datos originales preservados; continuidad offline acreditada separadamente. |

Registro humano: tarea, éxito/fracaso, ayuda, tiempo, error/bloqueo, comentario, zoom/DPI/resolución y SHA candidato. Capturas sólo con datos sintéticos y sin chats personales. No etiquetar conformidad WCAG ni usabilidad excelente sin evaluación. Todos los pasos pendientes de evaluación humana física; algunos se cubren por E2E automatizado. Mantener G4 y G7 abiertos.

## MCF-UX-002 · Experiencia conversacional local — 15/12/2026

Se conserva OBSIDIAN PREMIUM; se reorganizan Biblioteca/Archivos/Carga/Ajustes, conversación y acciones por mensaje, temas, escalado, foco y estado distinguible. Selección de GGUF por lista filtrable, admite pegar rutas Windows entre comillas y Unicode; no inicia carga por seleccionar. Progreso nativo sólo cuantitativo durante hash, indeterminado durante otras etapas; presupuesto y métricas se reinician al cambiar conversación/modelo/turno; sin números ficticios. Sin dependencias residentes, permisos IPC ni cambios al motor.

**CI exacta de entrada MCF-KCP-006:** `b4c59a32193145e2c4edacd2592eb240912b18469bca78c2a7d9923c70764bef`, [Candidate 49593958302](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958302) (job 152718723185) y [Quality 49593958294](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958294) SUCCESS. 180 Python + 87 JS + 78 Rust + 1 CTest = **346 PASS**, 0 FAIL, 2 Rust ignored; WebView2 103/161/14 checks PASS (solapados), CPU GGUF 8192, instalación y reinicio PASS. [ZIP CPU](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958302/artifacts/16905454623) interno: 31,422,314 bytes, 61 archivos, SHA-256 `211d23ec6f1ccf1350ff13813f03523d3efed4f041fea02f3adf2b210b77cebb`. [Capturas nativas de esa revisión](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49593958302/artifacts/16906289540). No trasladar esta evidencia al nuevo SHA.

**Regresión local del incremento:** 95 JS PASS, 177 Python PASS / 3 SKIP Windows (180 ejecutadas), 0 FAIL. Los fixtures de DOM no equivalen a WebView2 ni IA real. La suite WebDriver existente se amplía para navegar las secciones, comprobar foco, filtrado sin cambio de identidad, progreso/contexto y ausencia de métricas obsoletas; el recorrido físico CPU/GPU comparte verificaciones de catálogo y presupuesto. La CI exacta de MCF-UX-002 se verificó posteriormente: 354 PASS, E2E 108/171/15 y CPU 8192 en el SHA `3b1e9f1eb85c842c4356ae523addcb004aa9775c503012263a6c180743d3f6b4`; consultar la evidencia de trazabilidad. **71.77% (2225/3100), 0/8 gates, NO-GO.** Mantener candidatos previos como evidencia histórica; exigir CI exacta de cualquier revisión posterior y aceptación física/humana.


## MCF-MEM-001 — memoria y conversación
Acceso en el lateral, vista exclusiva con retorno al chat, capacidad UTF-8, estado explícito, edición, borrado con confirmación; lectura/escritura real no simulada, foco en encabezado al abrir y en editor al terminar. No mover ni borrar conversaciones. Generación visible en encabezado abre opciones. En altura CSS <=480 se conserva título y CTA del primer inicio sin el párrafo redundante; el texto y selección de modelos siguen en biblioteca. Comprobar 200% nativo y captura de memoria en Windows, no sólo DOM simulado. Mantener tipografía, tema, colores y componentes propios.

### Recuperación focal MCF-DIR-RECOVERY-FINAL-001
Búsqueda y filtro de notas sin cambiar su instantánea, alcance por nota con explicación léxica, capacidad agregada y por nota, acción Recordar desde turnos del usuario que abre un borrador revisable sin guardar automáticamente, botón Restablecer generación sin alterar modelo ni contexto. El contador de notas del evento Budget se muestra en el pie. Probar estado vacío, ausencia de coincidencias, capacidad llena, foco, teclado y reflow nativo; fixtures DOM no certifican layout.
