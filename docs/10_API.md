# Contrato IPC
Tauri invoke JSON: scan_models(folder)->Model[]; load_model(folder,path,profile{context,gpu,layers,quant_kv})->Ready{model,context,profile}; unload(); cancel(); chat(messages,maxTokens,temperature,onEvent)->void; list_chats()->Chat[]; save_chat(chat); delete_chat(id).
Model {path,name,bytes}; Message {role,content}; Chat {id UUID,title,messages}. Channel: {kind:"budget",data:{prompt_tokens,output_limit}}, token/reasoning data string, done data {finish_reason}. Errores devueltos como string. Sin comandos shell.
OpenAPI documenta exclusivamente el subconjunto upstream consumido; no hay endpoint HTTP propio. Contrato real depende del build de llama.cpp. GET health público; key bearer en otros endpoints; no credenciales de usuario.
