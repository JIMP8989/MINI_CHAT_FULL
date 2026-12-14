# Referencias y correcciones de insumos
Fuentes primarias consultadas 2026-12-13:
- https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md — flags, SSE, /props, /apply-template, /tokenize, auth.
- https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md — GGML_CUDA y arquitectura.
- https://github.com/ggml-org/llama.cpp/releases — distribución oficial.
- https://v2.tauri.app/reference/config/ — esquema v2 y frontendDist.
- https://v2.tauri.app/reference/javascript/api/namespacecore/ — Channel global.
- https://docs.nvidia.com/cuda/archive/13.0.1/cuda-toolkit-release-notes/index.html — retirada compilación Pascal en 13.
- https://docs.nvidia.com/cuda/archive/12.9.0/cuda-toolkit-release-notes/ — CUDA 12.x.
Insumos del propietario: especificación local-omen-chat y fragmentos Tauri/Rust/HTMX/Python. No se copiaron los fragmentos literalmente: mezclaban esquema Tauri 1/2, SSE partido por chunks, HTML sin escapar, CDN y POST tratado como GET, flag CUDA obsoleto y estimaciones de VRAM constantes. No se importaron repositorios secundarios sin revisar licencia/commit. Fuentes móviles no sustituyen fijar una versión exacta del motor.
