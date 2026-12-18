# 14 · Runbooks y Playbooks operativos

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

Campaña incremental desde checkout limpio: `python tools/memory_neurosymbolic_campaign.py --out <directorio_nuevo_externo>`. Opcionalmente pasar --runtime-dir, --embedding, --reranker, --reranker-sha256, --nli-dir y --nli-config-sha256 con rutas y hashes reales. El informe no certifica E2E ni físico; no ejecutar perfil PhysicalFull hasta gates de calidad.


**Vigente 15/12/2026 · candidato no comercial.** No ejecutar con historial personal; preservar archivos originales y datos. No asumir acceso a HP OMEN desde CI. Toda intervención física debe estar autorizada.

## Sincronización segura de main

Las ubicaciones del operador y de cada clase de evidencia se fijan en [CERTIFICATION_PHYSICAL.md](CERTIFICATION_PHYSICAL.md#rutas-canónicas-del-operador-windows). La siguiente operación no es una campaña física: comprueba el remoto, rama, estado y sólo permite avance rápido con un árbol limpio. Ejecutar conectado, antes de aislar la cuenta LAB. Si hay modificaciones (incluidos archivos no rastreados no ignorados), conservarlas y revisar; no usar reset --hard, clean, stash automático ni pull con merge divergente. Las evidencias ignoradas se conservan; nunca sobrescribir un candidato activo.

```powershell
$ErrorActionPreference = 'Stop'
$Repo = 'C:\Users\Javier Iván Moya\Desktop\MINI_CHAT_FULL'
$Git = (Get-Command git.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
if (-not (Test-Path -LiteralPath $Repo -PathType Container)) { throw 'Carpeta canonica ausente' }
$Origin = & $Git -C $Repo remote get-url origin
if ($LASTEXITCODE -ne 0 -or $Origin -notmatch '^(https://github\.com/|git@github\.com:)JIMP8989/MINI_CHAT_FULL(\.git)?/?$') { throw 'Remoto no autorizado' }
$Branch = & $Git -C $Repo branch --show-current
if ($LASTEXITCODE -ne 0 -or $Branch -ne 'main') { throw 'Se requiere main' }
$Changes = @(& $Git -C $Repo --no-optional-locks status --porcelain=v1)
if ($LASTEXITCODE -ne 0 -or $Changes.Count -ne 0) { $Changes | Out-Host; throw 'Checkout no limpio; preservar y revisar' }
$Remote = @(& $Git -C $Repo ls-remote --heads origin)
if ($LASTEXITCODE -ne 0 -or $Remote.Count -ne 1 -or $Remote[0] -notmatch '^([0-9a-f]{40}|[0-9a-f]{64})\s+refs/heads/main$') { throw 'Remoto no verificable como rama unica main' }
$Verified = ($Remote[0] -split '\s+')[0]
& $Git -C $Repo fetch origin main
if ($LASTEXITCODE -ne 0) { throw 'Fetch fallido' }
$Fetched = & $Git -C $Repo rev-parse FETCH_HEAD
if ($LASTEXITCODE -ne 0 -or $Fetched -ne $Verified) { throw 'Remoto cambio; revisar nuevo HEAD antes de integrar' }
& $Git -C $Repo merge-base --is-ancestor HEAD $Fetched
if ($LASTEXITCODE -ne 0) { throw 'HEAD local no es ancestro; no modificar' }
& $Git -C $Repo merge --ff-only --no-overwrite-ignore $Fetched
if ($LASTEXITCODE -ne 0) { throw 'No se permite integracion divergente' }
$Head = & $Git -C $Repo rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $Head -ne $Verified) { throw 'HEAD no coincide; detener' }
Write-Host "HEAD local reconciliado: $Head"
& $Git -C $Repo --no-optional-locks status --short
```

Con ese HEAD, comprobar el job y artefactos exactos en GitHub antes de ejecutar pruebas; un diagnóstico que fije un SHA anterior debe actualizarse al nuevo SHA revisado. No iniciar PhysicalFull mientras falten insumos, cuenta LAB, autorización o directorio de recibos nuevo y externo.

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

## R3-HOTFIX-001 — recuperar preflight sin recompilar

**Incidente físico R3, 14/12/2026:** fuente y revisión fijada PASS, ambos GGUF (24 bloques, N+1=25) PASS, runtime CPU y sus ocho archivos observados PASS. Los dos archivos de evidencia aportados coinciden con sus SHA en RESULTADOS. GPU estático: inspector PowerShell exit 1 sin stderr preservado; observación NVIDIA: error genérico; CPU: reserva RAM/commit insuficiente sin valores registrados. No hubo inferencia ni certificación. No se ha probado causa raíz exacta de los dos primeros errores.

**R3-HOTFIX-001:** llama directamente a nvcc.exe y cuobjdump.exe de CUDA 12.9, con nombre de DLL relativo y logs stdout/stderr, sin PowerShell para SM61; conserva verificación del ejecutable y DLL observada. Aísla PSModulePath de Windows PowerShell 5.1, codifica comandos Unicode y mantiene firma NVIDIA válida en ruta fija. Control de listener IPv4 por GetExtendedTcpTable (mismo criterio que Rust) sin CIM. Registra memoria/commit inicial y por perfil; admite espera explícita de 0–300 s sin liberar recursos automáticamente, mantiene mínimos 4096 MiB de RAM y commit, y detiene carga ante presión/temperatura. Clasifica admisión BLOCKED; conserva diagnósticos y razones en consola. Cinco tests focales del nuevo helper PASS en Linux, uno Windows nativo SKIP; blobs coinciden exactamente con los probados. Integración Windows y GPU física aún NO_RUN. No se recompila, instala, cambia seguridad, aplica perfiles ni acepta gates. Madurez 71.77%, 0/8, NO-GO.

Actualizar main por fast-forward. Usar `--memory-wait-seconds 180` sólo para permitir liberación manual de recursos; no cambiar archivo de paginación, cerrar procesos ajenos, ni ignorar firmas. Si falla una inspección, entregar los logs originales de la fase y RESULTADOS.json; si la memoria continúa bajo 4096 MiB cada una, no se inicia inferencia.

## R3-HOTFIX-002 — entorno Windows y validación rápida GPU-first

Evidencia del operador: seis regresiones focales PASS en Windows, fuente/ambos GGUF/runtimes CPU y GPU PASS, RAM disponible 7688 MiB y commit disponible 8260 MiB (admisión PASS). El paso NVIDIA falló con `KeyError: 'SystemRoot'`; la corrida alcanzó tres solicitudes CPU cortas y comenzó la primera near-limit, sin resultado final aportado. No equivale a bloqueo confirmado ni a GPU acreditada. `dict(os.environ)` en Windows conserva las claves normalizadas a mayúsculas, a diferencia del acceso case-insensitive de `os.environ`: https://docs.python.org/3.12/library/os.html#os.environ . Se normalizan las claves y se prueba el entorno real en Windows sin relajar Authenticode. Se incorpora heartbeat de recursos cada ~10 segundos y salida TTFT/E2E al terminar cada solicitud; un heartbeat no prueba progreso de generación. `--quick` (incompatible con `--tune`) prioriza GPU, evita repetir CPU si falla el requisito GPU, conserva 8192/1 slot, A/B/A y una sola muestra corta/near-limit en los perfiles principales. No es benchmark de tres repeticiones ni certificación; completar modo estándar/tune tras validación inicial. El plan conserva modo inerte por defecto. Se registra interrupción explícita de fase. Helper y regresión exactos: 6 PASS Linux/2 SKIP Windows; nuevo test de plan y cambios integrados pendientes de CI. Sin recompilación, descargas de modelos, cambio de umbrales, licencias o gates; NO-GO.

## R3-HOTFIX-003 — límites de inferencia observables, GPU-first sin repetición

La ejecución física 174716_87502268 terminó exit 2: runtimes CPU/GPU y ambos fixtures PASS; memoria 7688 MiB RAM / 8260 MiB commit; tres solicitudes CPU cortas completadas según secuencia y primera solicitud fría cercana a 8192 `TimeoutError: SSE contract deadline exceeded`. NVIDIA falló antes por `SystemRoot` en la revisión 700abba0; HOTFIX-002 ya incorporó la corrección de claves Windows, todavía sin evidencia de una nueva ejecución física. No hay evidencia de GPU acelerada en esta corrida ni de causa de bajo rendimiento CPU más específica que el vencimiento del límite.

El límite SSE original de 180 s se conserva por defecto y en MCF-CLOSE-003. R3 local permite `--near-timeout-seconds 180..900` (p. ej. 600) sólo para prompts near-limit; cortos conservan 180. El timeout de transporte y el parser comparten presupuesto; lectura que termina después del plazo no puede dar PASS. El monitor de proceso propio también aplica un límite de solicitud total con margen acotado de 120 s para plantilla/tokenización/preflight, muestreado con la telemetría. Timeout no es PASS; registra tiempo, plazo, última observación de prefill y error. Progreso numérico proviene de `print_timings_pp` de la revisión fija https://github.com/ggml-org/llama.cpp/blob/88405c1afe4557e6e90e078650d94d61a3a568aa/tools/server/server-context.cpp (sólo líneas completas posteriores al inicio de solicitud; última observación, no ETA). Distinción timeout de I/O y plazo total: https://docs.python.org/3.12/library/http.client.html . No se modifican límites de RAM, VRAM ni térmicos. En quick, el barrido GPU exitoso ya tiene una muestra corta/near y no se repite; GPU B y retorno A antes de CPU. Si CPU vence plazo después de un GPU válido, se preserva evidencia parcial con exit 3, no se declara comparativa completa. No recompilación, descargas de modelos ni cambios de motor. Pruebas de regresión nuevas sobre lectura tardía, terminal tardío, progreso acotado y plan; ejecución del CI exacto y física pendientes. Contexto 8192/1 slot y contratos terminales conservados; 0/8 gates, NO-GO.

## MCF-KCP-002 / R3-HOTFIX-004 — confianza WHCP y reutilización de prompt

Evidencia física 14/12/2026, corrida 181452_4a6ae812, HEAD f858c05c: 61/61 pruebas focales Windows PASS (8+20+33), fuente, ambos GGUF, inventarios CPU/GPU y 153 objetos ELF SM61 PASS, GTX1050 enumerada (4095 MiB, 3361 libres según servidor), 6155 MiB RAM y 6467 MiB commit disponibles. Los 12 hashes de artefactos entregados coinciden con RESULTADOS. NVIDIA-SMI fue rechazado antes de ejecutar por la regla de nombre de firmante: Authenticode devolvió Valid, CN Microsoft Windows Hardware Compatibility Publisher, O Microsoft Corporation. No hubo nueva inferencia ni GPU acreditada. El CI completo de f858c05c [Candidate](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49433978173) y [Quality](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49433978165) terminó SUCCESS; no se transfiere automáticamente al nuevo código.

Corrección: se admite firma Valid de NVIDIA Corporation o Microsoft Windows Hardware Compatibility Publisher con CN/O exactos, exige metadatos PE de proveedor y nombre del ejecutable, conserva ruta fija/rechazo de reparse points, registra SHA-256, tipo de firma, huella, versión y datos firmados; verifica SHA antes/después de verificación y antes de perfiles R3. No admite Microsoft genérico, firma inválida, coincidencia por substring ni otra utilidad renombrada. La documentación oficial explica que Get-AuthenticodeSignature prioriza la firma de catálogo cuando hay ambas: https://learn.microsoft.com/powershell/module/microsoft.powershell.security/get-authenticodesignature y https://learn.microsoft.com/windows-hardware/drivers/install/catalog-files. Se captura stderr del query NVIDIA y restringe PATH/cwd a directorios de sistema y utilidad; mantiene dispositivo y límites de recursos. La identidad PE del equipo aún debe observarse físicamente; no se desactiva seguridad. Ocho pruebas helper PASS, dos Windows SKIP en Linux, blobs locales verificados iguales a los publicados. CI integral exacto pendiente.

Transferencia propia de KoboldCpp: producción explicita CUDA0 para GPU y cache_prompt=true (ya era default upstream); sólo KV en RAM/VRAM del proceso/slot activo, cache-ram 0, no context shift ni caché persistente. R3 ofrece --cache-reuse opt-in: tras prueba fría near-limit se repite el mismo prompt en el mismo servidor; extrae cached_tokens de usage.prompt_tokens_details, valida rango y contradicciones, conserva usage total, mantiene métricas frías separadas y no inventa reutilización si no hay contador. No impone mejora ni se usa para rank de perfiles. Prueba fría sigue cache_prompt=false. Un warm fallido sin incidente de recursos se registra aparte; cualquier alerta del monitor mantiene fail-closed. Nuevos tests de contadores y plan pendientes del CI exacto. Contexto 8192 y 1 slot, protección RAM/VRAM/temperatura, 180s cortos/600s local near-limit sugerido, no recompilación/descarga/cambio de motor. NO-GO 0/8, última madurez 71.77%.

## MCF-DELIVERY-001 — candidato gráfico y ensamblaje local CPU/CUDA sin recompilar motores

Se recuperó el artefacto exacto [16831409121](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49437998225/artifacts/16831409121) del CI Windows de `781e97b42f0630b5348b9873c5169843b3971ca8b1b121d14923bcbc8ead195d`: ZIP exterior 31,328,303 bytes SHA256 `0dfcd3898dda057ccfc463859c76089bde2d75e57da63796afe72fca702d4cec`; ZIP de candidato CPU interior 31,412,074 bytes SHA256 `f38f616b48c83806041f6db9fa27865d8dcd507d8cdd0e418b835be47d45462c`, CRC correcto, inventario 61 entradas MATCH y revisión exacta. Build desktop, Rust, Python, JavaScript, CPU CLI y staging del CI observados SUCCESS; las demás pruebas dependen del resultado final de CI. Se dispone del candidato gráfico CPU real, no de un mockup. Aún no es release comercial.

`tools/assemble_local.py` reutiliza ese EXE (ZIP SHA independiente y equivalencia de fuente de producto) o permite build desktop explícito con Cargo.lock, sin recompilar llama.cpp. Verifica inventarios CPU/GPU previamente aportados, los hashes de todos sus binarios, AMD64 PE y el recibo estático SM61. Copia únicamente tres DLL CUDA 12.9 instaladas y con firma válida del editor autorizado, registra hashes y prueba --version/--list-devices con PATH limitado al candidato y Windows. Conserva manifiestos separados, empaqueta y verifica el ZIP, extrae a una ubicación nueva `EVIDENCIAS/MCF_ENTREGA_*/APP`, no abre la app ni historial. Un fallo GPU preserva el candidato CPU (exit 3) si las demás fases pasan. Plan inerte por defecto, exit 2 incompleto, exit 0 candidato dual ensamblado, ninguno equivale a certificación. Sin descargas, cambios de driver o copia de pesos. WebView2, VC++ runtime y driver NVIDIA compatibles siguen siendo prerrequisitos del sistema; no se declara zero-install universal. Las DLL locales no se publican ni se certifica su redistribución. Cinco pruebas sintéticas focales PASS en Linux; Windows físico aún NO_RUN. El ensamblador no modifica la aplicación Rust/JS del commit de entrada.

Uso local con el ZIP interior de CI: `python -I -B tools/assemble_local.py --execute --expected-head <HEAD_EXACTO> --receipt EVIDENCIAS/MCF_MEGACAMPANA_R3_20261214_181452_4a6ae812 --desktop-zip <ZIP_CPU_781e97b> --desktop-sha256 f38f616b48c83806041f6db9fa27865d8dcd507d8cdd0e418b835be47d45462c`. Mantener la cuenta de LAB y datos sintéticos antes de abrir INICIAR.cmd; revisar RESULTADOS.json. No publicar ni activar comercialmente. Gates 0/8, última madurez documentada 71.77%.
