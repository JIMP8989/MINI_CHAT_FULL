# Reutilización selectiva de ingeniería local — incremento RC02
El alcance sigue siendo chatbot compacto. Se transfieren conceptos de catálogo GGUF, admisión contextual, contratos de inferencia y comprobación de paquetes. Se reimplementan en código propio, sin incorporar código ni datos de repositorios privados en este repositorio público.
- Parser metadata-only con límites explícitos, claves duplicadas rechazadas y contexto de la arquitectura; no certifica tensores.
- Admisión fija: contexto nativo >= solicitado >= 8192; no extrapolación silenciosa.
- Verificación de un slot, autenticación y respuesta de tokenización.
- Inventario offline de archivos de runtime con SHA-256 y PE AMD64, comparación con referencia externa; no acredita proveedor.
- Probe Python de contrato autenticado loopback con prompt sintético corto.
Referencia pública consultada: https://github.com/JIMP8989/llama.cpp/tree/7d58ebd90fb169f49ef5c55c953ef8c8e1413096 (MIT). El identificador devuelto por el conector se usa como referencia documental, no como prueba de procedencia o compilación. No se copia un fork completo.
Excluido: agentes, RAG, herramientas ofensivas, automatización de terceros, aplicaciones empresariales, datos, credenciales, modelos y binarios. El producto mantiene un motor y un runtime principal.
Pendiente: diagnóstico VRAM real, estimación por geometría y tensores, Job Object, verificación obligatoria de runtime dentro de Rust, fixtures SSE, carga auténtica, prueba cercana a 8192 y Windows físico.

### Segundo incremento: recursos físicos
Windows GlobalMemoryStatusEx expuesto en UI mediante IPC y lectura pasiva. Script PowerShell opcional inventaría CPU/RAM y VRAM NVIDIA observada mediante nvidia-smi con firma válida y ruta fija. Si no hay lectura se marca UNKNOWN. Herramienta Python de cribado CPU para atención densa con F16, contexto fijo, geometría explícita y margen configurable. No se extrapola a híbridos, SSM, MoE ni cuantización KV; no selecciona capas automáticamente. No se publica código privado de los sistemas de origen.

## MCF-FS-001 — fuentes primarias contrastadas y aplicación
- `actions/runner-images#14738`: https://github.com/actions/runner-images/issues/14738. Mismo fallo DevToolsActivePort en windows-2025-vs2026; windows-2022 es hipótesis reproducible, no prueba de resolución en este proyecto hasta ver CI.
- https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/webdriver y https://tauri.app/develop/tests/webdriver/: arranque real, sesión W3C y separación de errores, sin desactivar controles.
- https://github.com/ggml-org/llama.cpp/blob/88405c1afe4557e6e90e078650d94d61a3a568aa/tools/server/README.md: contratos del tag bloqueado b13171, `/props`, plantilla, tokenizer, SSE y usage.
- https://docs.nvidia.com/cuda/archive/12.9.0/cuda-compiler-driver-nvcc/index.html y https://cmake.org/cmake/help/v3.31/prop_tgt/CUDA_ARCHITECTURES.html: detección nativa SM61 y arquitectura real de compilación. No certifican el binario ni la GPU física.
- Qwen 2.5 0.5B Instruct Q4_K_M: editor oficial, Apache-2.0, 491400032 bytes, contexto anunciado 32768. Identidad y revisión fijadas en `config/lab_model.lock.json`; solo CI LAB, no se incluye el modelo en el ZIP ni se convierte en modelo predeterminado. https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF
- IBM Granite 4.2 3B Q4_K_M: candidato físico no probado, Apache-2.0, 2244011552 bytes, SHA256 `e0406663965846ae22a403456eb826ccce5f450840491f71952f18a7cb78e7d5`, revisión `c40945d71cd90f249a56985e8155551a9188dc30`. Card base declara 128K nativos; configuración densa 40 capas/40 cabezas/8 KV/embedding 2560. Para 8192, estimación teórica KV F16 = 671088640 bytes, más archivo y margen 1.5 GiB del estimador vigente. No demuestra RAM disponible, VRAM libre, plantilla, latencia ni compatibilidad Pascal; requiere medir en el HP OMEN. https://huggingface.co/ibm-granite/granite-4.2-3b-GGUF/blob/c40945d71cd90f249a56985e8155551a9188dc30/granite-4.2-3b-Q4_K_M.gguf y https://huggingface.co/ibm-granite/granite-4.2-3b/blob/main/config.json. No se han descargado sus pesos.
