# Deployment y CI/CD | RC03
DEV Windows x64, Rust MSVC, C++ Build Tools, Git/CMake/WebView2; Python 3.11+, .NET SDK y Node solo QA. LAB Windows runner. PROD objetivo ZIP portable sin herramientas dev. Sin cloud/IaC. CPU baseline, CUDA12 sm_61 GPU; no instalar drivers automáticamente.
Pipeline existente: checkout → cargo test/build → CMake/CTest → Python unittest → .NET build → Node syntax/test → checker SDLC. Bloquear si falla. Pendientes: pin actions SHA, Cargo.lock real, SBOM, avisos, artefacto verificado, smoke offline.
## Construcción
1. Checkout rama candidata y verificar Git. 2. Obtener upstream oficial, revisión y licencia. 3. scripts/build_engine.ps1 -Revision <sha upstream> -Profile cpu (gpu exige nvcc 12.x). 4. Revisar salida y copiar EXE + DLL requeridas a runtime/cpu o runtime/gpu; comparar SHA con referencia. 5. scripts/build_windows.ps1; verificar EXE dist. 6. Prueba ficticia con GGUF autorizado. 7. ZIP con licencias y manifiesto; extracción limpia. No auto-descarga.
## Rollback y release
Conservar dist previo y backup de datos con app cerrada; verificar copia antes de restaurar. Binarios separados de datos. No sobrescribir ni borrar GGUF ajenos. Fallo GPU: conservar CPU y contexto mínimo. Release solo G0–G7. No EXE ni modelos en Git. CI no alcanzó compilación por checkout; corregir ref/infra antes de afirmar build.

Corrección CI RC03: el runner registró incompatibilidad sha1/sha256. Checkout público sin credenciales ni acción externa, inicializando el formato correspondiente al SHA y verificando HEAD exacto antes de compilar. Si falla, detener; no hacer fallback a otra revisión. Pendiente validación del nuevo workflow.

## RC04 — actualización obligatoria
Requiere Rust 1.89 o posterior (dependencias pueden requerir versión más reciente). CI reconstruido sin YAML duplicado; formato SHA-1/SHA-256 según GITHUB_SHA, comprobar HEAD exacto. Checkout de commits intermedios RC04 PASS. Preparar runtime revisado en carpeta nueva usando `python tools/stage_runtime.py CARPETA_EXTRAIDA REFERENCIA_REVISADA.json runtime/cpu`; no sobrescribir una instalación, ni construir la confianza generando un hash del propio archivo dudoso. Referencia externa, revisión de licencia/attestation pendientes. Build de llama.cpp por perfil/revisión, CUDA12.x y sm_61 explícitos; `scripts/inspect_pascal.ps1 -Directory runtime/gpu` prueba presencia de objeto estático, no carga física. `build_windows.ps1` todavía no es empaquetador reproducible certificado. Conservar runtime y DB previa; cerrar la app antes de respaldar SQLite (WAL/SHM si presentes); no borrar lock file mientras app activa.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Pipeline y distribución actuales
Sólo main; checkout exacto SHA-256 preserva bytes; Python/SDLC, JS, Rust test/build, CMake/CTest, C# doctor, recepción CPU oficial atestada, CLI smoke, package/verify ZIP y E2E. Quality separado: lock, herramientas fijadas, SBOM y policy. No publicación comercial.
Windows LAB: Git, Rust MSVC fijado, Build Tools/CMake, WebView2, Python, Node y .NET para ingeniería. CUDA12 sólo GPU. Clonar main, verificar SHA, preparar runtime con acquire_runtime.ps1 y referencia revisada; build_windows.ps1, suite y stage/package/verify con inputs explícitos. Python/Node/.NET no residentes. No descargas/instalaciones en laptop sin permiso.
Artefacto histórico fff0a866, run 49212862676/artifacts/16717682007: ZIP interno 31,256,046 bytes, 61 archivos, SHA 524eb2b962e4c96151eb5e845e06551fa9b47ccc122fa9ca3bc4ca94520ff7ef, MATCH; E2E posterior FAIL. No release.
Instalación en directorio nuevo; verificar SHA exterior independiente, conservar anterior, no activar automáticamente. Backup SQLite online y recuperación como copias; rollback binario y datos necesita ensayo. No IaC cloud porque no hay servidor desplegado. GPU requiere SM61 y validación física.
