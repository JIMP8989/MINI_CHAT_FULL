# MCF-CLOSE-003 — physical certification campaign
Status: implementation and laboratory tests; **not physically certified**. No accepted gate is created by these files. Only the owner can accept G7; local JSON hashes are consistency checks, not signatures or independent attestations.

**Evidence cut (2026-12-14):** engineering revision 56148f605a88aac99ef80658e3b266b584ff0523f20e9c98407b8f6e090c3661, candidate 49373106206 and quality 49373105975 SUCCESS; lab CPU 8192 and desktop authentic GGUF passed. Neither CI nor this documentation certifies the owner's physical GTX 1050, offline isolation, rollback or UX. Start with the current revision and exact same-revision artifact/SBOM, not a historical candidate; see TRACEABILITY.md.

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
