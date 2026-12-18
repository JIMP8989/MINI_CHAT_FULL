# 16 · Manual de usuario y administrador — desde cero

## Ordenar fuentes con Qwen3 (experimental)

1. Busca la carpeta local que contiene Qwen3-Embedding-0.6B-Q8_0.gguf y qwen3-reranker-0.6b-q8_0.gguf. Las revisiones admitidas figuran en docs/TRACEABILITY.md. El programa no descarga modelos.
2. Antes de cargar el modelo de chat, abre Fuentes locales, selecciona archivos de texto y busca términos. Si ya tienes un modelo cargado, pulsa Descargar de memoria. Tus archivos se conservan.
3. Con al menos dos coincidencias aparece Ordenar con Qwen3. Esta acción usa CPU y vuelve a leer los pesos para verificar su identidad. Puedes detenerla. Si falla se conserva la búsqueda léxica.
4. Revisa los fragmentos, escribe tu pregunta e insértalos en el borrador. Carga el modelo de chat para enviar. Los nombres, huellas y fragmentos enviados se guardan con el mensaje. El orden no acredita veracidad.

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

En Memoria, guardar una nota manual aprobada como «Mi laptop tiene 16 GB de RAM.»; abrir Verificar una afirmación y escribir una afirmación de gramática reconocida. Soporte es evidencia de las notas, no verdad del mundo. UNKNOWN no es refutación. El vaciado conserva digests y bloquea restauración de notas olvidadas. Copias y conversaciones siguen en disco.


## MCF-DIR-015 — copia y recuperación de notas aprobadas (16/12/2026)

En **Memoria personal → Copias de notas aprobadas**, pulsa Crear copia. Buscar copias lista las existentes; selecciona la deseada y pulsa Revisar notas recuperables. Marca únicamente las notas que deseas recuperar y pulsa Recuperar selección. Las notas vigentes/modificadas, duplicadas y olvidadas identificables se omiten. No se activa la memoria ni se alteran conversaciones. Una copia anterior al borrado total puede contener recuerdos eliminados; no los selecciones si deseas mantenerlos olvidados. Copias JSON de texto sin cifrar en el directorio de datos locales de la aplicación (normalmente `%LOCALAPPDATA%\io.nexusagent.minichat\backups` en Windows; el perfil LAB usa su directorio aislado), con nombres `memory-UUID.json`. Puedes copiar estos archivos a un medio privado y volver a colocarlos en esa carpeta; no incluyen revisiones, propuestas, modelos, configuración ni conversaciones. No se eliminan automáticamente al olvidar datos. Conserva tus archivos privados. Pendiente de CI nativa del incremento.

## MCF-MEM-004 — incremento de memoria (16/12/2026)

Activar análisis local sólo si desea propuestas. Revisar pendiente, editar, comparar, guardar o descartar; Cancelar edición devuelve la propuesta a pendientes sin guardarla. Actualizar comprueba su vigencia; los borradores persistentes vencen después de siete días. Pausar o desactivar el origen de una propuesta retira su borrador no aprobado sin perder notas aprobadas. Usar Revisiones → Restaurar esta versión para intercambiar la activa y una anterior; eliminar para olvidar. La capa semántica sigue opcional. [Evidencia y criterios](TRACEABILITY.md#mcf-mem-004--aprobación-durable-reversión-y-evaluación-ampliada-16122026).

 


## MCF-MEM-003 — Memoria inteligente con revisión (16/12/2026)

Línea base comprobada: [9fa06c5a365b](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/9fa06c5a365b87ff83a25f8fab79e2dfef60cbc45986518d75ebda1c4c9f2e82), [Windows Candidate CI SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251878), [Dependency Audit SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251853). CI previa: Python 249 PASS/6 SKIP, JavaScript 125 PASS, Rust 89 PASS/2 ignored; inferencia real CPU, 8192, WebView2 y A/B/A. No confundir con el incremento siguiente.

Incremento IMPLEMENTED, validación CI/Windows y equipo físico pendientes. Persistencia SQLite schema 3, migración 1→2→3 y 2→3 transaccional; el ejecutable v2 debe rechazar schema 3, no abrir datos migrados con binarios antiguos. El usuario puede revisar, editar, rechazar y borrar. No se activa por defecto extracción GGUF ni recuperación densa. No hay descargas automáticas ni nuevas dependencias. 
En Memoria, activa opcionalmente 'Análisis con el modelo local'. Después de guardar una respuesta, revisa propuesta y evidencia; guarda sólo si correcta. Comparar con GGUF no aplica cambios. 'Guardar como revisión' conserva anterior fuera de recuperación; puedes borrarla. Eliminar la nota borra todas sus versiones y vectores. Para encoder opcional, selecciona un archivo E5 GGUF 384d local; si no supera evaluación sigue FTS5. Desactivar borra índice sin borrar notas. Al cambiar modelo de chat el encoder se descarga; requiere reactivación explícita. Ninguna descarga automática.


**14/12/2026.** MINI CHAT FULL 0.1.0 es candidato portable de ingeniería. No usar conversaciones reales ni publicar hasta aceptación. Requiere Windows x64/WebView2 y runtime validado. Modelos GGUF se obtienen de forma separada y explícita; no incluye pesos en Git ni los descarga automáticamente.

## 1. Preparar e iniciar (administrador LAB)

1. Obtener ZIP revisado, SHA exterior de evidencia independiente, confirmar revisión y licencias. Ver 13_DEPLOYMENT.md. Los archivos de Git son fuente; no abrir ejecutables no verificados.
2. Preparar en directorio nuevo sin sustituir instalación. El script install_candidate.ps1 exige ZIP, hash y destino nuevo; no activa ni borra versiones.
3. Abrir mini-chat-full.exe en la cuenta LAB desechable con WebView2 y runtime CPU verificado; no abrir una segunda instancia sobre datos iguales. Abrir sólo candidato con autorización.
4. Disponer de GGUF local de origen/licencia conocidos y contexto nativo >=8192; no modificar ni mover pesos. CPU primero. El perfil GPU requiere build Pascal compatible y verificación física separada.

## 2. Primera conversación

1. Pulsar **Modelos y ajustes**. Escribir carpeta existente y **Explorar**. Elegir GGUF elegible; revisar nombre, tamaño, cuantización y licencia declarada. Referencia reciente es histórico, no carga automática.
2. Seleccionar contexto 8192 (mínimo), CPU, perfil sin offload. Pulsar **Cargar modelo**; esperar header Motor listo y contexto confirmado. Si candidato es rechazado, verificar estado anterior.
3. Volver al chat; escribir pregunta breve. Enter envía, Shift+Enter inserta línea; no enviar automáticamente una sugerencia. Budget muestra entrada real y salida máxima. No significa 8192 palabras.
4. Esperar texto, métricas y **Respuesta guardada**. TTFT y tok/s son observados en cada inferencia real, no promesas. Hacer segundo turno; la respuesta de longitud límite se señala.
5. **Detener** solicita cancelación. Esperar reconciliación; si motor se descargó, recargar y pulsar **Reintentar turno**, sin volver a duplicar el mensaje. Una respuesta parcial no es guardada.

## 3. Historial, edición y recuperación

- Nuevo chat no borra anteriores. Buscar título o contenido, navegar páginas y abrir registro. Renombrar o borrar sólo mediante acciones explícitas.
- Editar un turno en rama o generar variante conserva original, crea nueva conversación. Duplicar no modifica original. Copiar Markdown/código/JSON envía información al portapapeles únicamente a petición.
- Importar JSON: pegar versión 1 y confirmar copia; se genera otro UUID. Si formato o límite no son válidos, no se modifica historial. Límite entrada 2 MiB, cuerpo 1 MiB.
- Respaldar crea copia SQLite online. Recuperar respaldo como copias importa nuevos registros; no restaura por sobrescritura.
- Si aparece guardado no confirmado: mantener app abierta, copiar texto si lo desea, reintentar guardado o recuperar última versión confirmada siguiendo indicaciones. **No se garantiza recuperar la copia en memoria tras cerrar/crash**. Cuando falla sólo la lista de historial, el guardado confirmado sigue siendo válido; volver a buscar.

## 4. Modelos, GPU, recursos y preferencias

Modelo reciente: elegir referencia, volver a explorar y validar; nunca carga sólo por aparecer en lista. Descargar libera motor. CPU y GPU son perfiles independientes; modo híbrido manual, capas solicitadas y KV F16 base (Q8 experimental). Medir memoria actualiza RAM/commit y VRAM NVML si existe; nominal no es libre. Estimación F16 no garantiza carga. Si no cabe, usar modelo menor o CPU; no bajar ventana bajo 8192. Ajustes avanzados de muestreo vacíos conservan defaults. Preferencias se guardan explícitamente sin cargar modelos.

Tema claro/oscuro, zoom nativo 100–200%, sidebar plegable, teclado y acciones bajo demanda. Narrator, DPI y conformidad completa aún requieren validación humana.

## 5. FAQ y privacidad

| Pregunta | Respuesta |
|---|---|
| ¿Puede operar sin Internet? | diseño local; CI muestra inferencia auténtica, certificación offline física aún pendiente; preparar WebView2 y runtime por separado |
| ¿Todos los GGUF caben? | no; validar metadata, memoria y perfil, el motor admite o rechaza |
| ¿Por qué no guarda? | distinguir error de transacción y refresh secundario; recuperar/reintentar, no cerrar con copia pendiente |
| ¿Dónde quedan los chats? | app-local-data de Tauri, history.sqlite3 plaintext; no cifrado; respaldos sensibles |
| ¿Puede usar herramientas o agentes? | no, fuera del alcance |
| ¿Está lista comercialmente? | no; 0/8 gates aceptados |
| ¿Cómo actualizar/volver atrás? | preparar nueva carpeta y candidato compatible, backup verificado, cerrar app, no sobrescribir datos; rollback físico por certificar |

No compartir DB, copias, portapapeles ni logs con información privada. No manipular datos de producción, pesos ni instalación anterior sin permiso. Consultar 14_RUNBOOKS.md para incidencias y CERTIFICATION_PHYSICAL.md para pruebas del propietario.

### Sugerencia de capas GPU (MCF-KCP-001)
En Modelos y ajustes: selecciona un GGUF, GPU, KV F16, conserva contexto 8192 o mayor si es admitido. Abre Memoria y diagnóstico y pulsa Estimar memoria. Si se muestra candidato, Usar capas sugeridas modifica únicamente el número solicitado; no inicia ni guarda el perfil. Puedes revisar el cálculo y cargar explícitamente. Si cambia modelo, carpeta, contexto, capas, KV o estado del motor, se invalida el resultado. La VRAM disponible cambia con otros procesos; una sugerencia no garantiza carga, velocidad ni ejecución física.

## Fuentes locales y perfiles de generación
En el chat, abre Fuentes locales; elige hasta 8 archivos de texto UTF-8 (256 KiB por archivo y 1 MiB en total). Escribe una consulta, pulsa Buscar, revisa los extractos; escribe tu pregunta en el borrador y pulsa Insertar extractos en borrador. Puedes editarlos antes de enviar. Si los envías, se guardan en el historial normal y pueden formar parte de copias y exportaciones. Quitar archivos no elimina extractos ya insertados o mensajes guardados. Los archivos permanecen en RAM hasta cambiar de conversación o enviar. No acepta PDF/Office ni realiza OCR. La búsqueda léxica no garantiza comprensión semántica ni citas verdaderas. En Modelos → Rendimiento y generación avanzada, selecciona un perfil y pulsa Aplicar perfil: cambia sólo parámetros de muestreo, no el modelo ni contexto o GPU.


## 6. Memoria personal (MCF-MEM-002)

1. En el menú lateral, abre **Memoria personal**. No necesitas haber cargado un modelo.
2. Escribe una nota — p. ej. «Prefiero respuestas en español y ejemplos Python» — y pulsa **Guardar nota**. Se muestra sólo después de confirmarse el commit local.
3. Puedes editar/eliminar cada nota, pausar todas sin borrarlas, reactivarlas o borrarlas todas (la memoria queda pausada). Si la operación no se confirma, actualiza antes de continuar; no pierdas tu borrador.
4. Abre una nueva conversación, selecciona otro GGUF o reinicia la app. Las notas siguen en `personal-memory.sqlite3`, dentro de los datos locales de Tauri. No se copian a modelos ni respaldos de historial.
5. Máximo 2000 notas / 524288 bytes UTF-8 totales / 1024 por nota. Categoría, importancia y alcance por recuerdo. La app prioriza notas marcadas y coincidencias FTS5, máximo 32 candidatas, y sólo las incluye si la plantilla/tokenizador real confirma hasta 600 tokens de memoria y el total cabe con salida y margen. El pie del chat muestra recuerdos y tokens usados; no recorta el historial.
6. El borrado no elimina texto que aparezca en conversaciones, exportaciones o copias antiguas; tampoco equivale a eliminación forense. Evita guardar secretos. La memoria no está cifrada.
7. **Generación** abre los ajustes de muestreo: Precisión/Equilibrado/Creativo, temperatura, salida máxima, Top P, Top K, Min P, Repeat penalty y semilla. Guarda los ajustes explícitamente. Restablecer generación recupera los controles predeterminados de muestreo sin cambiar modelo, GPU ni contexto. Contexto, capas GPU y KV son ajustes de carga y se validan por separado.

Esta revisión debe probarse con un candidato compilado del SHA nuevo; un EXE previo no implementa la memoria descrita.

8. Busca notas por texto o relevancia FTS5, filtra por categoría y revisa similares; para fusionar, edita la nota principal con el texto definitivo, busca similares y confirma la eliminación de la segunda. Recordar o las sugerencias opt-in preparan un borrador: revisa texto, categoría, importancia y alcance antes de guardar. Nada se memoriza automáticamente. Consulta Recuerdos usados recientemente para ver los recibos, que se eliminan al borrar o cambiar el texto. Antes de abrir tus datos normales con el candidato v2, prueba el LAB y conserva deliberadamente copia previa de personal-memory.sqlite3 con la app cerrada; no abras v2 con un binario anterior.
9. Para probar el candidato en tu cuenta habitual sin tocar datos normales, consulta [perfil funcional](R8_FUNCTIONAL_PROFILE.md). No abras un candidato anterior para acreditar estas funciones.
