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
