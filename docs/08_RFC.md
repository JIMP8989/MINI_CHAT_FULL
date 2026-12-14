# RFC register
RFC-001: Tauri v2 estático vs Electron, WPF, Tk. Propuesta Tauri por reutilizar WebView2 y Rust sin Node en ejecución; medir proceso completo. Alternativa WPF si IPC/consumo incumple.
RFC-002: perfiles CPU, CUDA 12 sm_61, Vulkan. Comparar exacto artefacto/driver y VRAM real; no asumir compatibilidad. CPU fallback manual inicial.
RFC-003: presupuesto 8192: comparar F16 y Q8 KV, Flash Attention auto/on, modelo 2–4B y 7B parcial. Prohibido disminuir ctx automáticamente.
RFC-004: automatización de fit y fallback acotado; requiere benchmark y estado reversible.
RFC-005: distribución offline, release reproducible, avisos licencia, locks y SBOM. Todos pendientes de validación/aceptación del propietario.
