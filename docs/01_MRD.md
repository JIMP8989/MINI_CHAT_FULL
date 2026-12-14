# 01 · MRD — Requisitos de mercado

**Vigente 14/12/2026 · MINI CHAT FULL** | Dirección de producto · 0.1.0 candidato, no release.
La fuente de estado y evaluación es [TRACEABILITY](TRACEABILITY.md). Las revisiones anteriores siguen disponibles en el historial Git.

## 1. Oportunidad, problema y segmento

El usuario desea conversar con modelos GGUF que posee, en Windows, incluso sin conexión exterior, sin administrar un servidor independiente ni pagar una API. El caso guía es HP OMEN 15-ce018dx, i7-7700HQ AVX2, 16 GiB RAM y GTX 1050 4 GiB Pascal. No se presupone que cualquier modelo quepa. Primario: propietario y usuarios técnicos con pesos locales. Secundario: estudiantes/desarrolladores que necesitan una herramienta personal de investigación y conversación, no una suite de agentes.

| Trabajo que debe poder completar | Fricción que elimina | Cómo medirlo |
|---|---|---|
| Seleccionar GGUF ya existente | descargar/copiar pesos innecesariamente | pasos, tiempo, número de rechazos comprendidos |
| Cargar un perfil compatible | incertidumbre de memoria y contexto | carga confirmada, identidad SHA, diagnóstico |
| Conversar y continuar | infraestructura externa y pérdida de contexto | dos turnos, presupuesto auténtico, respuesta guardada |
| Detener, corregir, recuperar | bloqueo y pérdida de trabajo | cancel real, variante independiente, persistencia |
| Volver a una conversación | búsqueda manual de archivos | búsqueda/abrir/copiar; reinicio |
| Trabajar desconectado | dependencia de proveedor | inferencia y almacenamiento con aislamiento observado |

## 2. Alternativas y posición competitiva

| Alternativa a evaluar | Oferta documentada | Hipótesis falsable para MCF |
|---|---|---|
| LM Studio | chat local, modelos, servidor | flujo compacto directo a GGUF y estado más claro para usuario Pascal |
| Jan | cliente IA local e importación de modelos | preparación con menos componentes residentes |
| Ollama | gestión e inferencia local | elegir archivos propios sin exigir otra plataforma |
| llama.cpp | motor y servidor | escritorio integrado, persistencia y diagnósticos sin CLI cotidiana |

Fuentes primarias de comparación (no equivalencia funcional ni auditoría de versiones): https://lmstudio.ai/docs/app ; https://docs.jan.ai/ ; https://docs.ollama.com/ ; https://github.com/ggml-org/llama.cpp .
No afirmar TAM, cuota, disposición a pagar, UX superior ni ahorro sin medición. La hipótesis de valor debe contrastarse con la misma familia de modelo, SHA, cuantización, contexto, hardware y tareas. El motor upstream sigue siendo un componente reutilizado, no un competidor que se sustituya.

## 3. Validación de producto y go-to-market

Piloto propuesto de cinco participantes voluntarios, no ejecutado: datos ficticios, consentimiento, seis tareas (explorar, cargar, conversar, cancelar, recuperar, localizar historial). Registrar éxito sin ayuda, tiempo, errores, percepción de claridad y comentario libre. Meta propuesta: al menos 4/5 completan tareas esenciales sin ayuda y los cinco reconocen el contexto efectivo y una respuesta no guardada; ratificarla antes del piloto. Comparar interfaz contra alternativas documentadas y fotos/capturas autorizadas, no replicar su identidad.
Entregable inicial: aplicación portable privada, no servicio comercial ni lanzamiento público. Validar costo total, licencias y compatibilidad antes de ofrecer a terceros. Prohibido incorporar agentes, RAG, nube, voz, OCR, multiusuario, auto-descarga o modelos alternativos por extrapolación de competencia.
Salida de MRD: segmento ratificado, evidencia piloto, propuesta de valor, riesgos hardware/licencia y feedback sobre experiencia. G7 reservado al propietario. Estado actual: investigación y laboratorio documentados, mercado/piloto y aceptación no acreditados.
