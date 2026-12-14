# ADR — decisiones arquitectónicas | RC03
| ADR | Decisión y justificación | Consecuencia |
|---|---|---|
| 001 | Tauri v2 + assets estáticos; evitar framework residente | WebView2 medido |
| 002 | llama-server sidecar, no binding adicional | ciclo de vida/puerto |
| 003 | contexto explícito, slot único y tokenizer | no reducción silenciosa |
| 004 | SQLite local | no cifrado; backup |
| 005 | C#/Python opcionales, C/C++ nativo | menos procesos |
| 006 | fuente MIT, release solo con gates | no certificación |
| 007 | terminal y retorno IPC independientes | 5s espera tras retorno |
| 008 | cancelar preflight | no final falso |
| 009 | reintentar mismo usuario | probar persistencia |
| 010 | progress real, búsqueda y tema | no tokens heurísticos |
| 011 | nvcc CUDA12/sm_61 | no driver automático |
| 012 | ampliar 16 docs existentes | sin duplicar árbol |
| 013 | main intacta con CI fallido | PR draft |
Estados: decisiones de diseño incorporadas en distinta medida; no aprobación del propietario de release. Alternativas descartadas por compacidad: cinco runtimes residentes, Electron, HTMX SSE directo, HTML crudo, puerto arbitrario, tokens por longitud. Job Object y autenticidad son ADR pendientes de validación; no declarar resueltos. Registro sucesor puede superseder sin borrar historia.
