# Manual desde cero | RC03
## Preparación
Windows 11 x64, 16 GiB y GTX1050 4 GiB objetivo. Obtener GGUF instruct de origen y licencia conocidos, contexto nativo ≥8192. Runtime CPU oficial verificado. Los archivos Git son fuente, no EXE. Seguir 13_DEPLOYMENT.md para construir. No cuenta ni API de pago en operación.
## Primera sesión
Abrir EXE construido. Modelos→carpeta→Explorar→elegir GGUF suficiente→8192→CPU→Cargar. Encabezado debe confirmar contexto. Escribir mensaje; Enter envía, Shift+Enter nueva línea. Budget mide entrada y reserva al enviar, no caracteres. Detener cancela; recargar y pulsar Reintentar turno si incompleto. Nuevo chat conserva anteriores. Tema persistente; búsqueda títulos recientes; copiar; eliminar con confirmación.
## GPU y recursos
Primero CPU. GPU solo runtime compatible CUDA12 Pascal, capas manuales, F16 base, Q8 experimental. Actualizar memoria muestra RAM; inspect_hardware.ps1 inventario opcional de VRAM. Desconocido no es 4 GiB libres. Si no cabe, modelo menor o CPU, no reducir 8192.
## Datos
SQLite local no cifrado; evitar secretos si no se acepta riesgo. Cerrar antes de copiar carpeta datos. No compartir DB ni logs privados. Conservar instalación anterior y respaldos. No borrar pesos automáticamente.
## FAQ
¿8192 palabras? No: tokens totales incluyendo plantilla, entrada, salida. ¿No aparece modelo? revisar carpeta no recursiva y metadata. ¿No carga? revisar runtime, RAM, contexto y licencia. ¿No hay tok/s UI? métrica real pendiente. ¿Lista para instalar? No, candidato fuente hasta gates.

## RC04 — cambios de operación
1. Preparar runtime con manifiesto independiente (ver Deployment), en carpeta nueva. Sin runtime-manifest.json verificado no carga. 2. Abrir una sola instancia por directorio de datos. 3. Seleccionar GGUF: tooltip muestra geometría disponible, sin inferir valores faltantes. 4. Enviar: al final se informa TTFT desde POST hasta primer texto o reasoning, tiempo total, tokens del servidor si disponibles y tasa extremo a extremo. No confundir con velocidad de decodificación. 5. Si falla guardado final: Reintentar guardado, copiar texto o descartar cambio no guardado con confirmación. Navegación bloqueada hasta resolver. 6. Si falla esquema SQLite: conservar DB, no reinicializar ni borrar. Historial v1 compatible, WAL FULL; backup con app cerrada. 7. GPU: revisar objeto sm_61, luego prueba autorizada; presencia estática no acredita compatibilidad.

## RC05
Busca título o texto en historial (búsqueda literal, sin indexación avanzada); usa Anterior/Siguiente. Respaldar historial crea una copia local independiente cuya ruta aparece en estado; no restaura automáticamente. Duplicar conserva original. Copiar Markdown utiliza portapapeles. Respuestas completas se renderizan como Markdown básico inerte, código copiable. Estimar CPU/F16 muestra presupuesto orientativo, no garantía. No activar GPU experimental sin validar hardware. Para construir ZIP consultar README y RC05_ENGINEERING.md.

## RC06
Para recuperar backup pulsa Recuperar respaldo como copias, selecciona archivo y confirma: importa nuevas conversaciones, no sustituye la base activa. Renombrar modifica título. Ramificar último turno o Editar último turno en rama guarda una copia y conserva original; pulsa Reintentar turno para inferir. Guarda/recupera ajustes explícitos sin autocarga. Muestreo vacío conserva defaults del servidor. Medir VRAM NVIDIA consulta NVML si disponible, si no indica desconocido. Runtime requiere referencia separada runtime/trusted/CPU o GPU en minúsculas (.json), generada por staging o recepción. El ZIP candidato no certifica inferencia.

## RC07 — versiones conservadas
`install_candidate.ps1` requiere ZIP, hash exterior obtenido de evidencia independiente y carpeta nueva. No sustituye una instalación. Para volver a una versión previa, cierra el producto y abre la carpeta anterior sólo si su esquema de datos es compatible; conserva un backup. El staging no certifica rollback de bases activas.

### Intercambio local de conversaciones (JSON v1)
Copia una conversación guardada como JSON con el botón correspondiente. Para recuperarla, abre Importar conversación JSON, pega el contenido y confirma. Se crea una conversación con ID nuevo; no se reemplazan registros. Límite de entrada 2 MiB y cuerpo almacenado 1 MiB. El portapapeles contiene texto privado: controla dónde lo pegas. La aceptación de escritorio requiere prueba real.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Procedimiento vigente desde cero
1. Preparar Windows LAB y carpeta nueva; obtener candidato autorizado, verificar SHA exterior y manifest. No sustituir instalación ni copiar chats privados.
2. Abrir app con runtime CPU verificado. Modelos → carpeta GGUF → Explorar → elegir elegible → 8192 → CPU/capas 0/F16 → Cargar. Exigir confirmación real de header.
3. Enviar pregunta breve, observar Budget, texto, final y métricas; segundo turno. Probar Detener; recargar/reintentar si incompleto. No afirmar velocidad si usage falta.
4. Historial: buscar título/texto, páginas, abrir, renombrar, duplicar/ramificar. Copiar Markdown/JSON explícitamente; pegar JSON, confirmar copia y limpiar panel. El portapapeles contiene datos privados.
5. Respaldar desde UI; conservar copia; recuperar como nuevos chats. Probar Unicode y reinicio con datos ficticios.
6. GPU sólo con SM61 verificado y aprobación física, observar VRAM libre y elegir capas explícitas. No asumir 4 GB libres ni bajar contexto. CPU alternativo.
7. Cerrar, comprobar procesos propios, conservar candidato anterior y respaldo. Reportar SHA, perfil y mensaje sin datos privados.
Guía de código y aceptación; no prueba ejecutada en laptop. No instalar drivers ni modificar PATH global sin aprobación.

### Calibración física LAB (no automática)
Usar la misma prueba `scripts/run_e2e.ps1` con ejecutable candidato verificado, drivers compatibles y GGUF local identificado, cuenta descartable sin conversaciones reales y `-IsolatedLab`. El perfil CPU fija cero capas y F16. Para GPU, indicar explícitamente el perfil, cantidad de capas y, sólo para una variante experimental, el switch QuantKv; registrar el resultado con Evidence en un archivo nuevo. No hay barrido automático ni instalación de drivers/pesos. Comparar ejecuciones secuenciales del mismo modelo, contexto 8192 y perfil, comenzando por CPU. Las lecturas de memoria del harness son instantáneas globales del dispositivo/sistema, no máximos ni memoria exclusiva del proceso; la tasa reportada por UI es extremo a extremo, no decodificación pura. GPU solicitada no demuestra CUDA ejecutado. El resultado sólo cuenta como validación física tras contrastar el dispositivo y SM61 con la evidencia real del equipo.
