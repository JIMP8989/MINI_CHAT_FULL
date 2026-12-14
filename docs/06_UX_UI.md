# UX/UI design specs | RC03
Obsidian/Mint: fondo #101216, panel #171b22, texto #e7edf6, acento #82e4c2; tema claro; fuentes de sistema, espaciado 8/12/16/24, radios 9/14. Sin CDN. Ventana 1200×800, mínimo 800×560; sidebar 250 px (190 estrecho).
## Wireflow
Sidebar (marca, nuevo, búsqueda, historial) | header (modelo/ctx, tema/ajustes) | panel modelos (RAM, carpeta, selector, perfil) | timeline scroll | composer (prompt, enviar/detener/reintentar) | contexto progress y estado. Inicio→Explorar→Seleccionar→Cargar→Enviar→Budget→Streaming→Done→Persistir. Error→recargar→reintentar.
| Componente | Estados y accesibilidad |
|---|---|
| Catálogo | no modelo, inválido, desconocido, elegible; texto explícito |
| Header | sin modelo, listo; contexto confirmado |
| Composer | Enter/Shift+Enter, no enviar durante IME; bloqueo ocupado |
| Timeline | rol, texto seguro, reasoning separado, parcial marcado |
| Contexto | pendiente o tokenizado, progress nativo; reserva 32 |
| Historial | búsqueda título, copia, eliminar con confirmación |
| Estado | aria-live, error accionable; sin números inventados |
WCAG 2.2 AA referencia: contraste normal 4.5:1, grande 3:1, foco perceptible, teclado/Narrator, zoom 100/125/150/200%, reducción movimiento. Prueba humana pendiente. Tema persiste sin almacenar chats en localStorage. No contar caracteres como tokens, ni fragmentos como tok/s. Markdown seguro, exportación, perfiles, métricas reales y accesibilidad física pendientes. No afirmar paridad LM Studio.
