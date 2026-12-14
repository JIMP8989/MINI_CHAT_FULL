# 06 · UX/UI — OBSIDIAN PREMIUM

**Vigente 14/12/2026.** Diseño original de escritorio conversacional, centrado en tareas. No copia visual de aplicaciones propietarias. Assets locales sin CDN ni framework residente; fuente: frontend/index.html, style.css, app.js, conversation.js, renderer.js, stream.js.

## 1. Arquitectura de información

- Chat como superficie primaria: título, estado del motor, timeline, composer, feedback y acceso discreto a métricas.
- Navegación: nuevo, búsqueda, historial paginado, acciones de datos bajo demanda; sidebar plegable en viewport estrecho.
- Modelos y ajustes: recientes, carpeta y exploración, metadata, selección admitida, contexto y perfil, avanzada (capas/KV/muestreo), memoria y diagnóstico. Nunca carga espontánea.
- Conversación: roles explícitos, razonamiento emitido por el modelo separado, contenido inerte, tablas/código copiable; editar turno o generar variante en copia, preservar original.

```mermaid
flowchart TD
    A["Inicio"] --> B["Modelos y ajustes"]
    B --> C{"Modelo confirmado"}
    C -->|No| D["Explicar y corregir"]
    D --> B
    C -->|Sí| E["Chat"]
    E --> F["Respuesta y estado"]
    F --> G{"Guardado confirmado"}
    G -->|Sí| E
    G -->|No| H["Reintentar o recuperar"]
    H --> E
```

## 2. Sistema de diseño y componentes

El CSS versionado define tokens de superficies, contraste, tipografía, contorno de foco, espaciado y tema claro/oscuro. No duplicar valores hardcoded en documentación como fuente normativa; inspeccionar style.css. Ventana configurada 1200×800 inicial / 800×560 mínima. Zoom nativo 100/125/150/200% y navegación adaptativa. No confundir zoom de WebView2 con DPI físico.

| Área | Comportamiento | Caso negativo |
|---|---|---|
| Sidebar | foco predecible, aria-current, overlay inerte en estrecho, Escape | no abandonar borrador no consentido |
| Modelo | contexto/tipo/tamaño/licencia declarados; carga y Ready separados | selección obsoleta bloquea carga |
| Composer | Enter, Shift+Enter, IME; sugerencia no autoenvía/borra | ocupado/no modelo/turno incompleto deshabilitan envío |
| Texto | agrupación por frame, flush terminal, scroll respetuoso | parcial claramente marcada; jamás HTML activo |
| Estado | aria-live, mensajes claros, recuperación explícita | cancelar solicitado no equivale a cancelado; error de refresh no invalida guardado |
| Datos | confirmaciones de borrado/importación, copiado explícito | datos privados visibles sólo a solicitud; no sustituir originales |
| Ajustes | progresivos, perfil explícito y memoria medida/estimada | desconocido no cero, sin garantía de cabida |
| Accesibilidad | teclado, foco, contraste, reflow, texto sin depender sólo de color | Narrator, DPI y alto contraste físicos pendientes |

## 3. Evaluación y métrica humana

Aplicar HAX: antes de usar, comunicar capacidades y límites; durante, feedback real y control; cuando falle, facilitar corrección y alternativas; después, conservar historial y facilitar edición/variantes. https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/ . WCAG 2.2 como objetivo aplicable: contraste, teclado, foco, mensajes de estado, reflow 320 CSS px para contenido vertical (excepciones justificadas); probar además zoom del producto. https://www.w3.org/WAI/WCAG22/Understanding/reflow . No afirmar conformidad AA por capturas ni fixtures.

Protocolo: tareas selección/carga/primer mensaje/multivuelta/cancelar/retry/búsqueda/exportación/recuperación; medir éxito sin asistencia, tiempo, errores, satisfacción; 5 participantes propuestos y revisión de propietario. Evidencia UI real exacta: CI del HEAD 56148f60, ejecución 49373106206 SUCCESS: 103 checks sin modelo, 158 con GGUF (escenarios compartidos), 14 reinicio; 82 JS de suite focal. Capturas anteriores no demuestran calidad humana ni paridad de todos DPI.
