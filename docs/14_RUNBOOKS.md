# Runbooks
OOM: detener; confirmar que el hijo terminó; revisar VRAM/RAM física y modelo; probar CPU o menos capas y batch, mantener 8192; usar Q8 solo si compatible. No forzar repetición indefinida.
Modelo no carga: comprobar cabecera/SHA/licencia, runtime completo, --help/--version y DLL, rutas Unicode; probar modelo pequeño nativo 8K. No modificar drivers a ciegas.
SSE interrumpido: conservar usuario y parcial visible; cerrar motor, volver a cargar, abrir chat nuevo. No clasificar como DONE.
DB: cerrar app, copiar app-local-data completo a respaldo, no editar en caliente. Validar copia con SQLite quick_check antes de restaurar.
Seguridad: si runtime sospechoso, no ejecutarlo, verificar procedencia y digest. No enviar conversación a servicios externos. Ante proceso huérfano identificar PID propio y cerrar desde administrador de tareas; no matar todos los procesos por nombre.
