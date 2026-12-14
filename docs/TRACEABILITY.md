# Trazabilidad RC06
19 requisitos; 22 historias; 22 casos QA; 8 gates. Fuente != validación. Evidencia por commit en QA.

| Requisito | Historia | Caso | Gate | Fuente | Estado |
|---|---|---|---|---|---|
| R01 | US01 | T01 | G1 | src-tauri/src/gguf.rs | SOURCE |
| R02 | US02 | T02 | G5 | src-tauri/src/main.rs | SOURCE |
| R03 | US03 | T03 | G2 | src-tauri/src/gguf.rs | SOURCE |
| R04 | US04, US21 | T04, T21 | G1 | frontend/stream.js | SOURCE |
| R05 | US05 | T05 | G2 | src-tauri/src/context.rs | SOURCE |
| R06 | US06, US20 | T06, T20 | G4 | frontend/app.js | SOURCE |
| R07 | US07, US22 | T07, T22 | G4 | src-tauri/src/storage.rs | SOURCE |
| R08 | US08 | T08 | G6 | src-tauri/src/engine.rs | PARTIAL |
| R09 | US09 | T09 | G3 | scripts/build_engine.ps1 | PARTIAL |
| R10 | US10 | T10 | G4 | frontend/index.html | SOURCE |
| R11 | US11 | T11 | G3 | src-tauri/src/gpu_probe.rs | PARTIAL |
| R12 | US12 | T12 | G6 | tools/verify_runtime.py | SOURCE |
| R13 | US13 | T13 | G4 | src-tauri/src/storage.rs | SOURCE |
| R14 | US14 | T14 | G3 | src-tauri/src/engine.rs | PARTIAL |
| R15 | US15 | T15 | G6 | tools/package_release.py | PARTIAL |
| R16 | US16 | T16 | G4 | frontend/renderer.js | PARTIAL |
| R17 | US17 | T17 | G5 | src-tauri/src/process.rs | PARTIAL |
| R18 | US18 | T18 | G6 | src-tauri/src/runtime_integrity.rs | PARTIAL |
| R19 | US19 | T19 | G3 | src-tauri/src/memory_planner.rs | PARTIAL |

# Madurez de ingeniería y ruta crítica — corte 13/12/2026
Corte 13 diciembre 2026 local (14 UTC en Actions). Código auditado: 54ba123e2b818c205f668df6ecbe26baca711f6d059487414ff9618141c10ee1. Revisión previa fff0a866a02e8fe3081c54b91e6498590545a61388ebd00831d7b4951ab2ed36, run 49212862676: 121 PASS (50 Python, 22 JS, 48 Rust, 1 CTest), 1 Rust ignored; build/C#/runtime atestado/CLI/ZIP PASS; E2E FAIL HTTP 500 DevToolsActivePort file doesn't exist. Edge/driver/WebView2 158.0.4370.61; causa raíz no establecida. Run 49212862712 audit y SBOM PASS. Run 49213663556 HEAD auditado: Python/SDLC, JS y Rust success; build/E2E no concluidos al corte. Run 49213663558: locked graph success, auditoría en curso.

## Método provisional
19 requisitos existentes; peso P0=2, P1=1. Escala ordinal: 0 sin evidencia; 25 fuente parcial con carencia central; 50 mecanismo principal en fuente pero validación focal insuficiente o parte relevante pendiente; 75 pruebas focales relevantes aprobadas en revisión identificada y mecanismo principal disponible, falta validación integrada/física; 100 requisito validado integralmente y aceptado. Los grados son juicio de ingeniería sustentado, no esfuerzo medido ni probabilidad. No hay 100 mientras falte aceptación. Los pesos y la escala son decisión provisional de esta auditoría, no ratificados por propietario.
| ID | Prioridad | Peso | Grado % | Fundamento |
|---|---|---:|---:|---|
| R01 | P0 | 2 | 75 | metadata y rechazo probados; persistencia P14 pendiente |
| R02 | P0 | 2 | 50 | mutex/slot en fuente; alternancia real no demostrada |
| R03 | P0 | 2 | 75 | admisión y perfil 8K probados; props real pendiente |
| R04 | P0 | 2 | 75 | sincronización terminal y SSE probados; desktop pendiente |
| R05 | P0 | 2 | 75 | aritmética y fronteras probadas; prompt real pendiente |
| R06 | P0 | 2 | 75 | cancelación por UUID y guardado idempotente probados; E2E pendiente |
| R07 | P0 | 2 | 75 | SQLite, backup e importación probados; reinicio UI pendiente |
| R08 | P0 | 2 | 50 | loopback y cliente sin proxy; desconexión física pendiente |
| R09 | P0 | 2 | 50 | CPU GGUF real 8192 repetida en CI; SM61/GTX1050 pendientes |
| R10 | P0 | 2 | 75 | 20 checks nativos UI/IPC aprobados; historial interactuable; integral pendiente |
| R11 | P1 | 1 | 75 | validaciones NVML sintéticas; medición física pendiente |
| R12 | P1 | 1 | 75 | inventario, hash, PE probados |
| R13 | P1 | 1 | 75 | búsqueda y paginación SQLite probadas |
| R14 | P1 | 1 | 75 | métricas sintéticas probadas; generación real pendiente |
| R15 | P1 | 1 | 75 | ZIP MATCH, instalación Windows y preservación de destino existente probadas; rollback completo pendiente |
| R16 | P1 | 1 | 75 | renderer probado; JSON v1 incorporado y etapa Rust HEAD PASS; UI pendiente |
| R17 | P0 | 2 | 75 | Job Object y Drop probados Windows; crash físico pendiente |
| R18 | P0 | 2 | 75 | audit, SBOM, atestación e integridad previos PASS; release pendiente |
| R19 | P1 | 1 | 75 | cálculo CPU F16/GQA probado; calibración pendiente |
Suma ponderada vigente 2175/3100 = **70.16%** (+1.61 pp en MCF-FS-002; +4.03 pp respecto de 66.13% al inicio de MCF-FS-001). No es avance comercial exacto. Gates aceptados 0/8 (0%), documentos presentes 16/16 (100% presencia, no homologación), rama única 1/1 (100%). Fuente asociada 19/19, no requisitos terminados. Actualización documental no incrementa puntuación.

## Ruta crítica de dependencias vigente — MCF-CLOSE-004 (sin duraciones medidas; no CPM temporal)
El grafo separa habilitación de infraestructura, verificación focal, integración y aceptación del candidato. No se exige cerrar un gate para empezar otro trabajo independiente. Cada resultado se ata al SHA completo de Git (repositorio con formato de objetos SHA-256) y a hashes de artefactos distintos del commit. Congelar por SHA de main para ejecutar certificación, sin ramas adicionales; si cambia código de producto, revalidar el candidato.

| WBS | Predecesor | Trabajo P0 salvo indicación | Evidencia de salida |
|---|---|---|---|
| AC01 | — | CI, lock, auditoría/SBOM, build Windows | logs y artefactos exactos; base G0 |
| AC02a | AC01 | sesión W3C, versión/ventana, documento real, geometría e interacción | PASS de infraestructura, no G4 completo |
| AC03 | AC01 | runtime CPU atestado e IPC/contratos reales, tokenizer, plantilla, autorización local, streaming | contrato reproducible G1 |
| AC04 | AC03 | GGUF LAB fijado; 8K/1 slot, entrada medida próxima al límite, overflow, cancelación y recuperación | muestra CPU G2 en CI |
| AC05 | AC01 | CUDA12, 61-real, inspección SASS/DLL, SHA/licencias | build estático, no G3 físico |
| AC06 | AC03 | catálogo persistente de referencias, revalidación GGUF y modelos A/B elegibles; identidad/licencia/hash | catálogo reiniciable, no carga automática |
| AC07 | AC02a | UX, historial, navegación, búsqueda, accesibilidad, estados y exportación/importación | E2E focal sin modelo y geometría real |
| AC08 | AC03 | supervisor Windows existente, cierre abrupto auténtico, cambio A/B y recuperación ante fallo | prueba de PID propio y ausencia de huérfanos, G5 focal |
| AC09 | AC01 | SQLite existente, prueba de reinicio nativo, backup/restauración no destructiva, integridad | originales y copias verificadas, G5 focal |
| AC10 | AC04,AC05,AC06 | HP OMEN real; perfil CPU independiente y GPU con contexto fijo 8192, barrido acotado, métricas y estabilidad | GTX1050, RAM/VRAM, TTFT y tok/s medidos; G3 |
| AC11 | AC03,AC05 | diagnóstico y planificación de memoria, parámetros conservadores, límites verificables | errores/OOM explícitos, sin truncar ni degradar en silencio |
| AC12a | AC01,AC03 | staging candidato Windows CPU, CUDA opcional verificado cuando disponible, WebView2 prerequisite offline, manifiesto/SBOM/licencias | ZIP válido y ruta nueva; no G6 completo |
| AC02b | AC02a,AC04,AC06,AC07,AC08,AC09,AC12a | E2E integral sobre app instalada, con/sin GGUF auténtico y datos LAB, pruebas de teclado, cancelación, alternancia, reinicio | G4 y evidencia integrada G5 |
| AC12b | AC08,AC09,AC10,AC11,AC12a,AC02b | candidato final integrado, pruebas desconectadas, instalación y rollback LAB no destructivos | G6; confirmar preexistencia o instalador offline de WebView2 |
| AC13 | AC12b | certificar exacto SHA, repetir G0-G6 sobre revisión y entorno aplicables | informes completos, ninguna excepción oculta |
| AC14 | AC13 | aceptación explícita del propietario | G7; GO sólo con los ocho gates aceptados |

AC02a, AC03, AC05 y AC09 avanzan en paralelo después de AC01. AC02b no bloquea las pruebas focales de AC08/09; su aceptación integral sí depende de ellas. AC05 requiere infraestructura CUDA12, AC10 y cierre AC12b requieren el entorno físico autorizado; no descargar pesos ni instalar software físico sin autorización. P14 catálogo, P15 planner, P16 diagnóstico y P22 rollback permanecen pendientes hasta evidencia. No hay justificación para migrar el provider E2E funcional o bajar versiones de SQLite; conservar el arnés W3C real y la arquitectura existente. No usar métricas de GTX1650/RTX como sustituto de GTX1050; 8192 es el contexto mínimo por slot, no una exigencia de 16384 ni offload total. Predefinir con propietario umbrales de TTFT, tok/s, temperatura sostenida, RAM/VRAM y duración de estabilidad antes de aceptación de rendimiento; no inventar mediciones ni CPM/holgura sin duraciones. Referencias https://www.nasa.gov/reference/6-2-requirements-management/ ; https://dora.dev/guides/dora-metrics/ .

## Actualización de evidencia posterior al corte inicial
Para el código 54ba123e2b818c205f668df6ecbe26baca711f6d059487414ff9618141c10ee1, run 49213663556/job 151398984289 concluyó: 57 Python +22 JS +51 Rust +1 CTest = **131 PASS**, 1 Rust ignored, 0 fallos en esas suites. Las tres pruebas portable JSON v1 pasaron. Build desktop, C#, recepción/atestación CPU, CLI y paquete PASS. E2E global FAIL: HTTP 500 session not created: DevToolsActivePort file doesn't exist. ZIP interno 31,275,830 bytes, 61 archivos, SHA256 f0eec900bee89d29d9234a0cebeadfd9c0892a9ef9a6f6762f835cd9931c651e, MATCH, publisher_verified=false; artefacto temporal 16718207831. Run 49213663558/job 151398984382 concluyó SUCCESS (lock/SBOM/policy). No inferencia GGUF auténtica ni aceptación física. Los resultados citados corresponden al código auditado, no a la ejecución completa del commit documental posterior. La valoración 66.13% no cambia: las pruebas nuevas confirman grado focal, no validación integrada. 0/8 gates aceptados.

## MCF-FS-001 — incremento de ingeniería (evidencia parcial)
Entrada exacta: `7f6c212583ba2bf07db2f1a8143c68d9ee0f5e036bbc39bdaf7ee0c8598b443f`. Revalidada API: única rama main. Runs exactos 49214876356 (57 Python, 22 JS, 51 Rust, 1 CTest PASS, 1 Rust ignored; E2E FAIL), 49214876294 (audit/SBOM PASS). Se confirma runner `windows-2025-vs2026` y el defecto textual de `scripts/build_engine.ps1`.
- `d4b11a563089e3eabbc325f424c42931794344d75cd4c1c2f23adbc5f3c37981`: repara construcción Pascal, lock y Release. CI 49218493340 ya pasó parser PowerShell; SM61 real pendiente.
- `cd7ef3a40ffdba5d24267a39d001d239fe54dad549706eef81ff9142f2e579dd`: Windows 2022, diagnóstico de arranque y W3C; quality 49218493484 SUCCESS. E2E sigue pendiente de conclusión.
- `ac46c85862496549d72793fe3a3251811edb42391c6ff0cf442c8e0866c99319`: añade prueba CPU con GGUF oficial (sin modelo de producción), tokenización real casi límite y comprobación del uso; run 49218931935 en curso al corte.
- `d293fb0ed288a4e1503a0f38b05c9f3d5a2a6ed8a4b53da7c80fc99de44fcaf8`: instalación de ZIP exacto en LAB, rechazo de colisión, IPC/JSON no destructivo y SQLite en tareas bloqueantes; 49219299063 en curso al corte.
- Este incremento añade identidad SHA-256 observada del GGUF seleccionado, licencia declarada (no certificada), estimación Granite densa y auditoría estructural de fixture. Sus pruebas Rust y Windows requieren ejecución en CI de la revisión resultante.
Local Linux: 68 pruebas Python ejecutadas (67 PASS, 1 SKIP por instalación Windows); 22 Node PASS; compilación C11/C++20 con -Wall -Wextra -Werror y prueba nativa de cabecera PASS; SDLC 16 familias y 19 requisitos PASS estructural. El lock no cambió. Estas pruebas no son E2E, CUDA ni aceptación física.
La escala de 66.13% (2050/3100) se mantiene por falta de evidencia de grado superior en los requisitos. No se transfieren PASS entre revisiones de forma automática ni se cuentan implementaciones nuevas como integración probada. G0–G7 abiertos, 0/8 aceptados. NO-GO comercial. Recalcular al concluir los runs exactos; actualizar el handoff con estado real, no estimación de métricas.

### Evidencia auténtica posterior — revisión ac46c85862496549d72793fe3a3251811edb42391c6ff0cf442c8e0866c99319
CI 49218931935 / job 151415791308: build Windows, scripts, pruebas, CLI, paquete y `CPU_LAB_PASS`; quality 49218931913 SUCCESS. GGUF Qwen oficial SHA256 `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`. 1 slot, 8192 tokens, prompt cercano al límite 8144, máximo salida 16 y margen 32; usage real 8144 entrada / 3 salida, fin stop. TTFT 38.218 s, tiempo extremo a extremo 38.312 s; carga 0.734 s; prompt corto 41 entrada / 3 salida, TTFT 0.109 s, total 0.140 s. Son muestras del runner Windows CI, no de HP OMEN ni benchmark reproducido tres veces.
En 49218493340 y 49218931935 el arranque directo confirmó la ventana real en 261 ms y 255 ms respectivamente; el fallo pasó a incompatibilidad explícita: EdgeDriver 158 frente a WebView2 131.0.2903.86 sobre windows-2022. Se implementa selección del driver oficial por versión WebView2 y firma Authenticode Microsoft, exclusivamente en CI LAB; resultado E2E pendiente. No se instala ni degrada el runtime WebView2 del propietario.
Revaloración puntual R09 de 25 a 50 por inferencia CPU auténtica con 8K, sin SM61 ni GPU física: +50 ponderados, 2100/3100 = **67.74%** madurez provisional de ingeniería. R03/R04/R05 siguen 75, R10 sigue 50: falta integración/aceptación. La evidencia física y exacta de los commits posteriores permanece pendiente. 0/8 gates aceptados, NO-GO.

### Evidencia posterior — revisión d293fb0ed288a4e1503a0f38b05c9f3d5a2a6ed8a4b53da7c80fc99de44fcaf8
Run [49219299063](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49219299063), job 151416972569, concluyó: 68 Python +22 JS +51 Rust +1 CTest = 142 PASS, 1 Rust ignored; compilación Windows, .NET, CLI CPU, ZIP y verificación de instalación PASS. Candidato ZIP interno 61 archivos, SHA256 `fb3409ab4c27a8858c0bf933846ddecc3f1f2fb28c53421722807f21f152a767`, MATCH, publisher_verified=false, artefacto temporal 16721030262. Instalación en ruta nueva: STAGED_NEW_VERSION; prueba negativa: EXISTING_VERSION_PRESERVED. No activación, rollback integral ni restauración física certificados.
CPU_LAB_PASS repetido, artefacto 16720561538: 8192 contexto, 1 slot, 8144 entrada/3 salida cercanos al límite; TTFT corto 0.172 s, total 0.203 s; TTFT casi límite 59.953 s, total 60.032 s; carga 0.813 s. Medidas del runner, no HP OMEN. E2E FAIL por EdgeDriver 158/WebView2 131, ventana real en 252 ms. R15 sube de 50 a 75 por prueba focal real del mecanismo de paquete e instalación con preservación; R09 permanece 50. Madurez provisional **68.55%** (2125/3100, +2.42 pp). G0–G7 abiertos; 0/8 aceptados.
La revisión de corrección del driver `94e4c2c37b3739458efc54e29a8dfff965d30844073b1976fdeff4a348d44fd5` tiene run [49220115061](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49220115061) y audit [49220115109](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49220115109) aún en curso al registrar este corte; no declarar E2E PASS ni certificar el candidato del nuevo HEAD. El avance anterior está vinculado a sus revisiones exactas.

## MCF-FS-002 — nuevo diagnóstico y refinamiento
Entrada exacta `016e9f731e53f907935c2381d4aeda1033b60254a5383ffd2309ff72263fc932`. Run 49220723863/job 151421499573: 68 Python + 22 JS + 54 Rust + 1 CTest = **145 PASS**, 1 Rust ignored; Windows build/CLI/ZIP/instalación PASS, CPU_LAB_PASS por tercera vez en la campaña. Contexto 8192, un slot, prompt real 8144; TTFT corto 0.297 s, al límite 93.328 s, carga 0.859 s. Audit 49220723687 SUCCESS. ZIP exacto MATCH SHA256 `c53af1cf0b8dbf8d7ee2b1fd8adbd05018cb58e9b3125e1c7c4952686f57f3d5`, artefacto temporal 16721292044. No trasladar resultados a otro código.
El driver Microsoft firmado 131.0.2903.86 coincide con WebView2; ventana confirmada 258 ms y W3C session PASS, browserName webview2. **Fallo posterior** HTTP 404 no such element #prompt. El run 49220115061 tuvo el mismo fallo DOM y una descarga GGUF truncada por timeout, no un fallo de inferencia. No atribuir la causa a elevación/modo navegador sin evidencia.
Revisión `05119f301abd3233b8366dced042b39e9b13bc78e9fcecead86a508a582c9005`: custom-protocol de producción explícito, opciones nativas, selección estricta del documento local, diagnóstico de readiness y descarga con presupuesto acotado ampliado; smoke precedente a contrato CPU. CI 49223530520 y audit 49223530452 en curso al corte.
El incremento posterior extiende la misma suite con backup SQLite y restauración como copias, 2 turnos reales, recarga de modelo y rechazo excedente, métricas de UI, observaciones de RAM/VRAM y selección opt-in F16/Q8_0 GPU, evidencia JSON exclusiva. Las pruebas de control de harness son locales, **no sustituye** E2E ni prueba GPU. 73 Python locales (72 PASS, 1 SKIP instalación Windows) y 22 Node PASS; Cargo.lock intacto. Madurez conservadora **68.55%**, no se incrementa R10 hasta resultado real del documento y controles. Gates aceptados 0/8, NO-GO.

### Refinamiento de inferencia y Pascal (pendiente CI exacto)
Contratos del runtime de producción: comprobación de usage contra tokenización real y presupuesto, rechazo de finalización duplicada y de respuesta sin usage; telemetría de decodificación opcional validada contra tiempos y conteo del motor, separada de la tasa extremo a extremo. Probe local añade repetición explícita con mediana sin caché del prompt (máximo cinco muestras), sin descargar ni lanzar procesos adicionales. CMake GPU usa compilador CUDA12 comprobado, tests/ejemplos desactivados, verifica cache 61-real; cuobjdump se restringe al backend GGML CUDA exacto y no certifica ejecución. Perfil GPU exige capas positivas. 75 tests Python locales (74 PASS, 1 SKIP Windows), 22 Node PASS; tres regresiones Rust nuevas pendientes CI. Sin cambio de grado hasta evidencia real.


### Evidencia real de documento y controles — revisión 05119f301abd3233b8366dced042b39e9b13bc78e9fcecead86a508a582c9005
Run [49223530520](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49223530520), job 151430447787: 73 Python +22 JS +54 Rust +1 CTest = **150 PASS**, 1 Rust ignored; build Windows, CLI, empaquetado, instalación y CPU_LAB_PASS. Quality 49223530452 SUCCESS. CPU 8192/1 slot, entrada 8144/salida 3, TTFT corto 0.156 s y al límite 40.000 s, carga 0.594 s. W3C y readiness local reales PASS. 15 checks aprobados: prompt/controles, contexto, tema, nueva conversación, backup UI, IPC e importación/exportación real JSON Unicode/copia independiente/rechazo. E2E FAIL posterior al clic de conversación (HTTP 400 element not interactable). Corrección de la hipótesis de nav colapsado: el sidebar permite scroll, historial tiene altura mínima y el test verifica geometría antes de clic nativo. No reemplazar por click JS. R10 pasa 50→75 por evidencia focal nativa (peso 2, +50 ponderados), **2175/3100 = 70.16%**. El gate G4 y los demás siguen abiertos; 0/8 aceptados.
El siguiente incremento añade también prueba real de cancelación tras presupuesto in-budget, rechazo sin guardar respuesta parcial y cierre del motor. No declarar resultado hasta CI.

### MCF-CLOSE-004 — actualización real de CI y cierre del fallo de geometría
Revisión exacta `1de841e039c0bf7ac18ee0f8adc62232ed065ac6f4a95f2c4108c1b824b3c994` (Git SHA-256), run [49224787860](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49224787860)/job 151434484306: **155 PASS** (75 Python, 22 Node, 57 Rust, 1 CTest), 1 Rust ignored; build, packaging, staging CPU y contrato real CPU PASS. Quality [49224787852](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49224787852) SUCCESS. CPU_LAB_PASS: 8192/1 slot, 8144 tokens de entrada/3 salida, carga 0.672 s, TTFT corto 0.328 s, TTFT al límite 94.437 s (runner CI, no HP OMEN). ZIP SHA-256 `a0dd88170b2bd98476559eec07a04fcabfadc45172090fcfdb6a65bc01b65219`, no release comercial. W3C y documento real PASS; 20 checks nativos incluyendo geometría (historial 128px, botón 41px, viewport 749px), clic real, contenido inerte, dos copias de historial, backup listado e importado. El fallo se desplazó a `native_backup_original_preserved`: la prueba comparaba JSON serializado, sensible al orden de claves. La actualización concurrente de main corrige la comparación; el incremento focal exige comparación estructural de todos los mensajes en cuatro IDs distintos, incluyendo los dos originales; regresión local cubre reordenación de claves, ausencia de originales, duplicados, alteración y reordenación de mensajes. Veredicto Windows aún pendiente, no afirmar preservación integrada hasta ejecución de la corrección. 76 pruebas Python locales (75 PASS, 1 SKIP instalación Windows), 27 Node PASS tras conservar OBSIDIAN PREMIUM; SDLC estructural PASS.
Cálculo vigente: 12 P0 + 7 P1 = 31 unidades de peso; 3 P0 al 50, 9 P0 y 7 P1 al 75. `(3*2*50 + 9*2*75 + 7*75)/(31*100) = 2175/3100`, **70.16%**; media simple 71.05% no es la escala ponderada. 0/8 gates aceptados, NO-GO. No incrementar madurez por corregir el arnés o redactar la ruta.

### MCF-BE-001 — resultado de CI de la baseline de entrada
La revisión exacta `1c3c7ab670ca7c10b8798e60573a248c5420187ed59f25579ee835f4f9247f5b` concluyó satisfactoriamente en [run 49226774601](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49226774601), job 151440956432, y [audit 49226774645](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49226774645). **161 PASS** (76 Python, 27 Node, 57 Rust, 1 CTest), 1 Rust ignored; build Windows, C#, CLI, paquete y staging no destructivo PASS. ZIP interno 31,342,391 bytes, SHA-256 `6698e0d1c1b06b0910e41200d05ec3be5210caa83635b4e044cabcfe825ea726`, MATCH; artefacto temporal 16722973615. E2E sin modelo **30 checks PASS**; E2E real modelo LAB **48 checks PASS**, incluyendo los dos originales y copias independientes, dos respuestas, recarga del mismo GGUF, rechazo de contexto y cancelación. Los 30 checks comunes no deben contarse como 78 requisitos distintos. Evidencia desktop 16724225638, CPU 16724006884.
CPU LAB Qwen SHA `74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db`, 8192/1 slot, carga 0.687 s; corto 41+3 tokens, TTFT 0.312 s, total 0.343 s; frontera 8144+3 tokens, TTFT 93.953 s, total 94.047 s. Tasa extremo a extremo 8.746 y 0.0319 tok/s; decode desconocido. No es HP OMEN ni velocidad representativa del equipo. E2E UI real: TTFT 459/213 ms, 8/10 tokens, 13.33/21.74 tok/s extremo a extremo en dos turnos de CI.
Revaloración conservadora R02 (modelo único) 50→75, +50 ponderados por descarga/recarga real del mismo modelo con un slot y cancelación acreditadas, aún sin alternancia auténtica A/B ni cierre abrupto. R08 y R09 permanecen al 50, otros 17 al 75. Suma **2225/3100 = 71.77%**, +1.61 pp. No se atribuye al nuevo código sin ejecución. G0–G7 no aceptados (0/8); el candidato de entrada sí superó las etapas de laboratorio indicadas. AC02b integral y AC08/09 aún requieren A/B, reinicio, cierre abrupto y aceptación. G3 y AC10 hardware físico; AC12b prueba offline/rollback; AC13/14 candidato exacto y propietario. NO-GO.

### Diagnósticos de rendimiento de MCF-BE-001
Se conserva el motor fijado; herramientas LAB independientes comparten parser SSE/contrato real y requieren uso correlacionado en el benchmark de servidor. Se añade estimación F16 híbrida explícita separando RAM, commit y VRAM libre observada, presupuestos de pesos y capas KV indicados, sin asumir distribución por número de capas. El auditor GGUF informa bytes almacenados por bloques de tensor reconocidos y fuera de bloque, no residencia VRAM. Reservas de ejemplo son hipótesis, no umbrales térmicos o certificación. R19 no aumenta por estos cálculos sintéticos; falta calibración GPU física y planificación integrada en Rust. Referencia NVML: https://docs.nvidia.com/deploy/nvml-api/latest/api/group__nvmlDeviceQueries.html .

### MCF-BE-001 — primer cambio de motor validado
Revisión `9f60526170b5549c86a66db7c4d9ed7a05171733c29bfb7b26b15933476b8a2f`: [candidate 49228331175](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49228331175), job 151445993015 SUCCESS y [audit 49228331309](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49228331309) SUCCESS. 76 Python +27 Node +58 Rust +1 CTest = 162 PASS, 1 Rust ignored. Desktop sin modelo 31 PASS y desktop GGUF auténtico 53 PASS; pruebas nuevas current_model vacío, selección inválida preserva modelo, rechazo contextual preserva, no recarga y generación recuperada sin recargar PASS. Candidato ZIP interno 31,351,666 bytes, SHA-256 `dc39a1629dd3861831f7713d4d3211621bc88af5ca807e0c8fa65859c4ea264a`, MATCH, staging y colisión preservada PASS. CPU contrato 8192 real, 8144+3, TTFT corto/al límite 0.297/93.344 s; tasas extremo a extremo 8.721/0.0321 tok/s en CI, no HP OMEN. La mejora refuerza grados 75 de R02/R05/R06; no incrementar por encima sin aceptación. 71.77%, 0/8 gates aceptados.

### MCF-BE-001 — alternancia LAB A/B/A
Se fija segunda cuantización GGUF Qwen 0.5B oficial (Q4_0) independientemente de Q4_K_M; fuente: https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/commit/6dd44a1fb35d11b5d1b28902876ce3cc9e882d0e y puntero LFS https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/raw/main/qwen2.5-0.5b-instruct-q4_0.gguf. CI valida tamaño y SHA de cada variante. El desktop E2E exige identidad distinta, 8192 efectivos, generación real en B y retorno a A, ambas referencias ready y conservación de los dos historiales originales. Misma familia/arquitectura, no dos familias ni prueba física. No acredita ausencia de huérfanos, reinicio, G5 ni avance por sí solo; pendiente CI del commit exacto.

Reinicio nativo CI: tras el cierre de la sesión A/B/A, una sesión WebDriver nueva ejecuta el mismo candidato sin modelos y verifica por UUID/digest los cuatro chats LAB (sin registrar su texto) y las dos referencias listadas, sin carga automática. No borra ni altera SQLite; pendiente ejecución exacta. No equivale a terminación abrupta ni rollback entre versiones.

Prueba Win32 adicional de Job Object: fixture de propietario explícito y descartable crea un miembro mediante el supervisor real; el test obtiene handle sólo de sincronización/consulta antes de terminar abruptamente su propio Child y confirma que el miembro se vuelve señalizado. No finaliza PIDs ajenos ni toca procesos de usuario. El fixture auxiliar queda ignorado en el listado normal y se ejecuta exclusivamente mediante su prueba supervisora. Es evidencia del mecanismo OS, no de caída completa de la aplicación/llama-server; pendiente Windows CI.


### Corte MCF-BE-001 — evidencia y continuidad
- Revisión `46b4f5d32735ee2f8b0b9a0e51b981575119ac10edbd77cf110788074cb5adb1`: [candidate 49229074125](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49229074125) job 151448460066 SUCCESS; audit 49229074091 SUCCESS. 87 Python +29 JS +58 Rust +1 CTest = **175 PASS**, 1 Rust ignored. Desktop sin modelo 35 checks PASS y GGUF auténtico 64 checks PASS; en ambas sesiones el subensayo de matriz responsive quedó BLOCKED (no identificación inequívoca de ventana); no constituye aceptación integral. Candidato ZIP interno SHA-256 `0f6e66be3fa8b772dec47ccafb3e06fae632d14ae2e85522f91059030a6b34c0`, 31,353,861 bytes MATCH, instalación no destructiva PASS. CPU 8192/1 slot, 8144+3 tokens uso real, carga 0.609 s, TTFT corto 0.171 s, cercano al límite 67.422 s, tasas extremo a extremo 14.778/0.0444 tok/s, decode no observado. CI no representa la HP OMEN.
- `d93ed3fc5784`: catálogo persistente, audit SUCCESS y Rust tests SUCCESS; E2E completo pendiente al corte.
- `47c28cb38735`: directorio tensorial y planner F16; audit SUCCESS y Rust tests SUCCESS; E2E completo pendiente al corte.
- `a551b4de949a`: segunda variante oficial Qwen Q4_0 fijada y arnés A/B/A real; CI 49231066201 pendiente al corte.
- `4b7fe2fb92db`: reinicio real y comprobación estructural de cuatro chats sintéticos mediante UUID/digest y dos referencias GGUF; CI 49231297344 pendiente al corte.
- `41e8e464a34b`: prueba OS de terminación abrupta de propietario sintético mediante Job Object y observación de handle del miembro propio; CI 49231493438 pendiente al corte.
- Madurez acreditada conservadora **71.77% (2225/3100)**, +1.61 pp desde 70.16%; **0/8 aceptados, NO-GO**. No subir por cambios no ejecutados ni transferir PASS entre revisiones. Pendiente G3/AC05/AC10 CUDA Pascal y HP OMEN reales; AC08 caída auténtica de llama-server y aplicación, AC12b ensayo desconectado/rollback binario y datos entre candidatos, G7 aceptación del propietario. Cierre de CI exacta, sin nuevas ramas ni cambios a runtime/lock requeridos.

### MCF-UX-001 — evidencia exacta y rediseño de experiencia
Revisión `465257f0291dcebe8cf42ebad878139c9fa21fb90723d90c54a73efb56a4b050`, candidate 49314552029 SUCCESS, audit 49314551987 SUCCESS. 189 pruebas focales (92 Python +29 Node +67 Rust +1 CTest), 2 Rust ignored; 49 checks nativos sin modelo, 85 con GGUF auténtico y 11 reinicio PASS; alternancia A/B/A e identidad, 5 tamaños de ventana y preservación de catálogo/chats comprobados. Fortalece R02/R06/R07/R10/R13/R16 ya graduados 75; no constituye aceptación G4/G5/G7 ni habilita GPU física. Conserva 17 requisitos al 75 y R08/R09 al 50: **2225/3100 = 71.77%**; no inflar por conteo de pruebas. Incremento frontend OBSIDIAN PREMIUM: auditoría visual de PNG real y 10 heurísticas, rediseño, zoom nativo acotado, nuevas pruebas UX y captura real en CI. Ver docs/12_QA.md. Pendientes ejecución del nuevo SHA, comprobación iterativa de capturas, validación humana de usabilidad, Narrator/DPI/contraste alto, física HP OMEN, offline/rollback y G7. Sin nuevas ramas ni dependencias.

### MCF-UX-E2E-SIM — recuperación de guardado

`tests/test_ux_simulation.cjs` (27 escenarios de DOM/IPC simulados) enlaza el mandato de prevención de pérdida, control del usuario, estados fieles, modelos, reflow lógico y operaciones conversacionales con el código real. Dos defectos detectados en la baseline `e57094533621` fueron corregidos: bloqueo/reintento o borrador recuperable cuando la escritura inicial no se confirma; presentación Markdown aunque la persistencia terminal no se confirme. El harness no reemplaza pruebas físicas ni nativas. 61 JS + 23 Python focalizadas PASS en local; requisitos de aceptación y nueva CI separados.


## MCF-CLOSE-003 — physical campaign automation
Implementation increment only, not evidence of physical execution. Nine named entry points in scripts/certification and tools/certification, with shared evidence contract, pinned model/candidate identities, strict phase policy and no network modification. See [CERTIFICATION_PHYSICAL.md](CERTIFICATION_PHYSICAL.md). G0–G7 remain open for independent exact-candidate acceptance. AC01–AC14/weighted maturity unchanged until new evidence is accepted. Python unit tests exercise malformed, missing, inconsistent and tampered receipts, context and structural SQLite comparison; Windows CI parses PowerShell recursively and runs certification Plan/CI in NOT_RUN physical scope. Physical CUDA, runtime memory, crash/orphan, offline, rollback and owner acceptance remain to be executed on isolated HP OMEN.

### UX-003 — paridad de tareas y control contextual

Inspección de evidencia nativa real `49352657202/16792760707`: detectados CTA recortado a zoom 200% y foco doble, y fallo de habilitación de envío tras clear. Composer compacto, sincronización de edición y borrado por teclado, selección reciente automática de referencia (sin carga automática), acciones de edición y generación de variante en rama no destructiva por turno. Pruebas ampliadas: 32 simulaciones/66 JS, 23 Python focalizadas PASS; gate visual y E2E nativo del nuevo SHA pendiente. Las mediciones humanas y del HP OMEN no se deducen de los fixtures.

### MCF-INT-001 — corte de integración contractual

Entrada `76d2f7aeda327603822540d203e72cdc490e4cc2d1112c83de3aed6abf8d5248`: candidate 49358004234 y quality 49358003968 SUCCESS en la revisión exacta. El incremento refuerza R04/R05/R06/R07/R13: orden y validación de eventos de Channel, paridad de registro/firmas/documentación IPC, advertencia de recuperación volátil y coherencia de guardado/cancelación. Evidencia local nueva: 82 JS +111 Python +1 C = **194 PASS**, 1 Python SKIP Windows; 16 familias/19 requisitos SDLC estructural PASS. Sin Rust/Windows/GGUF/CUDA ejecutados localmente; los nuevos binarios y métricas no se certifican. Ver docs/12_QA.md.

Revaloración: 17 requisitos mantienen 75 y R08/R09 mantienen 50; **2225/3100 = 71.77%**, sin cambio por incremento de pruebas aisladas. 0/8 gates aceptados; NO-GO. AC01/AC02b deben repetirse para el commit del cambio; AC05/08/10/12b siguen sujetos a CUDA Pascal, recuperación física, operación desconectada y rollback. Se mantiene AC13 exacto y AC14 aceptación del propietario. No se declara durabilidad de guardados pendientes ante cierre abrupto. Evaluar próxima fase un mecanismo transaccional local con política explícita de privacidad y pruebas de migración, reinicio, reenvío idempotente y rollback antes de implementarlo.
