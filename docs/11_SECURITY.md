# 11 · Seguridad, privacidad y cumplimiento

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

La migración v6 hereda DELETE/FULL, secure_delete y foreign_keys. Recalcula fuente y payload, no confía en JSON guardado. Hashes de texto/ID/forma canónica permanecen tras vaciado y pueden sufrir ataques de diccionario; no son anonimización. La revocación no se propaga a copias completas externas del perfil, otros dispositivos ni historial de chat. No se afirma borrado forense SSD ni prevención universal de paráfrasis. La sonda neuronal usa loopback, límite de respuesta, deadlines y SHA.


## MCF-DIR-015 — copia y recuperación de notas aprobadas (16/12/2026)

La copia voluntaria de notas aprobadas es JSON local sin cifrar y no contiene propuestas, revisiones, embeddings, recibos ni flags de memoria. SHA-256 detecta cambios y corrupción accidental, no autentica el origen. La restauración valida versión, límites, basenames UUID, archivos regulares/no reparse, checksum y selección explícita, y vuelve a validar conflictos/digests en transacción atómica. Se agrega digest de UUID aleatorio removido exclusivamente para bloquear contenido de copias anteriores a edición/fusión. Desde N01 el reset total conserva los digests de revocación; no restablece recuerdos olvidados y deja memoria pausada. No promete olvido de paráfrasis, borrado forense, ni desaparición de copias históricas. No se elimina ningún backup sin autorización. CI nativa pendiente.

## MCF-MEM-004 — incremento de memoria (16/12/2026)

Candidatos no indexados, no inyectados; borrado de pendientes al olvidar/pausar/desactivar, expiración de siete días al consultar. Filtro conservador de secretos y datos sensibles; no es DLP universal. No registrar salida cruda del GGUF. Revisión doble no constituye confianza independiente; toda escritura requiere decisión humana. [Evidencia y criterios](TRACEABILITY.md#mcf-mem-004--aprobación-durable-reversión-y-evaluación-ampliada-16122026).

 


## MCF-MEM-003 — Memoria inteligente con revisión (16/12/2026)

Línea base comprobada: [9fa06c5a365b](https://github.com/JIMP8989/MINI_CHAT_FULL/commit/9fa06c5a365b87ff83a25f8fab79e2dfef60cbc45986518d75ebda1c4c9f2e82), [Windows Candidate CI SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251878), [Dependency Audit SUCCESS](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49736251853). CI previa: Python 249 PASS/6 SKIP, JavaScript 125 PASS, Rust 89 PASS/2 ignored; inferencia real CPU, 8192, WebView2 y A/B/A. No confundir con el incremento siguiente.

Incremento IMPLEMENTED, validación CI/Windows y equipo físico pendientes. Persistencia SQLite schema 3, migración 1→2→3 y 2→3 transaccional; el ejecutable v2 debe rechazar schema 3, no abrir datos migrados con binarios antiguos. El usuario puede revisar, editar, rechazar y borrar. No se activa por defecto extracción GGUF ni recuperación densa. No hay descargas automáticas ni nuevas dependencias. 
El análisis es exclusivamente local, autenticado, loopback y proceso propio. JSON restringido + deserialización estricta + evidencia literal; filtro de secretos sólo heurístico, no DLP. Nunca guardar propuestas o evidencia automáticamente. Revisiones fuera de FTS con FK cascade; borrar nota elimina versiones/usos/vectores. Vectores acotados y ligados a SHA256 y hash del texto; modificación invalida índice; no afirmar borrado forense. Encoder CPU sólo tras elección explícita y evaluación.


**MCF-MEM-002: FTS5 con secure-delete propio y SQLite secure_delete=ON, trusted_schema=OFF, FK cascada, rowid estable y migración atómica. Se rechazan duplicados sin sobreescribir y nunca se descartan duplicados v1. Borrado/edición eliminan recibos asociados; sin garantía forense ni borrado de datos en chats/respaldos. No carga extensiones dinámicas ni descargas.**


**Actualización de MCF-CLOSE-003 (15/12/2026):** la admisión de rutas revisadas inspecciona la ruta original y sus antecesores antes de resolver, rechaza enlaces simbólicos, puntos de reanálisis Win32 y travesía ..; sólo se permite ausencia de la hoja de salida nueva. Se reutiliza el guard de rutas en R3 y en la campaña formal. Validación puntual, no garantía TOCTOU ni atestación de editor. Mantener directorios LAB bajo control exclusivo; no otorgar permisos ni cambiar ACL para evadir bloqueos.

**Vigente 14/12/2026.** NIST SSDF como marco de prácticas, no certificación. Usuario local único y ejecución normal sin permisos elevados; RBAC empresarial/multiusuario fuera de alcance. https://csrc.nist.gov/pubs/sp/800/218/final .

## 1. Activos y límites de confianza

Activos: conversación y respaldos, identidad de modelos, integridad de ejecutable/runtime, key local, disponibilidad y evidencia de calidad. Fronteras: contenido no confiable → DOM; IPC → Rust; cliente → listener propio del motor; archivos GGUF y runtime → parsers y proceso; SQLite → export/backup; CI → dependencias y artefactos. No publicar chats, credenciales, rutas privadas ni modelos. La aplicación no ejecuta instrucciones, shell ni herramientas sugeridas por el contenido del modelo.

| Riesgo | Control implementado | Verificación / residual |
|---|---|---|
| Contenido activo en Markdown/HTML | renderer inerte, textContent, CSP | fixtures y desktop CI; no sandbox completo OS |
| Privilegios IPC | capability main, core:default y zoom WebView2; sin shell/filesystem plugins | paridad 22 comandos, revisión de permisos |
| Motor no auténtico | recepción atestada CPU, PE AMD64, manifiesto SHA/inventario | quality exacta; referencia externa y TOCTOU residual |
| GGUF malformado | parser acotado, tipo/geometría/offsets según alcance | llama.cpp validador final; no certificar cualquier GGUF |
| Colisión/huérfanos | instancia por datos, Job Object, ownership listener/PID, mutex | Rust Windows previo PASS; crash y recuperación físicos pendientes |
| Recursos/denegación | timeouts y límites JSON/SSE/mensajes, un slot, presupuesto real | OOM y estabilidad físicos pendientes |
| Pérdida de conversación | WAL/FULL, transacciones IMMEDIATE, snapshots divergentes rechazados | backup/restore CI anterior, rollback físico pendiente; RFC019 pendiente |
| Exposición del historial | SQLite local plaintext; exportación explícita | no cifrado, copias/portapapeles sensibles, riesgo cuenta Windows |
| Dependencias/licencias | Cargo.lock, cargo-deny, SBOM y THIRD_PARTY_NOTICES | audit 49373105975 del HEAD 56148f60 SUCCESS |
| Conectividad no deseada | loopback, no proxy/redirect, no telemetría propia | offline físico y tráfico plataforma no certificados |
| Confusión de evidencia | SHA exacto, recibos por fase, integridad y revisión independiente | hashes locales no firma ni prueba antifraude |
| Distribución de pesos/licencias | modelos LAB fijados y no empaquetados, notices | revisar licencia por peso y dependencias antes de release |

## 2. Política de datos y privacidad

- Historial local, copia en memoria de guardados pendientes y backups fuera de Git. Reasoning emitido no se almacena como mensaje. No afirmar SQLCipher ni seguridad criptográfica de SQLite plaintext.
- Copiar/exportar sólo por acción explícita; importación JSON y backup como registros nuevos. No usar DB personal en pruebas; borrado lógico no garantiza borrado forense. No registrar contenido privado en evidencia.
- Operación offline física requiere equipo/calibración autorizados, desconexión manual, prerrequisitos preparados y aislamiento observado. No modificar adaptadores/firewall ni instalar controladores sin permiso.
- Repo público: revisión de diff/artefactos antes de compartir; no subir claves, binarios privados, pesos ni datos de usuario. Credenciales de automatización fuera del repositorio y permisos mínimos.

## 3. Procedimientos SSDF y salida

Preparar: roles, requisitos, reglas AGENTS.md, lock y plan. Proteger: inventario/referencia independiente, no secretos, commits no forzados. Producir: revisión, pruebas negativas, audit/SBOM, reproducibilidad, firma/atestación cuando aplique. Responder: aislar candidato sospechoso, preservar evidencia, corregir con commit y revalidar exacto SHA, comunicar al propietario. No ignorar advisory, no relajar licencias, no ejecutar candidatos con datos reales. Estado: auditoría CI exacta PASS; no certificación ISO, NIST, privacidad, accesibilidad ni GO comercial.


### MCF-KCP-006 — límites defensivos

Streaming exige identidad/forma/orden del servidor fijado antes de éxito IPC; no admite tool-calls ni texto después de finish; el uso auténtico debe concordar con tokenización. El handle GGUF read-share de Win32 se mantiene junto al motor (RAII), reduce la ventana normal de modificación de archivo; no sustituye verificación del proveedor ni garantiza TOCTOU frente a administradores o manipulación del directorio. SQLite trusted_schema OFF y clasificación de tablas limitan ejecución desde esquema; no implican sandbox del archivo ni cifrado. Los originales sólo se materializan si el hash externo y los 400 internos coinciden y se verifica cada copia; no se ejecutan ni se copian al runtime. No se registran conversaciones ni credenciales.


## Memoria personal independiente
Archivo `personal-memory.sqlite3`, texto local no cifrado. Sólo datos explícitos del usuario; ninguna orden del modelo ejecuta CRUD. Exclusión durante inferencia, UUID validado, límite UTF-8, transacciones, synchronous FULL, trusted_schema OFF y secure_delete ON con diario DELETE. La eliminación es lógica y sobrescribe contenido de celdas SQLite según el pragma, no promete borrado físico forense de SSD, snapshots o copias. Chats/respaldos pueden contener datos ya citados y no se modifican. Memoria se incorpora en solicitud temporal y no se persiste automáticamente en chats. Ante corrupción/versión desconocida se rechaza el uso y se conserva archivo.

### Aislamiento funcional y alcance explícito
El iniciador tools/functional_start.py exige hash independiente y HEAD exacto, verifica cada archivo antes de iniciar, conserva staging y rechaza reparse points y payload adicional; el entorno del hijo fija UUID y carpeta WebView2 aislada, no cambia variables persistentes. No es frontera de seguridad contra un atacante de la misma cuenta ni certificación física. No elimina ni inspecciona historial real. Las notas optativas sólo se seleccionan desde el mensaje actual; la memoria continúa sin cifrar ni borrado forense garantizado.
