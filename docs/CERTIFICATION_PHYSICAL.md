# MCF-CLOSE-003 — physical certification campaign

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

N01 no modifica ni acredita campaña física. El host actual es Linux sin Rust, modelos ni Pascal; verificaciones SQL/JS/Python no sustituyen Windows nativo, prueba de contexto, inferencia, RAM/VRAM y reinicio.


## Diferencia operativa vigente — LAB funcional vs certificación

Para uso funcional en la cuenta Windows normal, usar [perfil funcional R8](R8_FUNCTIONAL_PROFILE.md) con candidato exacto y datos LAB; no exige MCF-LAB-R8. No crea recibos G0–G7 ni presume GPU. PhysicalFull sigue separado y exige los controles de su campaña (incluido LAB de cuenta desechable), inferencia física, red/offline, recuperación y aceptación. La prueba funcional no reemplaza esos controles ni obliga a recompilar antes de probar un candidato CPU existente.

## R5 — Entrada GPU-only (15/12/2026)

Después de CI exacta aprobada y con HEAD revisado, el maestro admite `-Profile LocalR3 -GpuOnly -Quick` con los parámetros existentes de revisión, modelos y recibo. No crea certificación ni ejecuta CPU. Readiness con `-GpuOnly` exige GPU y permite comprobar la admisión sin iniciar inferencia. La campaña verifica nuevamente el runtime y la firma antes del uso; conserva evidencia por directorio nuevo. La salida 3 con GPU-only A/B/A positivo es diagnóstica parcial, no un error de GPU ni un PASS global. No repetir CPU R3 por rutina ni transferir recibos entre revisiones.

El camino de catálogo exige SignTool x64 del Windows SDK existente (no descarga ni instalación automática), firmado por Microsoft, y valida explícitamente el INF y el ejecutable contra el catálogo de la ruta DriverStore del INF activo. Si falta un prerrequisito, inspeccionar logs `nvidia-catalog-*.log`; no cambiar drivers ni seguridad para forzar admisión. Referencia y estado: [TRACEABILITY](TRACEABILITY.md).

## Actualización 15/12/2026 — protección de entradas y recibos
El mismo certificador rechaza rutas redirigidas (incluidos padres y puntos de reanálisis), incluso si el archivo objetivo tiene el hash esperado. La raíz externa debe ser una carpeta nueva no redirigida con padre existente; no usar enlaces de OneDrive, junctions ni aliases para evitar este requisito. Ningún cambio al protocolo de ocho fases. No se alteran instalaciones, red, drivers ni datos; la creación de enlaces ocurre sólo en fixtures temporales de pruebas. El verificador es puntual; la cuenta LAB y el control exclusivo siguen obligatorios. Ver [TRACEABILITY](TRACEABILITY.md) para la revisión de entrada exacta, los artefactos comparados y los límites.
Status: implementation and laboratory tests; **not physically certified**. No accepted gate is created by these files. Only the owner can accept G7; local JSON hashes are consistency checks, not signatures or independent attestations.

**Historical evidence cut (2026-12-14):** engineering revision 56148f605a88aac99ef80658e3b266b584ff0523f20e9c98407b8f6e090c3661, candidate 49373106206 and quality 49373105975 SUCCESS; lab CPU 8192 and desktop authentic GGUF passed. Neither CI nor this documentation certifies the owner's physical GTX 1050, offline isolation, rollback or UX. Start with the current revision and exact same-revision artifact/SBOM, not a historical candidate; see TRACEABILITY.md.

**Latest observed exact CI (2026-12-15):** MCF-UX-002 `3b1e9f1eb85c842c4356ae523addcb004aa9775c503012263a6c180743d3f6b4`, 354 PASS, 0 FAIL, 2 Rust ignored; 108/171/15 native checks (overlapping), authentic CPU 8192 and audit SUCCESS. See [TRACEABILITY.md](TRACEABILITY.md) for the precise artifact identities and limits. A documentation-only successor still requires evidence at its own SHA; no accepted gates are granted by this reconciliation.

## Rutas canónicas del operador Windows

Registro confirmado por el propietario (15/12/2026), para su perfil Windows de preparación; no implica observación física ni sincronización de los archivos. La ruta relativa del software no depende de un nombre de usuario fijo.

| Propósito | Ubicación en el HP OMEN |
|---|---|
| Escritorio | `C:\Users\Javier Iván Moya\Desktop` |
| Única copia de trabajo del operador | `C:\Users\Javier Iván Moya\Desktop\MINI_CHAT_FULL` |
| Biblioteca GGUF existente | `C:\Users\Javier Iván Moya\Desktop\MODELOS IA LOCAL` |
| Evidencias de ingeniería históricas R3 y entregas | `C:\Users\Javier Iván Moya\Desktop\MINI_CHAT_FULL\EVIDENCIAS` |
| Diagnóstico pasivo inicial (no recibos) | Carpeta nueva `MCF_DIAGNOSTICO_<UTC>_<ID>` en el escritorio del operador |
| Recibos formales MCF-CLOSE-003 | Directorio nuevo, externo al checkout, con padre existente y bajo control de la cuenta LAB; **no** usar la carpeta histórica EVIDENCIAS |

`runtime_r3.py --models` utiliza por defecto `Path.home()/Desktop/MODELOS IA LOCAL`; en perfiles distintos pasar la ruta explícita revisada. Los fixtures A/B se verifican contra sus locks, no se descargan ni se consideran modelos predeterminados del producto. `.gitignore` excluye GGUF, bases SQLite, runtimes/builds locales y `EVIDENCIAS/`; no subir pesos, historial personal, telemetría, datos ni credenciales.

La cuenta habitual sólo puede realizar diagnóstico pasivo y observaciones R3 sintéticas expresamente autorizadas; la campaña formal necesita una cuenta desechable MCF-LAB-... y sus propios insumos autorizados. Si no puede acceder a la fuente exacta o a los insumos, bloquear y revisar permisos con el propietario: no mover, duplicar una versión activa, cambiar ACL ni reutilizar datos personales automáticamente. No crear el directorio final de recibos anticipadamente; el certificador exige que no exista. No confundir `Plan` con ejecución física.

## Architecture and preparation
Single portable Tauri/Rust application, real llama.cpp b13171 (SHA fixed by config/runtime.lock.json), SQLite and existing external WebDriver. Python 3.11 standard library, PowerShell; no new runtime dependencies or permanent runners. No downloading, installing prerequisites, changing Windows networking, touching real conversations or enabling elevated permissions in the campaign. Do not run under a normal account, even with a separate WebView2 folder.

1. On a **new disposable Windows local user** named MCF-LAB-..., verify clean main and the exact target hardware. Application-local data folder for io.nexusagent.minichat must not exist. Use only synthetic fixtures. Keep any existing personal database untouched. No account creation is automated.
2. Prepare reviewed sources, tools and dependencies separately (only with owner's authorization); CUDA Toolkit 12.x + compatible MSVC, CMake, Git, Python 3.11+, Rust and cache, preinstalled WebView2 and matching Microsoft-signed EdgeDriver, trusted tauri-driver, pinned cargo-deny 0.22.3/cargo-cyclonedx 0.5.10 and locally cached advisory DB. Check versions and externally obtained SHA-256. A portable ZIP is not an NSIS installer; fresh OS provisioning without WebView2 remains a separate qualification. No automatic model acquisition.
3. Use the **existing** runtime lock and compile as follows from repository root:
   ```powershell
   pwsh -NoProfile -File scripts/certification/01_BUILD_CUDA_PASCAL.ps1 -Compile
   ```
   This delegates to build_engine.ps1 with the exact revision and profile gpu, retaining 61-real and two jobs. It does not stage or certify. Inspect the compiled outputs, review runtime inventory/provenance and DLL dependencies independently, and stage them through tools/stage_runtime.py (requires independent reviewed reference and NEW runtime/gpu destination). Retain core/upstream and core/build-gpu-* for later exact byte checks. Obtain the official pinned CPU runtime with the existing acquisition/staging policy; no self-generated reference is considered independent trust. Use scripts/build_windows.ps1 -IncludeGpu -OutputZip with an explicit new ZIP path, build from clean main and retain its independent SHA. Maintain a verified prior compatible portable ZIP with a different revision/SHA, not another active installation. The new campaign stages both into the unique LAB; it never activates a real product version.
4. Copy config/certification.request.example.json outside the repo. Fill every path and expected SHA with verified values, using the two pinned authentic Qwen model variants in the same LAB folder. Supply the **same source revision** Rust CycloneDX SBOM and independently obtained hash (e.g., exact CI audit artifact). Paths in the example are placeholders, not downloads. Keep all evidence and input paths under the control of the disposable LAB account.
5. For full offline operation, arrange physical disconnection **manually and with authorization** before the campaign (or before standalone offline phase). Keep loopback available. The network check is conservative: any Up adapter (including virtual/hidden) or default route blocks the offline phase. No network adapters, firewall, or system settings are changed by the scripts. No external test requests are made to prove isolation. Sampled topology cannot prove that no external access was ever attempted.

## One orchestrator


### MCF-DIR-PHYSICAL-CLOSE-001 — entrada operativa automatizada

El único punto de entrada sigue siendo `scripts/certification/MCF_BACKEND_MASTER.ps1`. Los perfiles de operador no crean recibos ni una campaña formal paralela:

| Perfil | Ejecución y límite |
|---|---|
| Plan / CI | Inerte; no declara prueba física. |
| Readiness | Diagnóstico pasivo real de Windows, fuente, rutas, RAM/commit, NVIDIA, herramientas, modelos, inventarios históricos y elegibilidad LAB. No inicia motor. |
| LocalR3 | El mismo diagnóstico y, sólo si es elegible, delegación al R3 existente con inferencia sintética auténtica. No ejecuta la interfaz ni toca SQLite. |
| Mega | Readiness, regresiones, R3 independiente, recuperación de ZIP real, ensamblaje local sin activar y preparación de insumos formales. |
| PhysicalCPU / PhysicalFull | Orquestación formal existente; requiere solicitud completa, candidato exacto, cuenta LAB desechable y raíz externa nueva. PhysicalCPU no certifica G3. |

**Mega (inicio de máxima cobertura segura):** con main exacto y limpio, desde Windows PowerShell 7 (sin administrador):

```powershell
$Repo = 'C:\Users\Javier Iván Moya\Desktop\MINI_CHAT_FULL'
$Models = 'C:\Users\Javier Iván Moya\Desktop\MODELOS IA LOCAL'
$Head = git -C $Repo rev-parse HEAD
if ($LASTEXITCODE -ne 0) { throw 'HEAD no verificable' }
& pwsh -NoProfile -File (Join-Path $Repo 'scripts/certification/MCF_BACKEND_MASTER.ps1') -Profile Mega -ExpectedHead $Head -Models $Models -DiagnosticParent (Split-Path -Parent $Repo) -Tune -CacheReuse -AcquireArtifacts -AcquireFixtures -BuildDesktopIfNeeded
```

Este ejemplo presupone sincronización segura y verificación independiente del HEAD remoto. Las tres opciones son consentimiento explícito: AcquireFixtures sólo descarga fixtures faltantes fijados por sus locks (HTTPS, límite, tamaño y SHA, sin reemplazar archivos); AcquireArtifacts reutiliza la sesión GitHub CLI si existe, consulta CI exacta SUCCESS y valida digest exterior e interior antes de extraer miembros fijos. No instala gh ni inicia sesión. Si CI exacta no terminó, recupera como referencia el candidato histórico del job 152769388199 o un ZIP previamente fijado en Downloads. El zip interno histórico más reciente tiene 31,423,157 bytes, SHA `3a46ea8372d75e8dec28dfb4f4dd5aa41c549c8ce66e97ccdba0a13466431a37`; contenedor 31,338,870 bytes, SHA `642aae67b8a4eac561f753518ff943be9cd53365f266648f5029304dcffc8315`, [artefacto](https://github.com/JIMP8989/MINI_CHAT_FULL/actions/runs/49608052869/artifacts/16912887254). No presentar su revisión como el nuevo HEAD. Un ZIP alternativo sólo con `-DesktopZip` y `-DesktopSha256` independiente.

BuildDesktopIfNeeded autoriza **sólo el escritorio**, si no hay candidato exacto y existen runtime CPU revisado, upstream, hardware, RAM/commit y regresiones aprobadas; Cargo locked/offline con dos jobs. No recompila llama.cpp, no instala paquetes ni usa red Cargo. Si falta cache, conserva el fallo y puede preparar CPU o el artefacto histórico equivalente sin modificar VERSION.json. El ensamblador vuelve a validar inventarios y firmas antes de cualquier comando de runtime; si falla, staging CPU verificado es independiente. Nunca activa el paquete ni abre la aplicación en la cuenta habitual.

El directorio externo `MCF_DIAGNOSTICO_...` incluye `READINESS.json`, `MEGA_RESULTS.json`, `FORMAL_INPUTS.json`, logs y `SHA256.json`; se referencian las carpetas de R3 y ensamblaje originales sin duplicar recibos. FORMAL_INPUTS no es una solicitud: informa candidato exacto/previo, SBOM de CI verificado si disponible, fixtures, herramientas, comparaciones de binarios locales, y bloqueos de cuenta, red, cache, etc. Exit 0 = preparación automatizada en su alcance (exacto dual, R3 completo, regresiones, previo y SBOM); 3 = avance parcial; 70 = sin candidato ni observación admisible o bloqueado; 130 = interrumpido. Ninguno acepta gates. No ejecutar PhysicalFull con parámetros inventados: falta LAB nuevo, insumos independientes, build CUDA canónico, calidad, aislamiento autorizado y UX humana.

Desde la cuenta habitual, sincronizar de forma no destructiva según [runbook](14_RUNBOOKS.md#sincronización-segura-de-main), verificar el HEAD remoto exacto y usar PowerShell 7:

```powershell
$Repo = 'C:\Users\Javier Iván Moya\Desktop\MINI_CHAT_FULL'
$Models = 'C:\Users\Javier Iván Moya\Desktop\MODELOS IA LOCAL'
$Git = (Get-Command git.exe -CommandType Application | Select-Object -First 1).Source
$Head = & $Git -C $Repo rev-parse HEAD
if ($LASTEXITCODE -ne 0) { throw 'HEAD no verificable' }
$Remote = @(& $Git -C $Repo ls-remote --heads origin)
if ($LASTEXITCODE -ne 0 -or $Remote.Count -ne 1 -or $Remote[0] -ne "$Head`trefs/heads/main") { throw 'HEAD remoto no coincide' }
$Master = Join-Path $Repo 'scripts/certification/MCF_BACKEND_MASTER.ps1'
& pwsh -NoProfile -File $Master -Profile LocalR3 -ExpectedHead $Head -Models $Models -DiagnosticParent (Split-Path -Parent $Repo) -Tune -CacheReuse -NearTimeoutSeconds 600 -MemoryWaitSeconds 180
Write-Host "Resultado local: $LASTEXITCODE"
```

El bloque presupone que se completó la sincronización segura y revisión de la fuente. No usa servidores desconocidos: busca pares de inventarios originales con SHA-256 fijados en `tools/assemble_local.py`, bajo subdirectorios directos `EVIDENCIAS/MCF_MEGACAMPANA_R3_*`. Si no aparecen, indicar `-Receipt` con la carpeta histórica exacta o recuperar los archivos originales autorizados; no recalcular hashes y declararlos de confianza. Verifica el conjunto completo de EXE/DLL, incluidos tamaños, hashes, ausencia de extras y rutas redirigidas; R3 repite esa verificación antes de ejecutar cada runtime y mantiene su monitor y comprobaciones posteriores. No altera los recibos históricos. El SHA del servidor por sí solo no cubre DLL alteradas. La referencia es observación local revisada, no firma de editor.

`-Tune` mide perfiles completo/parcial, opciones de hilos/batch/KV y repeticiones; `-CacheReuse` añade una muestra caliente separada; omitir Tune ejecuta el perfil estándar de tres repeticiones. `-Quick` es diagnóstico GPU-first de una muestra corta/cercana al límite por perfil principal, no sustituye benchmark formal y no se combina con Tune. 600 s aplica únicamente al límite cercano en R3; se preserva el contrato 8192, el plazo corto original y el formal, así como las reservas y protecciones térmicas existentes. La espera máxima de admisión es 180 s en el comando; no cierra aplicaciones ajenas. No es garantía de duración ni de éxito. Un fixture B ausente no invalida las observaciones independientes de A; el resultado A/B/A queda incompleto.

Evidencias: `Desktop/MCF_DIAGNOSTICO_<UTC>_<ID>/READINESS.json`, logs de firma/query si se alcanzan, `LOCAL_R3_EXECUTION.json` si se delegó R3 (código y ruta exacta) y `SHA256.json`. Los logs y pruebas de inferencia permanecen en el directorio R3 nuevo registrado, bajo `MINI_CHAT_FULL/EVIDENCIAS`. El diagnóstico crea una carpeta externa nueva, nunca los ocho recibos del certificador. En Readiness, 0 sólo significa elegibilidad R3; 70 indica bloqueo. LocalR3 devuelve 0/3/2/130 del R3 existente o 70 si no se admite. El diagnóstico puede contener FAIL/BLOCKED en controles formales aun con R3 permitido; es deliberado.

La elegibilidad formal informa sobre cuenta LAB nueva y datos ausentes, aislamiento observado, WebView2 instalado, herramientas, cache CMake 61-real y solicitud explícita (si se pasa `-Request`). Son observaciones parciales, no aceptación. R3 usa `core/build-ninja-*`, mientras `build_cuda` formal exige `core/build-gpu-<revisión>/CMakeCache.txt` y coincidencia con los binarios extraídos; no renombrar cachés para aparentar procedencia. No convertir un ZIP CPU o una revisión de producto equivalente en candidato formal de otro SHA por edición de VERSION.json. Si faltan insumos se prepara la entrega autorizada, y se ejecuta el mismo maestro en `PhysicalFull` con Request/EvidenceRoot reales. El usuario debe autorizar cuenta LAB, aislamiento offline y pruebas humanas antes de cerrar G4/G7.

Referencias primarias aplicadas: [CUDA 12.9/Pascal](https://developer.nvidia.com/blog/navigating-gpu-architecture-support-a-guide-for-nvidia-cuda-developers), [cuobjdump ELF](https://docs.nvidia.com/cuda/archive/12.9.0/cuda-binary-utilities/index.html), [RAM y commit Win32](https://learn.microsoft.com/windows/win32/api/psapi/ns-psapi-performance_information), [WebView2/EdgeDriver](https://learn.microsoft.com/microsoft-edge/webview2/how-to/webdriver), [Git fast-forward](https://git-scm.com/docs/git-merge), [Windows Job Objects](https://learn.microsoft.com/windows/win32/procthread/job-objects), [WCAG 2.2](https://www.w3.org/TR/WCAG22/). No se actualizan controladores, licencias, motores ni dependencias como consecuencia de este arranque.

Read-only plan (works without physical inputs):
```powershell
pwsh -NoProfile -File scripts/certification/MCF_BACKEND_MASTER.ps1 -Profile Plan
```
Run all phases with an explicit request:
```powershell
pwsh -NoProfile -File scripts/certification/MCF_BACKEND_MASTER.ps1 -Profile PhysicalFull -Request 'C:\MCF-LAB-INPUTS\request.json' -EvidenceRoot 'C:\MCF-LAB-EVIDENCE\RUN-001'
```
Parent of evidence root must exist; run directory must be **new and outside repository**. No overwrite; no reused PASS from a prior run. Same clean main, same Windows user SID hash, candidate hash and request binding throughout. PhysicalCPU performs CPU work but cannot certify G3; CI/Plan report physical NOT_RUN, not PASS.
For phased execution, call 00_PREFLIGHT.ps1 with -Request, -Profile and -EvidenceRoot, then 01_BUILD_CUDA_PASCAL.ps1 with -EvidenceRoot (static validation), 03_CALIBRATE_MEMORY.py and 02_BENCHMARK_CPU_GPU.py with --out, 04_TEST_RECOVERY.ps1, 05_TEST_OFFLINE.ps1, 06_TEST_ROLLBACK.ps1 with -EvidenceRoot. Run `python tools/certification/campaign.py --phase quality --out <new-run-dir>`, then `python tools/certification/07_CERTIFY_CANDIDATE.py --out <run-dir>`. Execute only during that run under the same LAB user. A failed receipt is immutable; rectify the cause and start a **new** run/account rather than lab data deletion or edits to receipts.

| Phase | Concrete evidence | Acceptance scope |
|---|---|---|
| preflight | exact source/ZIPs/model hashes, CPU/AVX2, Windows x64, RAM/commit, disk, WebView2, observed SM61 VRAM, new LAB extraction | eligibility, not G0 |
| build_cuda | canonical clean upstream; build cache; actual server/backend hashes + inspect_pascal SM61 ELF | static only |
| calibrate | conservative positive offload candidates, repeated resource observations through actual near-limit 8192 single-slot probe; sampled reserves | physical fit of explicit fixture/profile only |
| benchmark | three complete CPU and chosen GPU repetitions, authentic usage, TTFT, E2E tok/s and optional server decode rate, same input/output budgets | slower GPU is not CPU fallback; compare measured rate |
| recovery | existing native desktop E2E, A/B/A, cancellation, backup and restart digests; clean and deliberate owned-parent termination with exact process handles, deliberate owned-engine termination and native reload, post-crash restart | only staged LAB processes |
| offline | independently verified new extraction during observed network isolation, real CPU and calibrated GPU desktop generation | existing WebView2; not fresh Windows provisioning or packet capture |
| rollback | independently verified distinct prior archive, intentional SHA mismatch on new copy, explicit native missing-runtime rejection in separate extracted B copy, prior version real inference, SQLite online backup + integrity/foreign keys + structural original history and model identity comparison | side-by-side rollback, not production activation |
| quality | local cargo build --release --locked --offline, exact candidate exe hash, offline cargo-deny, supplied SBOM component comparison with fresh pinned generator, SHA | Rust dependency inventory plus separate native ZIP manifest; no publisher attestation |

Resource probes record system/adapter totals, not process-exclusive consumption. WDDM shared usage is all-adapter before/after diagnostic when available; unknown is null, not zero. Device utilization plus llama.cpp offload logs are corroborating observations, not process-exclusive GPU accounting. Full thermal soak, GPU-specific process attribution, sustained shared memory sampling, fresh-OS offline prerequisites and performance tuning across additional models are outside these bounded probes. No arbitrary temperature target or inferred optimum. The two pinned small models are LAB fixtures, not a product default.

## Evidence and exit codes
Every phase receipt has schema/version, shared run_id, git_head, branch, profile, runtime_revision, candidate/model/request hashes, LAB account binding, UTC time, required check IDs, status and artifact SHA inventory. PASS is scoped to a phase; missing, duplicate, invalid, blocked, skipped or changed evidence cannot yield a successful full review. Logs and screenshots contain synthetic content only; paths may reveal local usernames, so inspect before sharing. Keep the directory intact. The final certifier rechecks hashes, required check sets and domain evidence, rejects incomplete runs, and never reports commercial GO. Exit 0 = Plan/CI or individual scoped phase successful. 70 = incomplete/blocked/failed physical evidence. 80 = full technical evidence coherent, ready for independent review, owner still pending. Invalid arguments return 2. An interrupted run lacks complete receipts and remains NO_GO.
 
Quality is deliberately conservative: missing offline advisory cache, unavailable tools or binary mismatch blocks it; no bypass. Exact CI audit and release governance still require independent review. A local user can rewrite all local evidence; this design prevents common accidental false passes, not intentional forgery by someone controlling the machine.

## Primary engineering references
- NVIDIA Pascal offline compilation: https://developer.nvidia.com/blog/navigating-gpu-architecture-support-a-guide-for-nvidia-cuda-developers
- CMake CUDA_ARCHITECTURES: https://cmake.org/cmake/help/latest/prop_tgt/CUDA_ARCHITECTURES.html
- CUDA binary utilities: https://docs.nvidia.com/cuda/archive/12.9.0/cuda-binary-utilities/index.html
- Microsoft AVX2 detection: https://learn.microsoft.com/windows/win32/api/processthreadsapi/nf-processthreadsapi-isprocessorfeaturepresent
- Windows commit/RAM: https://learn.microsoft.com/windows/win32/api/psapi/ns-psapi-performance_information
- Job Objects: https://learn.microsoft.com/windows/win32/procthread/job-objects
- Microsoft WebView2 deployment: https://learn.microsoft.com/microsoft-edge/webview2/concepts/distribution
- SQLite backup: https://sqlite.org/backup.html
- cargo-deny advisory freshness: https://embarkstudios.github.io/cargo-deny/checks/advisories/cfg.html
- Native WebDriver: https://v2.tauri.app/develop/tests/webdriver/

## MCF-KCP-001: calibration and offload semantics
The bounded F16 sweep requests output-only, a midpoint including a repeating layer, and the maximum admissible count min(blocks+1,128); Q8_0 is an explicit midpoint alternate. The pinned server reports a numerator/denominator. A positive run requires the observed count to equal the requested count; denominator must match audited GGUF blocks+1. Complete offload is recorded separately from valid partial offload. Missing, contradictory, mismatched or invalid counts fail rather than falling back to CPU; device activity and resource checks remain mandatory. This is not process-exclusive GPU attribution. No changes to certification identities, required phases, runtime lock or owner acceptance. A new run on the definitive candidate is required; earlier partial observations remain historical.

## Megacampaña R3: observación local previa, no reemplaza MCF-CLOSE-003

R3 targets the already-built local `core/build-ninja-cpu/bin` and `core/build-ninja-gpu/bin`. It does not produce phase receipts for the certifier, install the product, access SQLite, download models, compile or change global Windows settings. This permits real synthetic runtime-only observations in the owner's account; the formal campaign still requires the disposable LAB account, reviewed candidate/runtime inventory and independent receipt review.

From the canonical checkout, inspect the non-executing plan:
```powershell
python -I -B tools/certification/runtime_r3.py --tune
```
After updating main without removing local evidence, verifying the exact reviewed HEAD, and authorizing the workload explicitly:
```powershell
python -I -B tools/certification/runtime_r3.py --execute --expected-head <REVIEWED_MAIN_SHA> --cpu-sha256 <INDEPENDENT_CPU_SERVER_SHA256> --gpu-sha256 <INDEPENDENT_GPU_SERVER_SHA256> --tune --memory-wait-seconds 180 --models "<LOCAL_GGUF_FOLDER>"
```
Supply hashes from the original local build report, not values computed from an unknown executable and declared trusted. The executable hashes are compared against that independent evidence. The DLL inventory is captured and rechecked before/after every profile, not independently attested. Source files and pinned upstream revision are inspected; unrelated untracked evidence does not block. Use the verified Python 3.12 interpreter if multiple versions are installed. No paths are downloaded or auto-discovered beyond documented local folders.

R3 runs CPU A (3 short + 3 near-limit requests), GPU A full and partial measured profiles (quick path stops at first successful profile, tune measures both), additional bounded `-tb/-b/-ub` and Q8_0 experiments when requested, repeat selected comparable GPU profile (3 short + 3 near-limit), B then A return only when B is verified. GPU count must match request and GGUF denominator; nonzero CUDA0 model buffer and sampled device-wide activity corroborate measured inference. Device-wide utilization is not process attribution. For local R3 only, a conservative 75 °C admission and 80 °C stop protect against excessive sustained load; these are workflow thresholds, not hardware specifications. A critical resource/monitor failure stops remaining work. No automatic product profile update, no thermal soak certification.

Logs, samples as JSONL, per-probe JSON, phase outcomes and artifact SHA inventory stay in new `EVIDENCIAS/MCF_MEGACAMPANA_R3_*`. Do not edit or commit receipts/telemetry. Exit 0 = local runtime A/B/A observations complete only; 3 = useful CPU/GPU A observations with B/return incomplete; 2 = blocked/failed scope; 130 = interrupted. Missing B does not prevent the verified A path. Compare only identical model, context, prompt count, output budget and completion count. Report a missing speed ratio as unknown. The formal MCF-CLOSE-003 gates remain open.

## R3-HOTFIX-001 — native observation recovery

**Incidente físico R3, 14/12/2026:** fuente y revisión fijada PASS, ambos GGUF (24 bloques, N+1=25) PASS, runtime CPU y sus ocho archivos observados PASS. Los dos archivos de evidencia aportados coinciden con sus SHA en RESULTADOS. GPU estático: inspector PowerShell exit 1 sin stderr preservado; observación NVIDIA: error genérico; CPU: reserva RAM/commit insuficiente sin valores registrados. No hubo inferencia ni certificación. No se ha probado causa raíz exacta de los dos primeros errores.

**R3-HOTFIX-001:** llama directamente a nvcc.exe y cuobjdump.exe de CUDA 12.9, con nombre de DLL relativo y logs stdout/stderr, sin PowerShell para SM61; conserva verificación del ejecutable y DLL observada. Aísla PSModulePath de Windows PowerShell 5.1, codifica comandos Unicode y mantiene firma NVIDIA válida en ruta fija. Control de listener IPv4 por GetExtendedTcpTable (mismo criterio que Rust) sin CIM. Registra memoria/commit inicial y por perfil; admite espera explícita de 0–300 s sin liberar recursos automáticamente, mantiene mínimos 4096 MiB de RAM y commit, y detiene carga ante presión/temperatura. Clasifica admisión BLOCKED; conserva diagnósticos y razones en consola. Cinco tests focales del nuevo helper PASS en Linux, uno Windows nativo SKIP; blobs coinciden exactamente con los probados. Integración Windows y GPU física aún NO_RUN. No se recompila, instala, cambia seguridad, aplica perfiles ni acepta gates. Madurez 71.77%, 0/8, NO-GO.

The new logs include `inventory-gpu-observed.json`, `nvcc-version.log`, `cuobjdump-version.log`, `cuobjdump-sm61.log`, `nvidia-signature.log`, `nvidia-baseline.json` (when successfully observed), `memory-admission.jsonl`, and per-profile admission/monitor logs. File existence depends on reaching its phase. The original 4096 MiB admission is not lowered; release RAM/commit manually and use the explicit bounded wait if desired. No PowerShell execution-policy changes, signature bypass, new drive alias or rebuild.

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

## Direct upstream review (MCF-KCP-003)

R3 produce `UPSTREAM_REVIEW/REVIEW.json`, `gpu-validation.json`, `check_gpu_offload.log` y, cuando CPU/GPU son comparables, `speed-cpu.json`, `speed-gpu.json`, `speed_bench_compare.log`. Se incluyen en el índice de hashes de R3. Un fallo del diagnóstico secundario se conserva sin alterar el resultado o código de salida original de R3. No se realiza inferencia ni se modifica la máquina por esta revisión. Los scripts exactos y licencias se almacenan en `tools/certification/vendor/`; ver [procedencia](REUSE_ENGINEERING.md#mcf-kcp-003--extracción-literal-de-ingeniería-cierre-r3-sin-motor-alternativo).

Para reutilizar evidencia ya obtenida, sin volver a ejecutar servidores, desde el checkout canónico, seleccione explícitamente el directorio R3:

```powershell
$Root = 'C:\Users\Javier Iván Moya\Desktop\MINI_CHAT_FULL'
Set-Location -LiteralPath $Root
$Python = Get-Command python.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1
$Run = Get-ChildItem -LiteralPath (Join-Path $Root 'EVIDENCIAS') -Directory -Filter 'MCF_MEGACAMPANA_R3_*' |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (-not $Run) { throw 'Falta una campaña R3 local.' }
& $Python.Source -I -B tools/certification/review_runtime.py --run $Run.FullName
Write-Host "EXIT_CODE=$LASTEXITCODE"
```

Para comparar contra otro informe específico, añada `--baseline <directorio_R3_anterior>` (requiere 3 muestras frías por perfil comparable, misma revisión del runtime/driver/tuning/fixture y presupuesto/uso equivalente). Sale 0 si hay gate secundario positivo y comparación CPU/GPU ejecutada; 2 si hay ausencia de positivos, fallo en GPU, fallo de comparación de regresión o validación; 3 si evidencia/comparación parcial. El informe nuevo se guarda en `EVIDENCIAS/MCF_UPSTREAM_REVIEW_*/REVIEW.json`, no reescribe el original. Nunca es certificación ni acepta G3. Un PASS aislado no oculta FAIL/TIMEOUT de otro perfil. El script de Chimera se usa únicamente cuando existe baseline compatible. Las utilidades GGUF de KoboldCpp/llama.cpp son referencias ejecutables opcionales: sólo con el paquete gguf del upstream fijado y sus dependencias ya disponibles, en entorno LAB; no son necesarios para R3 y no se instala nada automáticamente.

## MCF-KCP-004: revisión reforzada (misma campaña R3)

`review_runtime.py --run <R3>` ahora exige `SUMMARY.json`, `server.log` y `telemetry.jsonl` de cada fase PASS. Se confrontan capas/buffers y muestras del registro original; un hash coincidente aislado no basta. No se cambia el resultado histórico de R3: el veredicto secundario se genera en un directorio nuevo. Si una observación antigua no contiene telemetría íntegra, reportará INCOMPLETE/FAIL secundario; no inventar evidencia ni editar recibos. Ejecutar nuevamente sólo la fase física necesaria según la campaña canónica, con autorización.

Con `--baseline <R3 anterior>` también genera `lemonade-regression.json` para comparaciones de tres muestras frías idénticas por perfil, revisión/driver/dispositivo e inventario exacto. WARN: tasa de decode cae 5% o más, TTFT aumenta 10% o más; CRITICAL: decode cae 15% o más. Ausencia de decode = PARTIAL, no cero. El umbral de Chimera sigue siendo simultáneamente >0.5 s y >20%. Exit 2 para incompatibilidad de evidencia GPU o regresión crítica; exit 3 para comparación parcial, falta de baseline comparable o WARN; exit 0 sólo diagnóstico completo sin esos bloqueos. Sin baseline no se ejecuta regresión. Los valores son diagnósticos, no política comercial ni acreditación de GTX1050. No hay instalación, descargas ni ejecución de IA en la revisión offline.

### MCF-UX-002

La generación nativa de la campaña física comprueba también que el filtro conserva el modelo admitido, no muestra progreso o presupuesto anterior después de cargar y sólo muestra el presupuesto tras inferencia real. Para revisión humana, usar el recorrido UX01–UX10 de [06_UX_UI.md](06_UX_UI.md), registrar resultado con el SHA exacto y conservar evidencias sintéticas. Los E2E no sustituyen evaluación de Narrator/DPI/alto contraste ni la aceptación del propietario.
