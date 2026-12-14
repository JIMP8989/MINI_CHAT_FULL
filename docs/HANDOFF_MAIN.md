# Handoff — consolidación main de RC07 (13 diciembre 2026 local / 14 UTC)
El propietario ordenó consolidar en main. Esto es integración del código de desarrollo con historial preservado, no aceptación ni publicación. Baseline previa f7bff665515d98cd1770b60fa550d656a038a480e5806118dcdf6c8494d6fc59 (39 commits de PR).
## Evidencia exacta anterior a consolidación
- https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49208167204 : 32 Python, 18 JS, 47 Rust, 1 CTest PASS (98 activos), 1 ignored. Build Rust/Tauri Windows, C#, lock exacto, recepción atestada, CLI auténtica CPU, empaquetado y verificación ZIP PASS. E2E FAIL HTTP 500 al crear sesión (sin modelo). Workflow global FAIL.
- https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49208167204/artifacts/16716121439 : artefacto temporal de CI, ZIP interno 31,205,755 bytes / 60 archivos / SHA256 89e552f655e8bbbd509164feaf1b91549a09372a68cec8e02b2c2f49e1be73e7. No es release comercial. No inferencia real.
- https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49208012432 : SBOM PASS, cargo-deny FAIL (advisories, licenses), bans/sources ok. https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49208012432/artifacts/16715935853 : evidencia.
## Backlog de entrega (no cerrado)
P0 seguridad: RUSTSEC-2026-0459 / libsqlite3-sys 0.30.1, rusqlite 0.32.1 bundled. Upstream señala corrección en libsqlite3-sys 0.39.0 y rusqlite 0.41; revisar versión actual, actualizar y probar sin alterar controles. Resolver licencias restantes y avisos. No uso con datos reales.
P0 E2E: HTTP 500 POST /session; comprobar versiones Edge/WebView2/driver, capacidad W3C, trazas del driver; no marcar éxito con mock.
P0 G0-G2: construir revisión final, validar CLI/contratos y modelo auténtico 8192, prompt cercano a límite sin truncamiento, multi-turn y cancelación.
P0 G3-G6: compilar CUDA 12.x SM61, confirmar con herramientas de NVIDIA, validar hardware, recursos, cierre, instalación y offline; probar restauración y rollback de datos. G7 aceptación propietario.
P1: inventario GGUF persistente, validación tensorial, offload calibrado, diagnóstico, Markdown/export-import y accesibilidad. Consultar RC06/RC07 y trazabilidad.
Estado: 0/8 gates aceptados; NO-GO. Las nuevas modificaciones de consolidación requieren sus propios checks. No se habilita ni se modifica la protección de ramas mediante este commit.
## Referencias primarias para ejecución
https://www.pmi.org/learning/library/practical-guidance-11898
https://dora.dev/guides/dora-metrics/
https://csrc.nist.gov/pubs/sp/800/218/final
https://csrc.nist.gov/pubs/sp/800/218/a/final
https://owasp.org/projects/ASVS/
https://docs.github.com/en/actions/reference/security/secure-use
https://doc.rust-lang.org/cargo/commands/cargo-build.html
https://doc.rust-lang.org/stable/clippy/usage.html
https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines
https://peps.python.org/pep-0008/
https://learn.microsoft.com/en-us/dotnet/csharp/fundamentals/coding-style/coding-conventions
https://learn.microsoft.com/powershell/utility-modules/psscriptanalyzer/overview
https://sqlite.org/backup.html
https://v2.tauri.app/develop/tests/webdriver/
https://www.w3.org/TR/WCAG22/
https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
https://docs.nvidia.com/cuda/archive/12.9.0/cuda-toolkit-release-notes/
https://rustsec.org/advisories/RUSTSEC-2026-0459

## Consolidación definitiva — rama única
PR #2 fusionado preservando sus 10 commits y 20 rutas cambiadas; merge fff0a866a02e8fe3081c54b91e6498590545a61388ebd00831d7b4951ab2ed36. Se integran también avances posteriores hasta 5fbf1b7b6ded797fe5832e5118bedfb731c879c5fcdc6919427afa84e1b0b869. El manifiesto fija rusqlite 0.41.0 y lock revisado; quedan por verificar resultados de CI, auditoría, E2E y gates del nuevo HEAD. Se ordena sólo main. Limpieza puntual limitada a las referencias ya integradas, con comprobación de ancestros y protección contra actualizaciones concurrentes; eliminación pendiente de confirmación remota. Workflow histórico de reparación conservado como texto no ejecutable.

### Limpieza verificada
GitHub Actions 49213231840 / job 151397595549: SUCCESS. Las referencias implementation/mcf-dir-001-e2e-diagnostics e implementation/mini-chat-rc01 se eliminaron después de comprobar su integración y sus SHA esperados. Git confirmó `PASS: main is the sole remote branch`; consulta posterior de la API devolvió exclusivamente main. Se retira el workflow puntual de limpieza de la rama activa, conservándolo en historial Git. No se modificó protección de ramas ni se borró historial. La orden vigente prohíbe crear ramas adicionales. Evidencia: https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49213231840

## Corte SDLC vigente
Corte 13 diciembre 2026 local (14 UTC en Actions). Código auditado: 54ba123e2b818c205f668df6ecbe26baca711f6d059487414ff9618141c10ee1. Revisión previa fff0a866a02e8fe3081c54b91e6498590545a61388ebd00831d7b4951ab2ed36, run 49212862676: 121 PASS (50 Python, 22 JS, 48 Rust, 1 CTest), 1 Rust ignored; build/C#/runtime atestado/CLI/ZIP PASS; E2E FAIL HTTP 500 DevToolsActivePort file doesn't exist. Edge/driver/WebView2 158.0.4370.61; causa raíz no establecida. Run 49212862712 audit y SBOM PASS. Run 49213663556 HEAD auditado: Python/SDLC, JS y Rust success; build/E2E no concluidos al corte. Run 49213663558: locked graph success, auditoría en curso.
Madurez provisional 66.13%; metodología, 19 filas y ruta en TRACEABILITY.md. 0/8 gates. Prioridad CI exacto, DevToolsActivePort, CPU auténtico, Pascal y recuperación. Sólo main.

## Actualización de evidencia posterior al corte inicial
Para el código 54ba123e2b818c205f668df6ecbe26baca711f6d059487414ff9618141c10ee1, run 49213663556/job 151398984289 concluyó: 57 Python +22 JS +51 Rust +1 CTest = **131 PASS**, 1 Rust ignored, 0 fallos en esas suites. Las tres pruebas portable JSON v1 pasaron. Build desktop, C#, recepción/atestación CPU, CLI y paquete PASS. E2E global FAIL: HTTP 500 session not created: DevToolsActivePort file doesn't exist. ZIP interno 31,275,830 bytes, 61 archivos, SHA256 f0eec900bee89d29d9234a0cebeadfd9c0892a9ef9a6f6762f835cd9931c651e, MATCH, publisher_verified=false; artefacto temporal 16718207831. Run 49213663558/job 151398984382 concluyó SUCCESS (lock/SBOM/policy). No inferencia GGUF auténtica ni aceptación física. Los resultados citados corresponden al código auditado, no a la ejecución completa del commit documental posterior. La valoración 66.13% no cambia: las pruebas nuevas confirman grado focal, no validación integrada. 0/8 gates aceptados.

## MCF-FS-001 — avance consolidado
Entrada `7f6c212583ba2bf07db2f1a8143c68d9ee0f5e036bbc39bdaf7ee0c8598b443f`; únicamente main, historial preservado. Ver corte detallado y runs en TRACEABILITY.md, referencias y elección de modelos en REUSE_ENGINEERING.md. Cambios: script Pascal reparado y lock; pin Windows 2022 y diagnóstico de ventana/sesión; prueba de GGUF CPU oficial en CI con límite 8192; instalación exacta no destructiva y E2E IPC/JSON; SHA-256 local del modelo y licencia declarada, cálculo fuera del hilo UI, estimación densa Granite. Las pruebas Linux focales no certifican la aplicación. CI exacto de los nuevos commits debe concluir; no lanzar en producción. Prioridad restante: validar E2E y contrato con evidencia real, CUDA12/SM61/GTX1050, ciclo completo, offline físico, rollback y propietario. No descargar pesos en el equipo del propietario.

### Resultado posterior MCF-FS-001
Run 49218931935 de ac46c858: CPU_LAB_PASS real, 8192 tokens/1 slot y 8144 tokens de entrada medidos sin truncamiento; quality 49218931913 SUCCESS. Madurez provisional 67.74% por R09 (25→50). Ventana Tauri abre; sesión aún falla por EdgeDriver 158 frente a WebView2 131 en win22. Resolver versión/Authenticode oficial en CI, repetir E2E, validar exacto HEAD, GPU y aceptación. 0/8 gates aceptados. Ver TRACEABILITY.md.

### Corte de traspaso posterior MCF-FS-001
Madurez provisional vigente **68.55%**, 2125/3100 (+2.42 pp sobre 66.13%), 0/8 gates aceptados. Run 49219299063: 142 pruebas PASS, 1 Rust ignored; CPU_LAB_PASS repetido, instalación del ZIP exacto y preservación de destino PASS; E2E FAIL por versión del driver. Revisión de código 94e4c2c37b3739458efc54e29a8dfff965d30844073b1976fdeff4a348d44fd5 implementa la adquisición oficial firmada del driver compatible; runs 49220115061/49220115109 pendientes al corte. No equivale a certificación del HEAD ni a rollback/validación física. Siguiente paso: concluir E2E, ciclo real, CUDA SM61 y hardware, instalación offline/rollback y aceptación. Ver evidencia detallada en TRACEABILITY.md.

### MCF-FS-002 — corte de avance
Entrada 016e9f731e53f907935c2381d4aeda1033b60254a5383ffd2309ff72263fc932. Run exacto 49220723863: 145 PASS +1 ignored, tercera inferencia GGUF CPU 8192 auténtica, ZIP e instalación PASS, audit 49220723687 SUCCESS. **Sesión W3C y versión WebView2/EdgeDriver ahora PASS**; falta documento de app y controles (#prompt HTTP 404). No cambiar políticas del sistema. Corrección 05119f301abd3233b8366dced042b39e9b13bc78e9fcecead86a508a582c9005: protocolo producción y espera de documento local; CI 49223530520 pendiente. Incremento de suite: backup/recuperación, recarga, frontera contextual, medición real UI y perfil de KV GPU explícito. 68.55%, 0/8 aceptados, NO-GO. El hardware HP OMEN sigue pendiente; sólo ejecutar pruebas LAB autorizadas con modelo y binarios verificados.

### MCF-FS-002 — evidencia posterior
Run 49223530520: **150 PASS**, 1 ignored, CPU 8192 auténtico, build y paquete PASS; auditoría 49223530452 SUCCESS. La sesión W3C y el documento local cargan, 15 verificaciones nativas UI/IPC/JSON PASS. El bloqueo actual está reducido a historial no interactuable (HTTP 400); se corrige el layout lateral y se conserva clic real con observación de geometría. Madurez provisional **70.16%** (2175/3100), +1.61 pp esta campaña, 0/8 gates aceptados. Contratos de tokens/telemetría y build SM61 refinados; cancelación, backups, E2E completo, CUDA y físico pendientes de ejecución exacta. NO-GO.

### MCF-UX-001 — OBSIDIAN PREMIUM
Incremento de frontend sobre 1de841e039c0bf7ac18ee0f8adc62232ed065ac6f4a95f2c4108c1b824b3c994: interfaz conversacional como vista inicial; biblioteca y parámetros avanzados bajo demanda; navegación plegable, historial accesible, acciones secundarias agrupadas, tokens semánticos en oscuro/claro, estados del motor derivados de fase existente, scroll respetuoso y coalescencia de streaming por fotograma con flush terminal; Markdown inline inerte. Sin nuevas dependencias ni cambios de IPC, runtime, base o lock. 27 pruebas JavaScript PASS en Linux y sintaxis JS/Python PASS; E2E nativo nuevo y capturas requieren ejecución Windows. Madurez de partida 70.16% (no elevar sin evidencia exacta); 0/8 gates aceptados. Prioridad: CI exacto, defecto de sesión/control E2E si persiste, validación de modelo y recursos, accesibilidad real, SM61 físico, instalación offline/rollback y aceptación.

### MCF-CLOSE-004 — traspaso actualizado
Revisión exacta `1de841e039c0bf7ac18ee0f8adc62232ed065ac6f4a95f2c4108c1b824b3c994`; CI 49224787860: **155 PASS**, 1 ignored, build e instalación CPU PASS y CPU_LAB_PASS 8192/1 slot con 8144 tokens de entrada. Quality 49224787852 SUCCESS. Sesión WebDriver, documento y clic nativo del historial PASS; 20 verificaciones de la app real aprobadas. Nuevo fallo: aserción de preservación de backup que compara JSON serializado. La corrección concurrente se conserva y se refuerza en el arnés para exigir contenido real de cuatro conversaciones con IDs independientes, incluyendo ambos originales; CI de la corrección pendiente. No sustituir W3C por servidor de automatización en la app ni cambiar el motor, SQLite o el supervisor existentes. Ruta vigente AC01–AC14 en TRACEABILITY.md, con AC02a (infraestructura) separado de AC02b (E2E integrado) y AC12a (staging) de AC12b (offline/rollback). Madurez **70.16%**, 0/8 gates aceptados; NO-GO. CUDA SM61 y HP OMEN, alternancia A/B, cierre abrupto, reinicio nativo, offline/rollback, aceptación final pendientes hasta evidencia.

### MCF-BE-001 — prevalidación y errores recuperables
Entrada exacta `1c3c7ab670ca7c10b8798e60573a248c5420187ed59f25579ee835f4f9247f5b`, única rama main. Run de auditoría [49226774645](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49226774645) SUCCESS; candidate [49226774601](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49226774601) observado en curso, Python/JS/Rust PASS y build Windows pendiente al corte. Sin trasladar esos PASS al cambio nuevo.
- Prevalidar modelo, contexto, SHA y runtime antes de detener el motor anterior; conservar exclusión y un único motor, sin prometer rollback automático si el nuevo inicio falla.
- Clasificar rechazos de entrada/contexto antes de generación como recuperables. Fallos de motor/contrato/transporte/stream y cancelación descargan; interfaz consulta current_model (health y listener propio) y conserva el contrato de historial sin guardar parciales.
- E2E auténtico ampliado: selección obsoleta conserva modelo, rechazo de contexto preserva mismo SHA y permite una generación posterior sin recarga; cancelación sigue descargando. Fronteras unitarias 8143/8144/8145 con salida 16 y margen 32.
- LAB Linux sobre archivos del cambio: 75 Python PASS/1 SKIP Windows, 27 JS PASS, sintaxis JS/Python y SDLC 19/19 estructural PASS; GCC C11 / G++ C++20 con advertencias como errores y prueba nativa de cabecera PASS. Rust y WebView2 NO EJECUTADOS localmente (toolchain y Windows ausentes); CI exacto debe probar el nuevo código y el arnés. Sin cambio de lockfiles ni de runtime. Madurez documental 70.16%, 0/8 gates aceptados, NO-GO; no aumentar hasta evidencia.
- Referencias: https://docs.rs/tokio/latest/tokio/task/fn.spawn_blocking.html (tareas bloqueantes no abortables una vez iniciadas; huella y cancelación cooperativa); https://github.com/ggml-org/llama.cpp/tree/b13171/tools/server (contratos pinned); https://docs.nvidia.com/datacenter/tesla/drivers/latest/cuda-toolkit-driver-and-architecture-matrix.html (CUDA 12.x, Pascal). No cambiar la arquitectura por recomendaciones genéricas.

### MCF-BE-001 — CI de entrada completo y diagnóstico LAB
Baseline 1c3c7ab670ca7c10b8798e60573a248c5420187ed59f25579ee835f4f9247f5b: run 49226774601 y audit 49226774645 SUCCESS; 161 PASS, 1 ignored, 30 E2E no-model y 48 E2E GGUF PASS. Preservación de originales/copia, dos turnos CPU 8192, recarga y cancelación reales. R02 pasa 50→75 con dicha evidencia focal, 2225/3100 = 71.77% (+1.61 pp); no equivale a aceptación. 0/8 gates aceptados; NO-GO. Ver TRACEABILITY.md. Nuevo código de preservación de motor en 9f60526170b5549c86a66db7c4d9ed7a05171733c29bfb7b26b15933476b8a2f requiere sus propios runs 49228331175/49228331309 (en curso al corte).
Diagnósticos: benchmark usa el mismo contrato auténtico /props, plantilla/tokenización, usage y SSE de probe_contract, sin iniciar un motor ni descargas; rechaza conteos contradictorios o eventos incoherentes. capacity.py aporta screening F16 CPU/híbrido con entradas explícitas, RAM/commit/VRAM y pesos/ubicación KV separados; check_model.py informa tamaño almacenado de tensores por bloque. No extrapolar a GTX1050, no usar VRAM nominal como libre. Local Linux: 86 Python PASS/1 SKIP Windows, 29 JS PASS tras integrar el avance UX concurrente f5e5a12c12397e4e60d5ea4496d995af31213b246a675811513bd3b0ba947343, compileall y SDLC estructural PASS. No son benchmarks reales. Falta CI exacto, persistencia catálogo, integración Rust del planificador, GPU física, A/B, reinicio, offline/rollback y aceptación.
