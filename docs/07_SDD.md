# Technical/System Design | RC03
WebView2 assets → IPC Tauri → Rust main/engine → llama-server HTTP loopback autenticado → GGUF. SQLite local. gguf.rs metadata-only; resources.rs Win32 RAM; storage.rs persistencia; stream.js sincronización terminal; Python/C#/C/C++ herramientas independientes. No servidor extra ni runtimes residentes.
## Ciclo de vida
selected→validate→admit→stop→start→health→props→auth→Ready. Enviar: guardar usuario→mutex→validar→plantilla→tokenizer→Budget→SSE→Channel→Done+retorno→guardar final. Startup 180s, connect 2s, preflight 30s, inferencia 900s, espera terminal posterior al retorno 5s. Cancelación preflight y stream. Un slot, fit off, context shift off. Identidad listener y Job Object pendientes.
## Datos
chats(id TEXT PK UUID,title TEXT NOT NULL,body TEXT JSON NOT NULL,updated INTEGER NOT NULL), user_version=1. 256 mensajes/1 MiB por chat guardado, listado hasta 100. SQLite parametrizado; plaintext. Sin migración nueva; backup app cerrada, multiinstancia/esquema futuro pendientes.
## Memoria
F16 KV densa aproximada = ceil(ctx/256)*256 × capas × headsKV × (dimK+dimV) × 2. No válida para todas arquitecturas ni buffers. GPU manual; CPU baseline, CUDA 12.x sm_61, Vulkan experimental. 8K–32K UI según metadata y recursos. No extrapolación ni reducción automática. DLL/runtime separados.
## Fronteras
Sin proxy/redirect, key/puerto no frontend, sin shell. Modelos locales no son confiables por extensión. PE/SHA externo no enforcement. Job Object, logs acotados, límites parser y autenticidad pendientes. Inventario completo en ARCHITECTURE_INVENTORY.md.
