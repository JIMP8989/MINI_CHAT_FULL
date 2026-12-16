# R8 — Validación física focal del producto Desktop

## Orden vigente — evitar cuenta especial para prueba funcional

El procedimiento de cuenta MCF-LAB-R8 de abajo describe la campaña histórica/formal. Para la prueba funcional con datos aislados en la cuenta habitual usar [perfil funcional R8](R8_FUNCTIONAL_PROFILE.md), candidato fresco, hash y HEAD exacto. No omitir seguridad de PhysicalFull ni reutilizar binarios de revisiones anteriores como prueba de memoria nueva.

**Alcance: LAB funcional, no PhysicalFull ni release.** 15/12/2026. Fuente del ensamblaje R7.3: `0f74dc63a27f06968fc164136aa87a333ea7c50a0402d83b7804da9f30919cf4`. El candidato incluye EXE CI histórico `dd07e752a52124d0206e73429cfeeed4cf007e4168a2613c1e850c8aff037b39` y runtimes CPU/GPU físicos; preservar las identidades. SHA-256 del ZIP `aa7058386066d96853db627dcf8f80971f61ac6b40a4d305f665af0873d462a9` (585779512 bytes); SHA-256 del EXE `66379971a508febf5468e3edac5fe02d5fed6fb4dd07a3da5ea7d1a9330f2608`. Evidencia #4. No modificar la instalación R7.3, motores, driver, confianza Windows o historial personal.

## 1. Preparación desde cuenta habitual (sin abrir la app)

El ZIP original está en el subdirectorio de evidencia R7.3 `MCF_R73_20261215_150755_c2d23653`, archivo `MINI_CHAT_FULL_CANDIDATE.zip`. Usar el Escritorio canónico del operador, biblioteca `MODELOS IA LOCAL`. Copiar exclusivamente el ZIP autenticado por su hash observado y los dos fixtures GGUF públicos fijados por los locks a Documentos públicos/MCF_R8_R73; validar tamaño y SHA antes y después. No copiar conversaciones, credenciales, modelos personales, bases de datos, historial ni el árbol de trabajo. No cambiar ACL; ante acceso denegado, detener y revisar. Prever 4 GiB libres para preparación/extracción. Si el archivo falta, no descargar ni recompilar.

Fixtures:
- qwen2.5-0.5b-instruct-q4_k_m.gguf: 491400032 bytes, 74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db.
- qwen2.5-0.5b-instruct-q4_0.gguf: 428730208 bytes, 7671c0c304e6ce5a7fc577bcb12aba01e2c155cc2efd29b2213c95b18edaf6ed.

## 2. Cuenta LAB y arranque

Crear manualmente una cuenta local estándar nueva MCF-LAB-R8 en Configuración > Cuentas > Otros usuarios > Agregar cuenta > No tengo información de inicio de sesión > Agregar usuario sin cuenta Microsoft. Iniciar sesión bajo ella. Confirmar que LOCALAPPDATA/io.nexusagent.minichat no existe. No borrar una base si existe: usar otro LAB nuevo. Desde el LAB verificar SHA del ZIP compartido, extraer a carpeta nueva del perfil LAB, comparar MANIFEST.sha256 y EXE, iniciar sólo el EXE exacto con su directorio de trabajo. Conservar originales. La creación de proceso no prueba el inicio visual. Si falla conservar error exacto.

## 3. Recorrido funcional manual (sin instalar WebDriver)

| ID | Actividad | Criterio |
|---|---|---|
| R8-01 | Inicio de app | ventana real, chat vacío, Sin modelo |
| R8-02 | Modelos y ajustes: explorar sólo los dos fixtures | aparecen A y B, selección no carga automáticamente |
| R8-03 | A CPU, 8192, 0 capas, KV F16, máximo 64 tokens, enviar `Responde en español: ¿cuánto es 7 por 8?` | Motor listo, contexto confirmado, respuesta visible y guardada; no puntuar inteligencia por una única pregunta |
| R8-04 | A GPU, 8192, 25 capas solicitadas, F16, enviar otra pregunta sintética | Motor listo, GPU solicitada, respuesta completa y guardada; etiqueta de perfil no prueba offload |
| R8-05 | Alternar B GPU y A GPU, verificar cada carga y generar en chat nuevo | identidad A/B/A, sin reutilizar respuesta anterior ni fallback aparente |
| R8-06 | Generación más larga, cancelar mientras esté generando, luego enviar otra pregunta | cancelación controlada, respuesta parcial no guardada como final, nueva generación funciona |
| R8-07 | Cerrar normalmente, reabrir mismo EXE | historial de chats sintéticos permanece; no usar backup real |
| R8-08 | UX visual | capturas de arranque, CPU, GPU, historial y errores; revisar tamaño, foco, contraste, estado y legibilidad |
| R8-09 | Offline manual opcional tras cerrar trabajos de red; sin desconectar por script | realizar generación CPU/GPU desde app sin Internet con loopback; documentar condición manual, no certificar ausencia de tráfico |

Registrar PASS/FAIL/NOT_RUN por separado, texto exacto del error y capturas sintéticas. No enviar ZIP del candidato, GGUF, SQLite, claves o historial privado. No atribuir a R8-04/05 offload real sólo por etiqueta de interfaz; proceso, device telemetry y prueba controlada posterior deben corroborarlo.

## 4. Automatización existente y límites

`tests/e2e/desktop_smoke.py` CLI requiere --exe, --driver, --native-driver, --isolated-lab; admite --model, --model-b, --profile gpu --layers 25, --evidence y --restart-from (sin modelos en el reinicio). No ejecutar sobre el LAB usado manualmente: usar cuenta nueva para el recorrido completo. Drivers tauri-driver.exe y msedgedriver.exe deben estar disponibles, con procedencia verificada y EdgeDriver compatible con WebView2; no descargarlos o instalar por defecto. Fuente: [Tauri WebDriver](https://v2.tauri.app/develop/tests/webdriver/) y [Microsoft WebView2](https://learn.microsoft.com/en-us/microsoft-edge/webview2/how-to/webdriver). El propio smoke declara GPU no probada independientemente. PhysicalFull exige cuenta LAB, candidato de revisión exacta, SBOM, anterior independiente, herramientas y aislamiento; R7.3 no los satisface. No inventar parámetros ni editar VERSION.json.

## 5. Ruta crítica actualizada

1. R8: flujo real UI CPU/GPU y persistencia. Corroboración GPU nueva (evidencia independiente, no repetir R6 original).
2. R9: automatización focal nativa con drivers acreditados, lifecycle/crash, offline observado y rollback con candidato previo.
3. R10: revisión UX humana/errores/accesibilidad, licencias, dependencias y reconciliación de exactitud de release/SBOM/quality; resolver insumos formales sin falsear evidencia histórica.
4. G0–G7: revisión de criterios y aceptación expresa del propietario. 0/8, NO-GO hasta cumplirlos. Matriz 73.39% (recalificación histórica R6, no atribuida a R8). Presupuesto adicional 0 MXN. No nuevas ejecuciones CI en este corte documental.

