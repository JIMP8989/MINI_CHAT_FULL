# 13 · Deployment y CI/CD — Windows local

## MCF-NEUROSYMBOLIC-MASTER-001 — incremento N01 (17/12/2026)

No activar modelos opcionales nuevos en release hasta ejecutar sondas reales, luego benchmark ciego y pruebas físicas. No requiere Docker, WSL ni servicios externos. El esquema v6 exige validar migración/restore en LAB antes de distribución.


**14/12/2026.** Sólo main. Versión 0.1.0 portable de ingeniería, no MSI/NSIS ni publicación comercial. Candidato Windows ya compilado en CI. No utilizar datos reales. Revisión vigente del avance: TRACEABILITY.md; campaña física: CERTIFICATION_PHYSICAL.md.

## 1. Entornos y herramientas

| Entorno | Componentes | Datos y salida |
|---|---|---|
| DEV | Windows x64, Git, Rust/MSVC 1.100.1, C++ Build Tools, Python, Node, CMake, .NET | fuente y pruebas, no chats |
| CI | Windows runner desechable, herramientas fijadas, WebView2/EdgeDriver | builds, pruebas y ZIP/SBOM exactos |
| LAB físico | HP OMEN, cuenta local desechable nueva MCF-LAB; herramientas preparadas con autorización | modelo A/B ficticio, dos candidatos verificados, evidencia fuera del repo |
| Operación objetivo | Windows 11 x64/WebView2, EXE portable y runtime CPU/GPU | fuera de Git; no Python/Node/.NET residentes |
| GPU | CUDA Toolkit 12.x/MSVC compatible, CMake 61-real, NVML y driver compatibles | estático no sustituye ejecución GTX1050 |

No IaC cloud, Docker, WSL, servicio externo ni instalación silenciosa. Docker/WSL/PostgreSQL/Ollama/Electron prohibidos. WebView2 prerrequisito: para Windows limpio offline se debe preparar y verificar el instalador standalone apropiado con autorización, ensayo no acreditado. https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution .

## 2. Reconstrucción controlada desde cero

1. En entorno autorizado, obtener main, verificar HEAD completo en Git y árbol limpio. No generar ramas. Registrar fuente exacta y herramienta; conservar lock, verificar toolchain y cargo build --release --locked; no actualizar lock silenciosamente.
2. Preparar CPU con scripts/acquire_runtime.ps1 -OutputDirectory <nueva-carpeta> sólo donde esté autorizada la descarga: usa asset oficial b13171 fijado en runtime.lock.json, verifica tamaño/SHA y atestación antes de recepción. Integrar el runtime revisado y referencia independiente en las rutas canónicas; no copiar sólo EXE.
3. Para GPU autorizada seguir scripts/certification/01_BUILD_CUDA_PASCAL.ps1 -Compile, revisión estática de objetos y DLL, staging nuevo con referencia independiente: python tools/stage_runtime.py <directorio-extraido> <referencia-revisada.json> runtime/gpu. No instalar driver, cambiar PATH global ni aceptar hash autogenerado de ficheros dudosos como identidad.
4. Construir paquete en ruta nueva, sin fuente sucia: ./scripts/build_windows.ps1 -OutputZip RUTA_NUEVA.zip; -IncludeGpu sólo después de staging GPU verificado. No usar AllowUnpinnedCandidate como bypass. Guardar SHA exterior independiente, inventario de archivos y licencias.
5. Verificar candidato y preparar en carpeta nueva con ./scripts/install_candidate.ps1 -ZipPath <zip> -ExpectedSha256 <sha-verificado> -NewDirectory <nueva-carpeta>. No reemplazar ni activar automáticamente. Ejecutar sólo LAB, modelos de licencia/hash conocidos.
6. Validar arranque, CPU 8192, E2E, persistencia, recuperación, GPU y offline/rollback. Si cambia fuente de producto, nueva revisión exacta y candidato. No promover release hasta 8/8.

## 3. Pipelines existentes

| Pipeline | Orden |
|---|---|
| ci.yml | checkout exacto SHA-256 → parse PowerShell → certificación Plan → Python/SDLC → JS → Rust tests/build → CTest/C# → build evidence → runtime CPU atestado → CLI smoke → ZIP → staging verificado → desktop sin modelo → CPU GGUF 8192 próximo al límite → desktop multivuelta A/B/A → reinicio → evidencias/capturas |
| quality.yml | checkout → lock graph → herramientas audit fijadas → CycloneDX SBOM → cargo-deny → evidencia |

No saltar pruebas, no cambiar capacidades de la app para automatización. Los workflows de integración y quality son independientes; CI verde no equivale a G0 aceptado. Consultar runs exactos por revisión. La revisión de entrada 76d2f7ae tuvo candidate 49358004234 y audit 49358003968 SUCCESS. MCF-INT-001 56148f60 tuvo audit 49373105975 SUCCESS y candidate 49373106206; el estado preciso se documenta en TRACEABILITY.md.

## 4. Instalación, rollback y liberación

Preparar A anterior y B actual en carpetas nuevas con SHA independientes; cerrar app antes de alternar. Backup online verificable y comparar registros originales; importación como copias no reemplaza SQLite. No abrir versión incompatible con datos reales. En LAB, demostrar rechazo de candidato alterado/runtime ausente, recuperación de versión anterior, inferencia real y preservación estructural de datos. El orquestador físico preexistente junta ocho recibos y el certificado; su salida 80 significa revisión técnica, no GO. No activar release comercial, ni publicar pesos, ni reusar PASS.
