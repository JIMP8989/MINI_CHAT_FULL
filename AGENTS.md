# AGENTS.md — reglas de ingeniería de MINI CHAT FULL
Lee docs/DIRECTOR_MASTER_PROMPT.md, docs/HANDOFF_MAIN.md, docs/requirements.json y docs/12_QA.md antes de cambiar código. main es baseline de desarrollo, no distribución certificada. Respeta alcance Windows/llama.cpp/GGUF/8K y operación offline. No uses secretos, historiales reales, descargas o instalaciones en equipo del propietario sin autorización. Cambios pequeños con pruebas y commits, sin reset/force push ni eliminación de historial.
## Comprobaciones
- Python: python -m unittest discover -s tests -v; python tools/check_sdlc.py.
- JS: node --check de scripts modificados; node --test tests/*.cjs (enumerar archivos si el shell no expande glob).
- Rust: desde src-tauri, cargo fmt --check, cargo clippy --locked, cargo test --locked, cargo build --release --locked. Los lints son objetivo incremental; no afirmar que la línea base ya está limpia.
- C/C++: cmake -S core -B core/build; cmake --build core/build --config Release; ctest --test-dir core/build -C Release --output-on-failure.
- C#: dotnet build clients/HardwareDoctor/HardwareDoctor.csproj --configuration Release.
- PowerShell: revisar parámetros, códigos de salida y PSScriptAnalyzer; usar LAB desechable.
## Bloqueadores
Resolver primero advisory SQLite y licencias, luego sesión E2E, inferencia auténtica CPU 8192 y Pascal. No usar los candidatos con datos reales hasta cierre. No relajar deny.toml ni regenerar lock silenciosamente. Cambiar SHA de lock junto con lock revisado y pruebas. No ejecutar scripts de terceros sin verificar. No introducir servicios de automatización en el release.

## Política de rama única (orden expresa del propietario)
Usar únicamente main. No crear ramas temporales, de trabajo, release ni backup. Trabajar con commits pequeños, verificación de HEAD, actualizaciones no forzadas y CI en main. Conservar historial. No confundir integración de código con aceptación comercial. Si aparece otra rama, comprobar integración íntegra antes de eliminar su referencia; nunca borrar avances no integrados.
