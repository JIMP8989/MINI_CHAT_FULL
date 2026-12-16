# MCF-REF-001 — Revisión y transferencia de referencias (15/12/2026)

## Resultado y alcance

125 entradas (incluyen alias y alternativas de corrección, no 125 repositorios distintos). 110 metadatos y 110 fragmentos README obtenidos de GitHub, 14 rutas no resueltas y 1 organización sin repo concreto. Se consultaron 30 rutas de archivos fuente prioritarios: 25 recuperadas, 5 no recuperadas; hasta 180 líneas cada una. No constituye lectura exhaustiva de cada línea, auditoría jurídica ni evaluación de dependencias. El blob del README y la URL/branch se registran cuando se observaron. No es un lock de dependencias ejecutables.

**Decisión:** Tauri v2 + WebView2 + Rust + DOM/CSS/JS + SQLite + llama.cpp fijado permanecen. Sin Next.js, Node residente, Postgres, Docker, WSL, Ollama, múltiples motores, nube o APIs de pago. No copiar código con licencia copyleft/especial/no acreditada sin revisión; ningún código upstream nuevo vendorizado. No se afirma que 99 capas quepan ni que un modelo alcance 77 tok/s. Conservar contexto mínimo 8192 y CUDA 12.x SM61: [NVIDIA retiró la compilación offline Pascal en CUDA 13](https://docs.nvidia.com/cuda/cuda-features-archive/).

## Implementación MCF

- frontend/research.js: selección explícita UTF-8, 8 archivos/256 KiB por archivo/1 MiB total; fragmentos con números de línea; BM25 y cobertura léxica, fusión RRF; máximo 4 resultados, contexto añadido hasta 6144 bytes. No vector ni GraphRAG. Método RRF contrastado con [LlamaIndex QueryFusionRetriever](https://github.com/run-llama/llama_index/blob/main/llama-index-core/llama_index/core/retrievers/fusion_retriever.py), implementación original JS con rangos desde uno y deduplicación.
- frontend/index.html, app.js, style.css: panel opcional, consulta, vista previa exacta, inserción manual en borrador; nada se envía automáticamente. El corpus se descarta al cambiar de chat o enviar; los extractos enviados se guardan junto al mensaje y sus respaldos/exportaciones. Texto de archivos no confiable: se delimita y no se ejecuta, sin prometer inmunidad a prompt injection ni citas correctas del modelo.
- frontend/conversation.js: perfiles Precisión/Equilibrado/Creativo, aplicados bajo acción explícita; no cambian contexto, GPU, semilla, modelo ni salida.
- tests/test_research.cjs, tests/test_ux_simulation.cjs y tests/e2e/desktop_smoke.py: pruebas de límites, Unicode, ranking, separación, inserción, preservación del historial y carrera asíncrona. La nueva prueba WebView2 se añadió pero no se ha ejecutado localmente. CI incluye nuevo módulo.
- Motor ya existente: [llama.cpp server README](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md), no descargar latest ni reemplazar binarios históricos.
- LM Studio: [referencia funcional de catálogo y API local](https://lmstudio.ai/docs/app/offline), no clon ni transferencia de código propietario.
- Alias canonical: [A2A](https://github.com/a2aproject), [Modal SDK](https://github.com/modal-labs/modal-client), R2R [README web](https://github.com/SciPhi-AI/R2R/blob/main/README.md) visible aunque conector API no resuelto. No atribuir fraude sin evidencia.

## Decisiones por proyecto y ruta crítica

| Prioridad | Proyecto | Criterio |
|---|---|---|
| P0 | MCF | CI exacta, R8 físico CPU/GPU 8192, recuperación, offline/rollback, revisión humana. |
| P1 | MCF | Chat y fuentes locales; prueba WebView2, conservar candidato histórico. |
| P1 | NEBULA | Ingesta/URL consentida, procedencia por página, benchmark español y presupuesto RAM. |
| P1 | NEXUSAGENT | DAG y checkpoint SQLite, un trabajador de inferencia, límites y aprobación humana. |
| P1 | THUNDERSTORM | Diff revisable y prueba en aislamiento acreditado; no ejecutar host. |
| P2 | OCR, vector, grafo, multiagente, web | Evaluación de utilidad y recursos; licencia de código/pesos y compatibilidad por separado. |
| BLOQUEADO | Sandbox | No proveedor local acreditado bajo restricciones; denegar código generado, no simular aislamiento. |

Sólo se actualiza MINI_CHAT_FULL. No se han modificado NEBULA, THUNDERSTORM ni NEXUSAGENT. Las asignaciones no son implementaciones. Las referencias son independientes y muchas se solapan. No ejecutar varios GGUF simultáneos sin evidencia de recursos. Se conserva 73.39%, 0/8, NO-GO.

## Registro individual

Verificado = metadatos + fragmento README; no certificación de licencia, compatibilidad ni revisión completa. NOASSERTION/null = revisar licencia por archivo. No resuelto no implica inexistencia.

| Referencia | Licencia reportada | Estado | Destino y aplicación |
|---|---|---|---|
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | MIT | verified | MCF — Motor fijado: SSE, props, un slot, tokenización completa. |
| [LostRuins/koboldcpp](https://github.com/LostRuins/koboldcpp) | AGPL-3.0 | verified | MCF — Admisión y portabilidad KCP ya aplicadas; no copiar AGPL. |
| [ollama/ollama](https://github.com/ollama/ollama) | MIT | verified | MCF — Modelfile → perfiles de muestreo explícitos; no daemon Ollama. |
| [mudler/LocalAI](https://github.com/mudler/LocalAI) | MIT | verified | MCF — Contrato OpenAI-compatible; no servidor Go. |
| [Mozilla-Ocho/llamafile](https://github.com/Mozilla-Ocho/llamafile) | no determinada | not_verified | MCF — Alias histórico llamafile; resolver mozilla-ai. |
| [mozilla-ai/llamafile](https://github.com/mozilla-ai/llamafile) | NOASSERTION | verified | MCF — Empaquetado offline; no nuevo motor monolítico. |
| [oobabooga/textgen](https://github.com/oobabooga/textgen) | AGPL-3.0 | verified | MCF — Presets editables sin Gradio/AGPL. |
| [vllm-project/vllm](https://github.com/vllm-project/vllm) | Apache-2.0 | verified | FUERA — Batching de servidor, no apropiado para 4 GiB. |
| [open-webui/open-webui](https://github.com/open-webui/open-webui) | NOASSERTION | verified | MCF — Historial y fuentes: conservar SQLite; no Svelte/FastAPI/licencia especial. |
| [janhq/jan](https://github.com/janhq/jan) | NOASSERTION | verified | MCF — Separación UI/motor y catálogo; conservar IPC Tauri. |
| [LibreChat-AI/LibreChat](https://github.com/LibreChat-AI/LibreChat) | MIT | verified | MCF — Acciones de conversación y adaptador; no sumar proveedores. |
| [Mintplex-Labs/anything-llm](https://github.com/Mintplex-Labs/anything-llm) | MIT | verified | MCF — Documentos→fragmentos: panel de fuentes implementado sin LanceDB. |
| [nomic-ai/gpt4all](https://github.com/nomic-ai/gpt4all) | MIT | verified | MCF — Perfil CPU y selección simple; no motor alternativo. |
| [fmaclen/hollama](https://github.com/fmaclen/hollama) | MIT | verified | MCF — Minimalismo; sin Ollama. |
| [SillyTavern/SillyTavern](https://github.com/SillyTavern/SillyTavern) | AGPL-3.0 | verified | MCF — Presets; no roleplay ni código AGPL. |
| [kwaroran/RisuAI](https://github.com/kwaroran/RisuAI) | GPL-3.0 | verified | MCF — Memoria narrativa sólo con cambio de alcance; GPL. |
| [agnaistic/agnai](https://github.com/agnaistic/agnai) | AGPL-3.0 | verified | MCF — Grupos y personajes fuera de ruta crítica; AGPL. |
| [shadcn/ui](https://github.com/shadcn/ui) | no determinada | not_verified | MCF — Alias movido; shadcn-ui/ui es referencia. |
| [assistant-ui/assistant-ui](https://github.com/assistant-ui/assistant-ui) | MIT | verified | MCF — Composer accesible y ramas; controles nativos existentes. |
| [vercel/ai-elements](https://github.com/vercel/ai-elements) | NOASSERTION | verified | MCF — Mensajes y fuentes; panel propio sin React. |
| [vercel/ai-chatbot](https://github.com/vercel/ai-chatbot) | no determinada | not_verified | MCF — Alias movido; vercel/chatbot. |
| [NYC/prompt-kit](https://github.com/NYC/prompt-kit) | no determinada | not_verified | MCF — Ruta incorrecta; ibelick/prompt-kit. |
| [ibelick/prompt-kit](https://github.com/ibelick/prompt-kit) | MIT | verified | MCF — Entrada compacta con acciones progresivas; panel de fuentes. |
| [kokonut-labs/kokonutui](https://github.com/kokonut-labs/kokonutui) | MIT | verified | MCF — Aprobación de herramientas sólo con ejecutor real. |
| [CopilotKit/CopilotKit](https://github.com/CopilotKit/CopilotKit) | MIT | verified | MCF — UI de resultados tipados; no ejecutar HTML generado. |
| [tailwindlabs/tailwindcss](https://github.com/tailwindlabs/tailwindcss) | MIT | verified | MCF — Tokens CSS existentes, no pipeline nuevo. |
| [radix-ui/primitives](https://github.com/radix-ui/primitives) | MIT | verified | MCF — Semántica y teclado con controles nativos. |
| [lucide-icons/lucide](https://github.com/lucide-icons/lucide) | NOASSERTION | verified | MCF — Iconos: revisar licencia dual antes de copiar. |
| [motiondivision/motion](https://github.com/motiondivision/motion) | MIT | verified | MCF — Movimiento reducido, sin librería residente. |
| [firecrawl/firecrawl](https://github.com/firecrawl/firecrawl) | AGPL-3.0 | verified | NEBULA — Web a Markdown con procedencia; sin Docker/cloud AGPL. |
| [browser-use/browser-use](https://github.com/browser-use/browser-use) | MIT | verified | NEBULA — Snapshot y acciones autorizadas; no logins/compras automáticos. |
| [unclecode/crawl4ai](https://github.com/unclecode/crawl4ai) | Apache-2.0 | verified | NEBULA — Extracción a Markdown y URL/hash, validar Windows. |
| [microsoft/playwright](https://github.com/microsoft/playwright) | Apache-2.0 | verified | NEBULA — E2E por DOM; usar WebDriver nativo existente. |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | Apache-2.0 | verified | NEBULA — Snapshot de accesibilidad acotado, MCP opcional. |
| [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp) | BSD-3-Clause | verified | NEBULA — CDP con sesión aislada; no adjuntar navegador personal. |
| [browserbase/stagehand](https://github.com/browserbase/stagehand) | MIT | verified | NEBULA — Observar antes de actuar; no cloud obligatorio. |
| [Skyvern-AI/skyvern](https://github.com/Skyvern-AI/skyvern) | AGPL-3.0 | verified | NEBULA — Workflows visuales, peso y AGPL limitan adopción. |
| [searxng/searxng](https://github.com/searxng/searxng) | AGPL-3.0 | verified | NEBULA — Metabúsqueda consentida; no servicio Docker. |
| [ScrapeGraphAI/Scrapegraph-ai](https://github.com/ScrapeGraphAI/Scrapegraph-ai) | MIT | verified | NEBULA — JSON estructurado con validación y procedencia. |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | MIT | verified | NEXUSAGENT — Grafo/checkpoint sobre SQLite, no framework chat. |
| [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) | MIT | verified | NEXUSAGENT — Roles secuenciales con presupuesto de recursos. |
| [microsoft/agent-framework](https://github.com/microsoft/agent-framework) | MIT | verified | NEXUSAGENT — Director y handoff, sólo un trabajador de inferencia. |
| [microsoft/autogen](https://github.com/microsoft/autogen) | CC-BY-4.0 | verified / archivado | NEXUSAGENT — Archivado; group chat histórico, evitar API obsoleta. |
| [FoundationAgents/MetaGPT](https://github.com/FoundationAgents/MetaGPT) | MIT | verified | NEXUSAGENT — PRD/diseño/código/QA por etapas auditables. |
| [bytedance/deer-flow](https://github.com/bytedance/deer-flow) | MIT | verified | NEXUSAGENT — Investigación larga con artefactos citados. |
| [langgenius/dify](https://github.com/langgenius/dify) | NOASSERTION | verified | NEXUSAGENT — Editor de flujos; licencia y servicios por revisar. |
| [agno-agi/agno](https://github.com/agno-agi/agno) | Apache-2.0 | verified | NEXUSAGENT — Registro de agentes/herramientas, medir runtime. |
| [openai/openai-agents-python](https://github.com/openai/openai-agents-python) | MIT | verified | NEXUSAGENT — Handoffs, tools y tracing; sin proveedor pago obligatorio. |
| [openai/swarm](https://github.com/openai/swarm) | MIT | verified | NEXUSAGENT — Patrón histórico, no SDK duplicado. |
| [ag2ai/ag2](https://github.com/ag2ai/ag2) | Apache-2.0 | verified | NEXUSAGENT — Group chat con terminación, verificar API propia. |
| [langchain-ai/langgraph-swarm-py](https://github.com/langchain-ai/langgraph-swarm-py) | MIT | verified / archivado | NEXUSAGENT — Archivado; handoff/checkpoint como referencia. |
| [google/adk-python](https://github.com/google/adk-python) | Apache-2.0 | verified | NEXUSAGENT — Secuencia/paralelo/loop limitado, no duplicar frameworks. |
| [google/A2A](https://github.com/google/A2A) | no determinada | not_verified | NEXUSAGENT — Alias movido a a2aproject/A2A. |
| [temporalio/temporal](https://github.com/temporalio/temporal) | MIT | verified | NEXUSAGENT — Idempotencia y reintento local; no clúster. |
| [inngest/inngest](https://github.com/inngest/inngest) | NOASSERTION | verified | NEXUSAGENT — Eventos durables, no plataforma serverless. |
| [anomalyco/opencode](https://github.com/anomalyco/opencode) | MIT | verified | THUNDERSTORM — Permisos allow/ask/deny, edición por diff. |
| [cline/cline](https://github.com/cline/cline) | Apache-2.0 | verified | THUNDERSTORM — Plan/Act y checkpoints, no marketplace autoejecutable. |
| [All-Hands-AI/OpenHands](https://github.com/All-Hands-AI/OpenHands) | no determinada | not_verified | THUNDERSTORM — Alias movido a OpenHands/OpenHands. |
| [SWE-agent/SWE-agent](https://github.com/SWE-agent/SWE-agent) | MIT | verified | THUNDERSTORM — Issue→diff→test con límite; sin ejecución host. |
| [SWE-agent/mini-SWE-agent](https://github.com/SWE-agent/mini-SWE-agent) | MIT | verified | THUNDERSTORM — Loop pequeño, no ejecutar sin aislamiento. |
| [Aider-AI/aider](https://github.com/Aider-AI/aider) | Apache-2.0 | verified | THUNDERSTORM — Mapa del repo y disciplina Git con rutas autorizadas. |
| [Kilo-Org/kilocode](https://github.com/Kilo-Org/kilocode) | MIT | verified | THUNDERSTORM — Modos y permisos por herramienta. |
| [aaif-goose/goose](https://github.com/aaif-goose/goose) | Apache-2.0 | verified | THUNDERSTORM — MCP con manifiesto y denegación por defecto. |
| [earendil-works/pi](https://github.com/earendil-works/pi) | MIT | verified | THUNDERSTORM — Sesiones/compaction; preservar checkpoints. |
| [anthropics/claude-code](https://github.com/anthropics/claude-code) | no determinada | verified | THUNDERSTORM — Permisos/plan, licencia no acreditada para copiar. |
| [openai/codex](https://github.com/openai/codex) | Apache-2.0 | verified | THUNDERSTORM — Sandbox y aprobación; no emular aislamiento inexistente. |
| [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) | Apache-2.0 | verified | THUNDERSTORM — Plan/herramientas, no proveedor obligatorio. |
| [HKUDS/nanobot](https://github.com/HKUDS/nanobot) | MIT | verified | NEXUSAGENT — Proceso pequeño, sin conectar mensajería personal. |
| [anthropics/skills](https://github.com/anthropics/skills) | no determinada | verified | NEXUSAGENT — Skills bajo demanda, auditar licencia por skill. |
| [doobidoo/mcp-memory-service](https://github.com/doobidoo/mcp-memory-service) | Apache-2.0 | verified | NEXUSAGENT — Memoria con espacios y borrado; no servicio en MCF. |
| [humanlayer/humanlayer](https://github.com/humanlayer/humanlayer) | Apache-2.0 | verified | NEXUSAGENT — Aprobación humana fuera del control del modelo. |
| [run-llama/llama_index](https://github.com/run-llama/llama_index) | MIT | verified | MCF — QueryFusionRetriever: RRF léxico propio en research.js. |
| [langchain-ai/langchain](https://github.com/langchain-ai/langchain) | MIT | verified | MCF — Separar retriever, fusión y prompt; sin framework. |
| [SciPhi-AI/R2R](https://github.com/SciPhi-AI/R2R) | no determinada | not_verified | NEBULA — Ingest/search/RAG; API no resuelta; README web confirma proyecto. |
| [qdrant/qdrant](https://github.com/qdrant/qdrant) | Apache-2.0 | verified | NEBULA — Vectorial filtrado; evaluar standalone, no residente. |
| [chroma-core/chroma](https://github.com/chroma-core/chroma) | Apache-2.0 | verified | NEBULA — Vector local; medir dependencia y RAM. |
| [lancedb/lancedb](https://github.com/lancedb/lancedb) | Apache-2.0 | verified | NEBULA — Índice embebido; comparar con BM25. |
| [pgvector/pgvector](https://github.com/pgvector/pgvector) | NOASSERTION | verified | FUERA — PostgreSQL prohibido. |
| [FlagOpen/FlagEmbedding](https://github.com/FlagOpen/FlagEmbedding) | MIT | verified | NEBULA — Embeddings/rerank CPU; licencia pesos y benchmark español. |
| [embeddings-benchmark/mteb](https://github.com/embeddings-benchmark/mteb) | Apache-2.0 | verified | NEBULA — Benchmark embeddings, no cifras sin medición. |
| [parthsarthi03/raptor](https://github.com/parthsarthi03/raptor) | MIT | verified | NEBULA — Árbol de resúmenes; coste antes de adoptar. |
| [opendatalab/MinerU](https://github.com/opendatalab/MinerU) | NOASSERTION | verified | NEBULA — PDF complejo; validar pesos/licencia y memoria. |
| [docling-project/docling](https://github.com/docling-project/docling) | MIT | verified | NEBULA — Ingesta documental con página y coordenadas. |
| [datalab-to/marker](https://github.com/datalab-to/marker) | Apache-2.0 | verified | NEBULA — PDF→Markdown; revisar pesos y CPU. |
| [datalab-to/surya](https://github.com/datalab-to/surya) | Apache-2.0 | verified | NEBULA — OCR/layout; no asumir GPU Pascal. |
| [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) | Apache-2.0 | verified | NEBULA — OCR multilingüe; medir CPU español. |
| [tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract) | Apache-2.0 | verified | NEBULA — OCR CPU candidato; verificar idiomas/binarios. |
| [JaidedAI/EasyOCR](https://github.com/JaidedAI/EasyOCR) | Apache-2.0 | verified | NEBULA — OCR Torch CPU opcional. |
| [mindee/doctr](https://github.com/mindee/doctr) | Apache-2.0 | verified | NEBULA — OCR estructurado; consumo no medido. |
| [Unstructured-IO/unstructured](https://github.com/Unstructured-IO/unstructured) | Apache-2.0 | verified | NEBULA — Normalización y chunking con límites. |
| [microsoft/markitdown](https://github.com/microsoft/markitdown) | MIT | verified | MCF — Conversión documental; MCF sólo texto UTF-8, sin conversor. |
| [allenai/olmocr](https://github.com/allenai/olmocr) | Apache-2.0 | verified | NEBULA — VLM pesado, 4 GiB insuficientes sin evidencia. |
| [microsoft/graphrag](https://github.com/microsoft/graphrag) | MIT | verified | NEBULA — Grafo de entidades y comunidades; no servicio externo. |
| [HKUDS/LightRAG](https://github.com/HKUDS/LightRAG) | MIT | verified | NEBULA — Señales combinadas; MCF sólo léxico, grafo pendiente. |
| [gusye1234/nano-graphrag](https://github.com/gusye1234/nano-graphrag) | MIT | verified | NEBULA — Pipeline pequeño de entidades, no grafo simulado. |
| [OSU-NLP-Group/HippoRAG](https://github.com/OSU-NLP-Group/HippoRAG) | MIT | verified | NEBULA — PPR multihop, validar corpus y memoria. |
| [getzep/graphiti](https://github.com/getzep/graphiti) | Apache-2.0 | verified | NEXUSAGENT — Memoria temporal, no Neo4j obligatorio. |
| [topoteretes/cognee](https://github.com/topoteretes/cognee) | Apache-2.0 | verified | NEXUSAGENT — Memoria con procedencia y espacios. |
| [neo4j/neo4j-graphrag-python](https://github.com/neo4j/neo4j-graphrag-python) | NOASSERTION | verified | FUERA — Neo4j externo no requerido. |
| [OpenSPG/KAG](https://github.com/OpenSPG/KAG) | Apache-2.0 | verified | NEBULA — Razonamiento lógico con fuentes; no simular grafo. |
| [awslabs/unified-kg-rag-on-aws](https://github.com/awslabs/unified-kg-rag-on-aws) | Apache-2.0 | verified | NEBULA — Benchmark híbrido/RRF, sin AWS obligatorio. |
| [assafelovic/gpt-researcher](https://github.com/assafelovic/gpt-researcher) | Apache-2.0 | verified | NEBULA — Consulta, recolección, síntesis y publicación; MCF sólo fuentes locales. |
| [LearningCircuit/local-deep-research](https://github.com/LearningCircuit/local-deep-research) | MIT | verified | NEBULA — Investigación con control egress; sin Ollama/Docker. |
| [stanford-oval/storm](https://github.com/stanford-oval/storm) | MIT | verified | NEBULA — Perspectivas/esquema y evidencias antes de síntesis. |
| [ItzCrazyKns/Vane](https://github.com/ItzCrazyKns/Vane) | MIT | verified | NEBULA — Respuesta citada; web sólo con consentimiento. |
| [miurla/morphic](https://github.com/miurla/morphic) | Apache-2.0 | verified | NEBULA — Resultados estructurados, tipos admitidos, no HTML de modelo. |
| [e2b-dev/e2b](https://github.com/e2b-dev/e2b) | Apache-2.0 | verified | BLOQUEADO — Cloud/microVM, no compatible sin autorización. |
| [e2b-dev/infra](https://github.com/e2b-dev/infra) | no determinada | not_verified | BLOQUEADO — Infra no resuelta, no afirmar sandbox operativo. |
| [daytonaio/daytona](https://github.com/daytonaio/daytona) | no determinada | verified / archivado | BLOQUEADO — Archivado, sin incorporar SDK remoto antiguo. |
| [opencoredev/sandbox-sdk](https://github.com/opencoredev/sandbox-sdk) | MIT | verified | BLOQUEADO — Abstracción de proveedores no es aislamiento. |
| [opensandbox](https://github.com/opensandbox) | no determinada | organization_only | BLOQUEADO — Organización sin ruta de repo inequívoca. |
| [docker/sandbox](https://github.com/docker/sandbox) | no determinada | not_verified | BLOQUEADO — Ruta no resuelta y Docker prohibido. |
| [vercel/sandbox](https://github.com/vercel/sandbox) | Apache-2.0 | verified | BLOQUEADO — Sandbox remoto exige servicio. |
| [modal-labs/modal](https://github.com/modal-labs/modal) | no determinada | not_verified | BLOQUEADO — Ruta incorrecta; modal-client confirmado. |
| [shadcn-ui/ui](https://github.com/shadcn-ui/ui) | MIT | verified | MCF — shadcn canonical: foco, estados, variantes sin React. |
| [vercel/chatbot](https://github.com/vercel/chatbot) | NOASSERTION | verified | MCF — Vercel Chatbot canonical: streaming/acciones, no Next/Postgres/Blob. |
| [a2aproject/A2A](https://github.com/a2aproject/A2A) | Apache-2.0 | verified | NEXUSAGENT — A2A canonical: contratos interproceso, ejecución segura primero. |
| [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands) | MIT | verified | THUNDERSTORM — OpenHands canonical: aislamiento necesario; sin Docker. |
| [SciPhi-AI/R2R](https://github.com/SciPhi-AI/R2R) | no determinada | not_verified | NEBULA — R2R API no resuelta, fuente web visible. |
| [OpenSandbox/OpenSandbox](https://github.com/OpenSandbox/OpenSandbox) | no determinada | not_verified | BLOQUEADO — OpenSandbox candidato no resuelto. |
| [alibaba/OpenSandbox](https://github.com/alibaba/OpenSandbox) | no determinada | not_verified | BLOQUEADO — Alibaba/OpenSandbox no resuelto. |
| [modal-labs/modal-client](https://github.com/modal-labs/modal-client) | Apache-2.0 | verified | BLOQUEADO — SDK Modal confirmado, ejecución remota no admitida. |
| [microsoft/semantic-kernel](https://github.com/microsoft/semantic-kernel) | MIT | verified | NEXUSAGENT — Semantic Kernel adicional, no duplicar frameworks. |
| [RapidAI/RapidOCR](https://github.com/RapidAI/RapidOCR) | Apache-2.0 | verified | NEBULA — RapidOCR candidato CPU, modelos/ONNX/licencia. |
| [pymupdf/RAG](https://github.com/pymupdf/RAG) | no determinada | not_verified | NEBULA — PyMuPDF candidato no resuelto, licencia por verificar. |

## Archivos seleccionados

| Referencia / ruta | Resultado |
|---|---|
| [assafelovic/gpt-researcher / gpt_researcher/agent.py](https://github.com/assafelovic/gpt-researcher/blob/main/gpt_researcher/agent.py) | read · 180 líneas · blob 444a1796dc9336dfc4498cb9e4875afa59a58fac |
| [assistant-ui/assistant-ui / packages/react/src/legacy-runtime/runtime-cores/local/LocalRuntimeCore.ts](https://github.com/assistant-ui/assistant-ui) | not_read |
| [browser-use/browser-use / browser_use/agent/service.py](https://github.com/browser-use/browser-use/blob/main/browser_use/agent/service.py) | read · 180 líneas · blob 751fac2342c84087ac7428a34d08fe1abcc72687 |
| [e2b-dev/E2B / packages/js-sdk/src/sandbox/sandbox.ts](https://github.com/e2b-dev/E2B) | not_read |
| [ggml-org/llama.cpp / tools/server/README.md](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) | read · 180 líneas · blob 6bc5328a4631969bd28837acb9b9a5aca55f2750 |
| [ggml-org/llama.cpp / tools/server/server-context.cpp](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/server-context.cpp) | read · 180 líneas · blob 5fddbbf48eae3efc10135ff545a0d01578a783d7 |
| [HKUDS/LightRAG / lightrag/operate.py](https://github.com/HKUDS/LightRAG/blob/main/lightrag/operate.py) | read · 180 líneas · blob 08fcbb053edca7fea9259c329b1c7b5dc351d9bc |
| [ibelick/prompt-kit / components/prompt-kit/prompt-input.tsx](https://github.com/ibelick/prompt-kit/blob/main/components/prompt-kit/prompt-input.tsx) | read · 180 líneas · blob 121e19ac76b322943452ae55d4dee2429aeb5610 |
| [janhq/jan / web-app/src/hooks/useChat.ts](https://github.com/janhq/jan) | not_read |
| [janhq/jan / web-app/src/lib/completion.ts](https://github.com/janhq/jan/blob/main/web-app/src/lib/completion.ts) | read · 167 líneas · blob 75db7eaf533243e3d2e00d8c0fa9e7fb37cb96dc |
| [langchain-ai/langchain / libs/langchain/langchain/retrievers/ensemble.py](https://github.com/langchain-ai/langchain) | not_read |
| [langchain-ai/langgraph / libs/langgraph/langgraph/graph/state.py](https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/langgraph/graph/state.py) | read · 180 líneas · blob 9e90b5bc07fc7103bbb697d815b0406466f723f5 |
| [LostRuins/koboldcpp / koboldcpp.py](https://github.com/LostRuins/koboldcpp/blob/concedo/koboldcpp.py) | read · 180 líneas · blob fffabb7c4520aaf5b759f70ceae110b20f724d92 |
| [microsoft/graphrag / packages/graphrag/graphrag/query/structured_search/local_search/search.py](https://github.com/microsoft/graphrag/blob/main/packages/graphrag/graphrag/query/structured_search/local_search/search.py) | read · 180 líneas · blob 728bbcc24688155bae7b06fd90623ed0bc31a8c4 |
| [microsoft/markitdown / packages/markitdown/src/markitdown/_markitdown.py](https://github.com/microsoft/markitdown/blob/main/packages/markitdown/src/markitdown/_markitdown.py) | read · 180 líneas · blob 2fecd95c33d26ba6f4e04f1934f9d55be633cb73 |
| [microsoft/playwright / packages/playwright-core/src/server/page.ts](https://github.com/microsoft/playwright/blob/main/packages/playwright-core/src/server/page.ts) | read · 180 líneas · blob b88e14dd49ef397fdb66984fb765775c58e05fd3 |
| [Mintplex-Labs/anything-llm / server/utils/chats/index.js](https://github.com/Mintplex-Labs/anything-llm/blob/master/server/utils/chats/index.js) | read · 180 líneas · blob f205eb00b3f3432debd784541467b52e82286744 |
| [mudler/LocalAI / core/http/routes.go](https://github.com/mudler/LocalAI) | not_read |
| [ollama/ollama / docs/modelfile.mdx](https://github.com/ollama/ollama/blob/main/docs/modelfile.mdx) | read · 180 líneas · blob 72c8cb434895c52f40bf1e74cd20d37efb462760 |
| [open-webui/open-webui / backend/open_webui/routers/chats.py](https://github.com/open-webui/open-webui/blob/main/backend/open_webui/routers/chats.py) | read · 180 líneas · blob c9a51addec183efbe2e862f75f71d7791a4389cd |
| [open-webui/open-webui / src/lib/components/chat/Chat.svelte](https://github.com/open-webui/open-webui/blob/main/src/lib/components/chat/Chat.svelte) | read · 180 líneas · blob fbf4551c2046e7f5b5ef893db9bf527b63073704 |
| [openai/codex / codex-rs/core/src/tools/sandboxing.rs](https://github.com/openai/codex/blob/main/codex-rs/core/src/tools/sandboxing.rs) | read · 180 líneas · blob 916f6392242f771f6b32b22a86af8573495a7a07 |
| [parthsarthi03/raptor / raptor/tree_retriever.py](https://github.com/parthsarthi03/raptor/blob/master/raptor/tree_retriever.py) | read · 180 líneas · blob d7501cfe15ba8d24a4010cd9fd4230c652b48f59 |
| [run-llama/llama_index / llama-index-core/llama_index/core/retrievers/fusion_retriever.py](https://github.com/run-llama/llama_index/blob/main/llama-index-core/llama_index/core/retrievers/fusion_retriever.py) | read · 180 líneas · blob 071918cdd1e59b2ee86a0ca124f854e3e236d472 |
| [shadcn-ui/ui / apps/v4/registry/new-york-v4/ui/button.tsx](https://github.com/shadcn-ui/ui/blob/main/apps/v4/registry/new-york-v4/ui/button.tsx) | read · 63 líneas · blob e3345d985d14c33e3cb9d8c45cf973807326c944 |
| [shadcn-ui/ui / apps/v4/registry/new-york-v4/ui/dialog.tsx](https://github.com/shadcn-ui/ui/blob/main/apps/v4/registry/new-york-v4/ui/dialog.tsx) | read · 158 líneas · blob ccadf4a85bf6398d52314b112600f796fc97db97 |
| [SWE-agent/mini-swe-agent / src/minisweagent/agents/default.py](https://github.com/SWE-agent/mini-swe-agent/blob/main/src/minisweagent/agents/default.py) | read · 180 líneas · blob ca310e37d7c61888c576f73f5e1790ac769407b1 |
| [unclecode/crawl4ai / crawl4ai/async_webcrawler.py](https://github.com/unclecode/crawl4ai/blob/main/crawl4ai/async_webcrawler.py) | read · 180 líneas · blob 3a95110c9290634ea402078c21ad855b72238599 |
| [vercel/ai-elements / packages/elements/src/message.tsx](https://github.com/vercel/ai-elements/blob/main/packages/elements/src/message.tsx) | read · 180 líneas · blob c04a39935d0ce55b78fef14bbb03be7231d9092f |
| [vercel/chatbot / app/(chat)/api/chat/route.ts](https://github.com/vercel/chatbot/blob/main/app/(chat)/api/chat/route.ts) | read · 180 líneas · blob 1c49301c8ac0ae4b11792d7b826e037baa2c0b3a |

[Registro estructurado de evidencia](../config/reference_campaign.lock.json). Los resultados históricos permanecen separados.


## Evidencia local de este incremento

- JavaScript: 115 PASS, 0 FAIL (104 existentes y 11 nuevos); Node v24.24.0.
- Python: 246 ejecutadas, 243 PASS, 3 SKIP dependientes de Windows, 0 FAIL; Python 3.12.16.
- SDLC: 16 familias y 19 requisitos, verificación estructural PASS.
- Sintaxis de archivos JS modificados y de desktop_smoke.py: PASS.
- Navegador local de prueba: BLOCKED, wrapper Chromium sin ejecutable; no afirmar prueba visual. Cargo y CMake no disponibles; build Windows, Rust, CTest, E2E nativo y GPU física no ejecutados.
- Candidato R7.3 y el MCF_INICIAR.py histórico no contienen el frontend nuevo; no modificar sus hashes. El nuevo build requiere su propia revisión.
