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
