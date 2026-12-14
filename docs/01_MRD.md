# MRD — mercado y oportunidad | RC03
## Propósito
Chatbot local especializado para Windows x64 y laptops modestas. Persona primaria: propietario de HP OMEN i7-7700HQ, 16 GiB RAM, GTX 1050 4 GiB; tiene GGUF o quiere obtenerlo por separado y conversar sin proveedor de nube. Persona secundaria: estudiante/desarrollador que requiere chat privado sin administrar infraestructura.
## Jobs to be done
Localizar GGUF existentes sin moverlos; conocer contexto nativo y estado de memoria; cargar y descargar un único modelo; conversar con 8192 tokens de ventana mínima; recuperar turnos fallidos; consultar historial; entender por qué un modelo no cabe.
## Competencia
| Producto | Funciones documentadas | Hipótesis diferencial |
|---|---|---|
| LM Studio | chat y API local offline tras obtener pesos | especialización Pascal/8K y diagnóstico explícito |
| Jan | importación GGUF, CPU/GPU, API local | alcance reducido, sin integración externa obligatoria |
| Ollama | gestión e inferencia local | UX específica para biblioteca GGUF del usuario |
| llama.cpp | motor y servidor | escritorio con historial y control de contexto |
Fuentes: https://lmstudio.ai/docs/app/offline ; https://docs.jan.ai/desktop/manage-models ; https://docs.ollama.com/ ; https://github.com/ggml-org/llama.cpp. No se afirma superioridad, ahorro, cuota, TAM ni tiempos no medidos.
## Validación de mercado
Cinco usuarios voluntarios, datos ficticios; medir tareas seleccionar/cargar/chat/cancelar/recuperar, tiempo mediano, errores y satisfacción 1–5. Meta propuesta: ≥4/5 sin asistencia, 100% identifican contexto efectivo. Comparar versiones exactas, mismo modelo, contexto y perfil. Riesgos: competencia madura, drivers antiguos, licencias de pesos, OOM. Excluir RAG, agentes, nube, voz y servidor multiusuario. Gate G7: aceptación humana. Estado: investigación documental; no entrevistas ni benchmarks competitivos.

---

# Actualización vigente MCF-DIR-001 — 13/12/2026
## Mercado vigente y protocolo de descubrimiento
Problema: chat local privado para Windows y equipos modestos, sin administrar infraestructura. Segmento inicial: propietario y usuarios técnicos que ya disponen de GGUF; secundario: estudiantes/desarrolladores. No se presume mercado multiempresa.
| Alternativa | Capacidad documentada | Hipótesis diferencial a medir |
|---|---|---|
| LM Studio | GGUF, chat y servidor local | Menos pasos y diagnóstico explícito Pascal |
| Jan | cliente local y modelos descargados | Flujo compacto de biblioteca propia |
| Ollama | gestión e inferencia local | Selección directa GGUF |
| llama.cpp | motor y servidor | escritorio e historial sin CLI cotidiana |
Fuentes: https://lmstudio.ai/docs/app ; https://huggingface.co/docs/hub/main/local-apps ; https://github.com/ggml-org/llama.cpp .
Validar con cinco pilotos voluntarios propuestos, no realizados: selección, carga, dos turnos, cancelación, recuperación, tiempo, errores y satisfacción. Comparar mismo modelo/SHA/contexto/hardware. Criterio propuesto: 4/5 completan sin asistencia; todos identifican contexto efectivo. No afirmar TAM, cuota, disposición a pagar ni superioridad sin datos. Riesgos: competencia madura, hardware y licencias. Salida: propietario ratifica segmento y alcance, evidencia de piloto; no ampliar a agentes/RAG/nube.
