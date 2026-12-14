# Deployment y CI/CD | RC03
DEV Windows x64, Rust MSVC, C++ Build Tools, Git/CMake/WebView2; Python 3.11+, .NET SDK y Node solo QA. LAB Windows runner. PROD objetivo ZIP portable sin herramientas dev. Sin cloud/IaC. CPU baseline, CUDA12 sm_61 GPU; no instalar drivers automáticamente.
Pipeline existente: checkout → cargo test/build → CMake/CTest → Python unittest → .NET build → Node syntax/test → checker SDLC. Bloquear si falla. Pendientes: pin actions SHA, Cargo.lock real, SBOM, avisos, artefacto verificado, smoke offline.
## Construcción
1. Checkout rama candidata y verificar Git. 2. Obtener upstream oficial, revisión y licencia. 3. scripts/build_engine.ps1 -Revision <sha upstream> -Profile cpu (gpu exige nvcc 12.x). 4. Revisar salida y copiar EXE + DLL requeridas a runtime/cpu o runtime/gpu; comparar SHA con referencia. 5. scripts/build_windows.ps1; verificar EXE dist. 6. Prueba ficticia con GGUF autorizado. 7. ZIP con licencias y manifiesto; extracción limpia. No auto-descarga.
## Rollback y release
Conservar dist previo y backup de datos con app cerrada; verificar copia antes de restaurar. Binarios separados de datos. No sobrescribir ni borrar GGUF ajenos. Fallo GPU: conservar CPU y contexto mínimo. Release solo G0–G7. No EXE ni modelos en Git. CI no alcanzó compilación por checkout; corregir ref/infra antes de afirmar build.

Corrección CI RC03: el runner registró incompatibilidad sha1/sha256. Checkout público sin credenciales ni acción externa, inicializando el formato correspondiente al SHA y verificando HEAD exacto antes de compilar. Si falla, detener; no hacer fallback a otra revisión. Pendiente validación del nuevo workflow.
