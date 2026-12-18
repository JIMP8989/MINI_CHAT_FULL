"use strict";
const $=id=>document.getElementById(id);
const api=window.__TAURI__?.core;
let zoomApi=null;
try{const view=window.__TAURI__?.webview?.getCurrentWebview?.();if(typeof view?.setZoom==="function")zoomApi=view;}catch(_){}
const zoomLevels=[1,1.25,1.5,2];
let zoomCurrent=1,zoomBusy=false;
async function applyZoom(value,announce=true){
 const level=Number(value);
 if(!zoomApi||zoomBusy||!zoomLevels.includes(level))return false;
 zoomBusy=true;$("zoom").disabled=true;
 try{
  await zoomApi.setZoom(level);
  zoomCurrent=level;$("zoom").value=String(level);
  try{localStorage.setItem("mcf-zoom",String(level));}catch(_){}
  if(announce&&!busy)status("Tamaño de interfaz: "+Math.round(level*100)+"%.");
  return true;
 }catch(e){
  $("zoom").value=String(zoomCurrent);status("No se pudo ajustar el tamaño de interfaz: "+String(e));return false;
 }finally{zoomBusy=false;$("zoom").disabled=!zoomApi;}
}
$("zoom").addEventListener("change",()=>applyZoom($("zoom").value));
let current=null, chats=[], ready=null, busy=false, phase="idle", pendingSave=false, pendingSaveKind=null, operationId=null, cancelPendingId=null, historyEpoch=0, historyOffset=0, historyTimer=null, scannedFolder=null, recentCatalog=[], recentPending=false;
let estimateSnapshot=null,suggestedLayers=null;
let rankModels=false,rankHits=[];
let researchIndex=[],researchAddition="",researchEpoch=0,researchReading=false,researchFiles=0;
function researchControls(){
 const locked=busy||pendingSave||researchReading;
 setDisabled(["researchFiles","researchQuery"],locked);
 setDisabled(["researchSearch"],locked||!researchIndex.length||!$("researchQuery").value.trim());
 const available=rankModels&&scannedFolder===folderPath()&&rankHits.length>=2;
 $("sourceRankGroup").hidden=!available;
 $("sourceRankHint").textContent=ready?"Descarga el chat de memoria antes de ordenar.":"Experimental. Compara los extractos con dos modelos locales sucesivos. Revisa el resultado antes de insertarlo.";
 setDisabled(["sourceRank"],locked||!api||!available||!!ready);
 setDisabled(["researchClear"],busy||pendingSave||(!researchFiles&&!researchReading));
 setDisabled(["researchInsert"],locked||!researchAddition||!MiniConversation.hasDraft($("prompt").value));
}
function clearResearch(){
 rankHits=[];researchEpoch++;researchReading=false;researchIndex=[];researchAddition="";researchFiles=0;
 $("researchFiles").value="";$("researchQuery").value="";$("researchPreview").textContent="";$("researchPreview").hidden=true;
 $("researchCount").textContent="";$("researchNotice").textContent="Sin archivos seleccionados.";
 researchControls();
}
function resetResearchPreview(){
 rankHits=[];
 researchAddition="";$("researchPreview").textContent="";$("researchPreview").hidden=true;
}
$("researchFiles").addEventListener("change",async()=>{
 if(busy||pendingSave||researchReading)return;
 const files=Array.from($("researchFiles").files||[]);if(!files.length)return;
 const epoch=++researchEpoch;researchReading=true;resetResearchPreview();researchControls();
 $("researchNotice").textContent="Leyendo archivos locales…";
 try{
  const docs=await MiniResearch.readSelection(files);
  if(epoch!==researchEpoch)return;
  const index=MiniResearch.build(docs);
  researchIndex=index;researchFiles=docs.length;
  $("researchCount").textContent=docs.length+" archivo(s)";
  $("researchNotice").textContent=index.length+" fragmentos disponibles. Escribe términos para buscar.";
 }catch(e){if(epoch===researchEpoch)$("researchNotice").textContent=String(e)+(researchFiles?" Se conserva la selección anterior.":"");}
 finally{if(epoch===researchEpoch){researchReading=false;$("researchFiles").value="";researchControls();}}
});
$("researchQuery").addEventListener("input",()=>{resetResearchPreview();$("researchNotice").textContent=researchFiles?"Pulsa Buscar para actualizar los extractos.":"Sin archivos seleccionados.";researchControls();});
$("researchSearch").onclick=()=>{
 if(busy||pendingSave||researchReading||!researchIndex.length)return;
 resetResearchPreview();
 try{
  const hits=MiniResearch.search(researchIndex,$("researchQuery").value);
  rankHits=hits;
  showSources(hits,"");
 }catch(e){$("researchNotice").textContent=String(e);}
 researchControls();
};
function showSources(hits,prefix){
  const packed=MiniResearch.pack(hits);
  researchAddition=packed.text;$("researchPreview").textContent=researchAddition;$("researchPreview").hidden=!researchAddition;
  const message=!hits.length?"Sin coincidencias léxicas.":
   !packed.included?"Los extractos exceden el espacio disponible. Prueba con una búsqueda más específica.":
   packed.included+" de "+hits.length+" extractos en la vista previa. "+(packed.omitted?"Se omitieron "+packed.omitted+" por el límite de 6 KiB. ":"")+"Revisa las fuentes antes de insertarlas.";
  $("researchNotice").textContent=prefix+message;
}
$("sourceRank").onclick=async()=>{
 if($("sourceRank").disabled)return;
 const hits=rankHits,epoch=researchEpoch,id=crypto.randomUUID();
 busy=true;phase="processing";operationId=id;controls();
 $("researchNotice").textContent="Ordenando con Qwen3 Embedding y Reranker en CPU… Puedes detener la operación.";
 try{
  const order=await api.invoke("rank_sources",{folder:scannedFolder,query:$("researchQuery").value,documents:hits.map(h=>h.text),operationId:id});
  if(epoch!==researchEpoch||hits!==rankHits||cancelPendingId===id)return;
  if(!Array.isArray(order)||order.length!==hits.length||new Set(order).size!==hits.length||
     order.some(i=>!Number.isInteger(i)||i<0||i>=hits.length))throw Error("Orden de extractos inválido.");
  showSources(order.map(i=>hits[i]),"Orden combinado de búsqueda local y Qwen3. ");
  rankHits=[];
 }catch(e){
  if(epoch===researchEpoch&&hits===rankHits)$("researchNotice").textContent="Se conserva el orden léxico. "+String(e);
 }finally{
  if(cancelPendingId===id&&hits===rankHits)$("researchNotice").textContent="Ordenación cancelada. Se conserva el orden léxico.";
  busy=false;phase="idle";operationId=null;cancelPendingId=null;controls();
 }
};
$("researchClear").onclick=()=>{if(!busy&&!pendingSave)clearResearch();};
$("researchInsert").onclick=()=>{
 if(busy||pendingSave||researchReading||!researchAddition)return;
 try{
  $("prompt").value=MiniResearch.appendDraft($("prompt").value,researchAddition);
  resetResearchPreview();$("researchPanel").open=false;
  $("researchNotice").textContent="Extractos insertados en el borrador. Puedes revisarlos o quitarlos antes de enviar.";
  $("prompt").focus();updateComposer();
 }catch(e){$("researchNotice").textContent=String(e);}
 researchControls();
};
function estimateKey(){return JSON.stringify(["folder","models","context","gpu","layers","kv"].map(id=>$(id).value))}
function invalidateEstimate(){
 if(estimateSnapshot!==null&&estimateSnapshot!==estimateKey()){
  estimateSnapshot=null;suggestedLayers=null;$("estimateResult").textContent="Perfil cambiado; vuelve a estimar memoria.";
 }
}
const status=(s,tone="neutral")=>{if($("status").textContent!==s)$("status").textContent=s;$("status").dataset.tone=tone;};
const folderPath=()=>MiniConversation.folderPath($("folder").value);
const narrow=window.matchMedia("(max-width: 640px)");
function setSidebar(open,focus=false){
 $("shell").classList.toggle("sidebar-closed",!open);$("sidebar").hidden=!open;
 $("sidebarToggle").setAttribute("aria-expanded",String(open));
 $("sidebarToggle").setAttribute("aria-label",open?"Ocultar navegación":"Mostrar navegación");
 $("main").inert=narrow.matches&&open;
 if(focus){if(open)($("new").disabled?(narrow.matches?$("sidebarClose"):$("dataActions").querySelector("summary")):$("new")).focus();else $("sidebarToggle").focus();}
}
$("sidebarToggle").onclick=()=>setSidebar($("sidebar").hidden,true);
$("sidebarClose").onclick=()=>setSidebar(false,true);
$("sidebar").addEventListener("keydown",e=>{if(e.key==="Escape"&&narrow.matches){e.preventDefault();setSidebar(false,true);}});
narrow.addEventListener("change",()=>{
 const active=document.activeElement;
 setSidebar(!narrow.matches,narrow.matches?$("sidebar").contains(active):active===$("sidebarClose"));
});
setSidebar(!narrow.matches);
let settingsReturnFocus="toggle";
let memoryBackupPreview=null,memoryBackupSelected=new Set(),memoryBackupPage=50;
let personalMemory=null,memoryEditId=null,memoryEpoch=0,memoryPage=50,memoryDraftSource="user",suggestedMemory=null,memoryRanked=null,memoryProposalQueue=[],memoryDraftCandidate=null,memoryDraftLegacy=null;
const MEMORY_CAP=524288,MEMORY_COUNT=2000;
const memoryFold=s=>String(s).normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLocaleLowerCase();
function paintMemorySuggestion(){suggestedMemory=memoryProposalQueue[0]||null;$("memorySuggestion").hidden=!suggestedMemory;$("memoryPendingPanel").hidden=!suggestedMemory;$("memoryPendingCount").textContent=memoryProposalQueue.length+" pendiente(s) de revisión";$("memorySuggestionText").textContent=suggestedMemory?"¿Recordar esta información? "+suggestedMemory.text+(memoryProposalQueue.length>1?" · "+memoryProposalQueue.length+" propuestas":""):"";}
function clearMemorySuggestion(){memoryProposalQueue=[];paintMemorySuggestion();}
function advanceMemorySuggestion(){memoryProposalQueue.shift();paintMemorySuggestion();}
function offerMemorySuggestions(proposals){memoryProposalQueue=proposals.slice(0,30);paintMemorySuggestion();}
function syncMemoryCandidates(){if(personalMemory?.intelligent&&personalMemory?.enabled){const rows=personalMemory.candidates||[];if(rows.length||memoryProposalQueue.some(p=>p.id))offerMemorySuggestions(rows.filter(p=>p.id!==memoryDraftCandidate));}}
const memoryCategories={general:"General",preferencia:"Preferencia",perfil:"Perfil",proyecto:"Proyecto",hecho:"Hecho",instruccion:"Instrucción",decision:"Decisión"};
const memoryBytes=value=>new TextEncoder().encode(value).length;
function memoryControls(){
 const locked=busy||pendingSave||!api;
 setDisabled(["memoryOpen","memoryBack","memoryRefresh"],locked);
 setDisabled(["memoryBackupCreate"],locked||!personalMemory);
 setDisabled(["memoryBackupList","memoryBackupChoice"],locked);
 setDisabled(["memoryBackupPreview"],locked||!personalMemory||!$("memoryBackupChoice").value);
 setDisabled(["memoryBackupRestore"],locked||!memoryBackupPreview||memoryBackupSelected.size===0);
 setDisabled(["memoryBackupMore"],locked);
 for(const input of $("memoryBackupNotes").querySelectorAll("input"))input.disabled=locked;

 setDisabled(["memoryToggle","memoryText","memoryCancelEdit","memoryScope","memorySearch","memoryCategory","memoryImportance","memoryFilter","memoryRankSearch","memoryTypedSearch","memoryFormalInput","memoryFormalVerify","memorySuggestToggle","memoryIntelligentToggle","memoryUsageRefresh","memoryConsolidate"],locked||!personalMemory);
 setDisabled(["memoryClear"],locked||(!personalMemory?.notes.length&&!personalMemory?.suggestions&&!personalMemory?.intelligent));
 setDisabled(["memorySimilar"],locked||!personalMemory||!$("memoryText").value.trim());
 setDisabled(["memorySuggestionReview","memorySuggestionDismiss","memoryPendingReview","memoryPendingDismiss","memoryMore"],locked);
 const draft=$("memoryText").value.trim();
 const bytes=memoryBytes(draft), existing=personalMemory?.notes.find(n=>n.id===memoryEditId);
 const total=(personalMemory?.notes||[]).reduce((n,item)=>n+memoryBytes(item.text),0)-memoryBytes(existing?.text||"")+bytes;
 const full=total>MEMORY_CAP||(!existing&&(personalMemory?.notes.length||0)>=MEMORY_COUNT);
 const hint=bytes+" / 1024 bytes · "+(full?"Capacidad total excedida (2000 notas / 524288 bytes).":bytes>1024?"Acorta la nota antes de guardar.":"Evita guardar contraseñas o secretos.");
 if($("memoryNoteHint").textContent!==hint)$("memoryNoteHint").textContent=hint;
 setDisabled(["memorySave"],locked||!personalMemory||!draft||bytes>1024||full||Boolean(memoryDraftCandidate&&existing));
 const changed=Boolean(existing&&draft&&draft!==existing.text);
 $("memoryReview").hidden=!changed;$("memoryRevise").hidden=!changed;
 setDisabled(["memoryReview"],locked||!changed||!ready||bytes>1024);
 setDisabled(["memoryEmbeddingPath","memorySemanticStop"],locked);
 setDisabled(["memorySemanticStart"],locked||!ready||!personalMemory?.enabled||!$("memoryEmbeddingPath").value.trim());
 $("memoryAuxCancel").hidden=phase!=="processing"||!operationId;
 $("memoryAuxCancel").disabled=Boolean(cancelPendingId);
 setDisabled(["memoryRevise"],locked||!changed||bytes>1024||full);
 for(const b of $("memoryList").querySelectorAll("button"))b.disabled=locked;
 for(const b of $("memorySimilarResults").querySelectorAll("button"))b.disabled=locked;
 for(const b of $("memoryRevisionList").querySelectorAll("button"))b.disabled=locked;
 for(const b of $("memoryClusters").querySelectorAll("button"))b.disabled=locked;
}
async function refreshSemanticStatus(){
 if(!api)return;
 try{const name=await api.invoke("memory_semantic_status");$("memorySemanticStatus").textContent=name?"Semántica activa: "+name:"FTS5 disponible; encoder no activo.";}catch(e){$("memorySemanticStatus").textContent="Estado semántico no confirmado.";}
}
$("memoryEmbeddingPath").addEventListener("input",memoryControls);
$("memoryAuxCancel").onclick=()=>$("stop").onclick();
$("memorySemanticStart").onclick=async()=>{
 if($("memorySemanticStart").disabled)return;const path=$("memoryEmbeddingPath").value.trim().replace(/^"|"$/g,"");
 busy=true;phase="processing";operationId=crypto.randomUUID();controls();$("memorySemanticStatus").textContent="Evaluando recuperación e indexando. Puedes detener el análisis.";
 try{const r=await api.invoke("memory_semantic_start",{path,operationId});$("memorySemanticStatus").textContent="Activo: "+r.model+" · MRR@10 FTS5 "+r.baseline.positive.mrr10.toFixed(3)+" → híbrido "+r.hybrid.positive.mrr10.toFixed(3)+" · "+r.indexed+" notas indexadas";}
 catch(e){
  const message=String(e),prefix="Encoder no supera aceptación de recuperación; FTS5 sigue activo. ";
  // Ranking diagnostics are for QA, not raw JSON in the user's memory workspace.
  $("memorySemanticStatus").textContent=message.startsWith(prefix)
    ?"El encoder no alcanzó la calidad requerida. La búsqueda local sigue disponible; tus recuerdos se conservan."
    :"FTS5 sigue disponible. "+message;
 }
 finally{busy=false;phase="idle";operationId=null;cancelPendingId=null;controls();}
};
$("memorySemanticStop").onclick=async()=>{
 if(busy||!confirm("¿Descargar el encoder y borrar los vectores? Las notas se conservan."))return;
 if(await memoryAction("memory_semantic_stop",{},"Encoder desactivado. Las notas se conservan."))await refreshSemanticStatus();
};
function memoryNotice(message){$("memoryStatus").textContent=message;}
function resetMemoryEdit(){
 $("memoryDraftEvidence").hidden=true;$("memoryDraftEvidence").textContent="";$("memoryReviewResult").textContent="";$("memoryRevisionList").replaceChildren();
 memoryEditId=null;memoryDraftSource="user";memoryDraftCandidate=null;memoryDraftLegacy=null;$("memoryText").value="";$("memoryScope").value="always";$("memoryCategory").value="general";$("memoryImportance").value="3";$("memorySimilarResults").replaceChildren();$("memoryEditHeading").textContent="Nueva nota";$("memoryCancelEdit").hidden=true;
}
function renderPersonalMemory(){
 $("memoryFormalResult").textContent="";
 const m=personalMemory;
 $("memoryBadge").textContent=m?(m.enabled?String(m.notes.length):"Pausada"):"Local";
 $("memoryState").textContent=!m?"Estado sin confirmar":m.enabled?"Activa · según el alcance de cada nota":"Pausada · las notas se conservan";
 $("memoryToggle").textContent=m?.enabled?"Pausar":"Activar";
 $("memoryToggle").setAttribute("aria-pressed",String(Boolean(m?.enabled)));
 const size=m?.notes.reduce((n,item)=>n+memoryBytes(item.text),0)||0;
 $("memoryCapacity").value=size;$("memoryUsage").textContent=size+" / 524288 bytes UTF-8 · "+(m?.notes.length||0)+" / 2000 notas";
 $("memorySuggestToggle").textContent=m?.suggestions?"Desactivar sugerencias":"Activar sugerencias";
 $("memorySuggestToggle").setAttribute("aria-pressed",String(Boolean(m?.suggestions)));
 $("memoryIntelligentToggle").textContent=m?.intelligent?"Desactivar análisis":"Activar análisis";
 $("memoryIntelligentToggle").setAttribute("aria-pressed",String(Boolean(m?.intelligent)));
 if(!m?.enabled||(!m?.suggestions&&!m?.intelligent))clearMemorySuggestion();else syncMemoryCandidates();
 const list=$("memoryList");list.replaceChildren();
 const query=memoryFold($("memorySearch").value.trim()),category=$("memoryFilter").value;
 const filtered=memoryRanked??(m?.notes||[]).filter(item=>(!category||(item.category||"general")===category)&&memoryFold(item.text).includes(query));
 $("memoryMore").hidden=filtered.length<=memoryPage;
 if(!filtered.length){const p=document.createElement("p");p.textContent=!m?"No se pudo confirmar la memoria.":m.notes.length?"Sin coincidencias.":"Todavía no hay notas.";list.append(p);}
 for(const item of filtered.slice(0,memoryPage)){
  const row=document.createElement("article");row.className="memory-note";
  const text=document.createElement("p");text.textContent=item.text;
  const actions=document.createElement("div");actions.className="row wrap";
  const scope=document.createElement("small");scope.textContent=(item.relevant_only?"Por coincidencia":"Prioritaria")+" · "+(memoryCategories[item.category]||"General")+" · importancia "+(item.importance||3);scope.className="model-description";
  const edit=document.createElement("button");edit.type="button";edit.textContent="Editar";edit.onclick=()=>{
   if(busy||pendingSave)return;
   if($("memoryText").value.trim()&&memoryEditId!==item.id&&!confirm("¿Descartar la nota sin guardar?"))return;
   resetMemoryEdit();syncMemoryCandidates();memoryEditId=item.id;memoryDraftSource=item.source||"user";$("memoryCategory").value=item.category||"general";$("memoryImportance").value=String(item.importance||3);$("memorySimilarResults").replaceChildren();$("memoryText").value=item.text;$("memoryScope").value=item.relevant_only?"relevant":"always";$("memoryEditHeading").textContent="Editar nota";$("memoryCancelEdit").hidden=false;memoryControls();$("memoryText").focus();
  };
  const remove=document.createElement("button");remove.type="button";remove.textContent="Eliminar";remove.onclick=async()=>{
   if(busy||pendingSave||!confirm("¿Eliminar esta nota de la memoria personal?"))return;
   if(await memoryAction("memory_delete",{id:item.id},"Nota eliminada.")){if(memoryEditId===item.id)resetMemoryEdit();memoryControls();}
  };
  const versions=document.createElement("button");versions.type="button";versions.textContent="Revisiones";versions.onclick=()=>showMemoryRevisions(item.id);
  actions.append(edit,remove,versions);row.append(text,scope,actions);list.append(row);
 }
 memoryControls();
}
function clearMemoryBackupPreview(){
 memoryBackupPreview=null;memoryBackupSelected.clear();memoryBackupPage=50;
 $("memoryBackupNotes").replaceChildren();$("memoryBackupReview").hidden=true;$("memoryBackupMore").hidden=true;
 $("memoryBackupRestore").textContent="Recuperar selección";$("memoryBackupStatus").textContent="";
}
function paintMemoryBackupPreview(){
 const result=memoryBackupPreview,list=$("memoryBackupNotes");list.replaceChildren();
 if(!result)return;
 $("memoryBackupReview").hidden=false;
 $("memoryBackupMore").hidden=result.notes.length<=memoryBackupPage;
 for(const note of result.notes.slice(0,memoryBackupPage)){
  const row=document.createElement("label");row.className="memory-note memory-backup-note";
  const check=document.createElement("input");check.type="checkbox";check.checked=memoryBackupSelected.has(note.id);
  const text=document.createElement("span");text.textContent=note.text;
  const detail=document.createElement("small");detail.className="model-description";detail.textContent=(memoryCategories[note.category]||"General")+" · importancia "+(note.importance||3)+" · "+(note.relevant_only?"Por coincidencia":"Prioritaria");
  check.onchange=()=>{if(check.checked)memoryBackupSelected.add(note.id);else memoryBackupSelected.delete(note.id);$("memoryBackupRestore").textContent="Recuperar selección ("+memoryBackupSelected.size+")";memoryControls();};
  row.append(check,text,detail);list.append(row);
 }
 $("memoryBackupRestore").textContent="Recuperar selección ("+memoryBackupSelected.size+")";memoryControls();
}
async function refreshMemoryBackupList(preferred){
 const rows=await api.invoke("memory_backup_list");
 const select=$("memoryBackupChoice"),selected=preferred||select.value;
 select.replaceChildren();
 const placeholder=document.createElement("option");placeholder.value="";placeholder.textContent=rows.length?"Selecciona una copia":"No hay copias de notas";select.append(placeholder);
 for(const entry of rows){
  const option=document.createElement("option");option.value=entry.name;
  const stamp=entry.modified_epoch?new Date(entry.modified_epoch*1000).toLocaleString():"Fecha no disponible";
  option.textContent=stamp+" · "+entry.name.slice(7,15);select.append(option);
 }
 select.value=rows.some(r=>r.name===selected)?selected:"";
}
async function memoryBackupOperation(task){
 if(busy||pendingSave||!api)return;
 busy=true;controls();$("memoryBackupStatus").textContent="Consultando copias locales…";
 try{await task();}
 catch(e){clearMemoryBackupPreview();$("memoryBackupStatus").textContent="No se confirmó la operación: "+String(e);}
 finally{busy=false;controls();}
}
$("memoryBackupChoice").onchange=()=>{clearMemoryBackupPreview();memoryControls();};
$("memoryBackupList").onclick=()=>{clearMemoryBackupPreview();return memoryBackupOperation(async()=>{await refreshMemoryBackupList();$("memoryBackupStatus").textContent="Copias locales consultadas.";});};
$("memoryBackupCreate").onclick=()=>{clearMemoryBackupPreview();return memoryBackupOperation(async()=>{
 const name=await api.invoke("memory_backup_create");
 try{await refreshMemoryBackupList(name);$("memoryBackupStatus").textContent="Copia creada: backups/"+name;}
 catch(e){$("memoryBackupStatus").textContent="Copia creada: backups/"+name+". No se pudo actualizar la lista: "+String(e);}
});};
$("memoryBackupPreview").onclick=()=>{const name=$("memoryBackupChoice").value;if(!name)return;clearMemoryBackupPreview();return memoryBackupOperation(async()=>{
 memoryBackupPreview=await api.invoke("memory_backup_preview",{name});
 const r=memoryBackupPreview;
 $("memoryBackupStatus").textContent=r.notes.length+" recuperables · "+r.existing+" ya guardadas · "+r.conflicts+" modificadas · "+r.forgotten+" olvidadas · "+r.duplicates+" duplicadas";
 paintMemoryBackupPreview();
});};
$("memoryBackupMore").onclick=()=>{memoryBackupPage+=50;paintMemoryBackupPreview();};
$("memoryBackupRestore").onclick=async()=>{
 if(busy||pendingSave||!memoryBackupPreview||!memoryBackupSelected.size)return;
 const ids=[...memoryBackupSelected],name=$("memoryBackupChoice").value,expectedSha256=memoryBackupPreview.sha256;
 const ok=await memoryAction("memory_backup_restore",{name,expectedSha256,ids},"Notas seleccionadas recuperadas.");
 $("memoryBackupStatus").textContent=ok?(ids.length===1?"1 nota recuperada.":ids.length+" notas recuperadas."):"No se confirmó la recuperación; vuelve a revisar la copia.";
};
async function memoryAction(command,args,message){
 if(busy||pendingSave||!api)return false;
 ++memoryEpoch;$("memoryFormalResult").textContent="";clearMemoryBackupPreview();busy=true;controls();memoryNotice("Guardando o consultando memoria local…");
 try{
  personalMemory=await api.invoke(command,args);memoryRanked=null;
  if(["memory_delete","memory_clear","memory_merge","memory_save","memory_revise","memory_delete_revision","memory_restore_revision","memory_candidate_approve","memory_backup_restore"].includes(command)){
   if(["memory_delete","memory_clear","memory_merge","memory_delete_revision","memory_restore_revision"].includes(command)){
    clearMemorySuggestion();if(memoryDraftCandidate||memoryDraftLegacy)resetMemoryEdit();
   }
   $("memoryClusters").replaceChildren();$("memoryRevisionList").replaceChildren();$("memoryUsageList").replaceChildren();$("memoryTurnSources").hidden=true;$("memoryTurnSources").textContent="";
  }
  if(["memory_set_intelligent","memory_set_suggestions","memory_set_enabled"].includes(command)&&args.enabled===false){
   clearMemorySuggestion();
   // Rule suggestions and durable GGUF proposals have distinct opt-ins.
   if((command==="memory_set_enabled"&&(memoryDraftCandidate||memoryDraftLegacy))||
      (command==="memory_set_intelligent"&&memoryDraftCandidate)||
      (command==="memory_set_suggestions"&&memoryDraftLegacy))resetMemoryEdit();
  }
  // A refresh is authoritative for candidate lifetime. Never turn an expired
  // or forgotten proposal into an editable manual note or keep its evidence.
  if(command==="memory_get"&&(
     (memoryDraftCandidate&&(!personalMemory.enabled||!personalMemory.intelligent||
       !(personalMemory.candidates||[]).some(p=>p.id===memoryDraftCandidate)))||
     (memoryDraftLegacy&&(!personalMemory.enabled||!personalMemory.suggestions)))){
   resetMemoryEdit();message="La propuesta ya no está disponible. No se guardó ningún recuerdo.";
  }
  renderPersonalMemory();
  if(["memory_clear","memory_set_enabled"].includes(command))void refreshSemanticStatus();
  memoryNotice(message);return true;
 }
 catch(e){memoryNotice("No se confirmó la operación. Conserva tu borrador y pulsa Actualizar: "+String(e));return false;}
 finally{busy=false;controls();}
}
async function showMemory(){
 if(busy||pendingSave||!api)return;
 setSettings(false);
 $("memoryView").hidden=false;$("timeline").hidden=true;$("researchPanel").hidden=true;$("form").hidden=true;$("metricDetails").closest(".foot").hidden=true;
 $("main").classList.toggle("memory-open",true);
 $("memoryOpen").setAttribute("aria-expanded","true");
 if(narrow.matches)setSidebar(false);
 updateChatTitle();$("memoryHeading").focus();
 const ok=await memoryAction("memory_get",{},"Memoria local consultada.");void refreshSemanticStatus();return ok;
}
$("memoryOpen").onclick=showMemory;
$("memoryBack").onclick=()=>{if(!busy){setSettings(false);$("prompt").focus();}};
$("memoryView").addEventListener("keydown",e=>{if(e.key==="Escape"&&!busy){e.preventDefault();$("memoryBack").onclick();}});
$("memoryRefresh").onclick=()=>memoryAction("memory_get",{},"Memoria local consultada.");
$("memoryToggle").onclick=()=>memoryAction("memory_set_enabled",{enabled:!personalMemory.enabled},"Preferencia guardada.");
$("memoryText").addEventListener("input",()=>{$("memorySimilarResults").replaceChildren();$("memoryReviewResult").textContent="";memoryControls();});
$("memorySearch").addEventListener("input",()=>{memoryRanked=null;memoryPage=50;renderPersonalMemory();});
$("memoryFilter").addEventListener("change",()=>{memoryRanked=null;memoryPage=50;renderPersonalMemory();});
$("memoryMore").onclick=()=>{memoryPage+=50;renderPersonalMemory();};
$("memoryRankSearch").onclick=async()=>{
 if(busy||pendingSave||!api)return;
 const query=$("memorySearch").value.trim(),category=$("memoryFilter").value,epoch=memoryEpoch;
 if(!query){memoryRanked=null;renderPersonalMemory();return;}
 try{const notes=await api.invoke("memory_search",{query,category:category||null});
  if(epoch!==memoryEpoch||query!==$("memorySearch").value.trim()||category!==$("memoryFilter").value)return;
  memoryRanked=notes;memoryPage=50;renderPersonalMemory();memoryNotice("Coincidencias FTS5 por relevancia · hasta 64 resultados.");
 }catch(e){memoryNotice("Búsqueda no confirmada: "+String(e));}
};

$("memoryTypedSearch").onclick=async()=>{
 if(busy||pendingSave||!api||!personalMemory)return;
 const query=$("memorySearch").value.trim();
 if(!query){memoryNotice("Escribe una pregunta completa, por ejemplo: ¿Cuál es mi editor predeterminado?");return;}
 const epoch=++memoryEpoch;
 // Conflict detection must consider all approved notes, not a chosen category.
 $("memoryFilter").value="";memoryRanked=[];memoryPage=50;busy=true;controls();renderPersonalMemory();
 memoryNotice("Consultando atributos explícitos de tus notas…");
 try{
  const result=await api.invoke("memory_lookup_typed",{query});
  if(epoch!==memoryEpoch||query!==$("memorySearch").value.trim())return;
  const messages={evidence:"Notas que coinciden con todos los atributos reconocidos. Verifica su contenido.",
   no_structured_evidence:"No hay evidencia suficiente para todos los atributos solicitados.",
   conflict:"Hay recuerdos incompatibles. Usa la búsqueda de notas para revisarlos.",
   unverified:"No se pudo verificar el atributo. No se seleccionaron recuerdos.",
   unsupported:"Esta consulta no está cubierta por la búsqueda de atributos. Puedes usar la búsqueda FTS5.",
   disabled:"La memoria está pausada. No se consultaron atributos."};
  if(!result||!Object.hasOwn(messages,result.status)||!Array.isArray(result.notes)||
     (result.status==="evidence"?!result.notes.length:result.notes.length!==0))throw Error("Recibo de consulta inválido");
  memoryRanked=result.status==="evidence"?result.notes:[];renderPersonalMemory();memoryNotice(messages[result.status]);
 }catch(e){if(epoch===memoryEpoch){memoryRanked=[];renderPersonalMemory();memoryNotice("No se confirmó la consulta de atributos: "+String(e));}}
 finally{busy=false;controls();}
};


// No generated prose or untrusted markup: display the backend's explicit
// epistemic state only, and invalidate it on changes to the evidence snapshot.
$("memoryFormalInput").oninput=()=>{$("memoryFormalResult").textContent="";};
$("memoryFormalVerify").onclick=async()=>{
 if(busy||pendingSave||!api||!personalMemory)return;
 const hypothesis=$("memoryFormalInput").value.trim(),out=$("memoryFormalResult");
 if(!hypothesis){out.textContent="Escribe una afirmación completa.";return;}
 const epoch=++memoryEpoch;busy=true;controls();out.textContent="Verificando notas aprobadas…";
 try{
  const r=await api.invoke("memory_formal_assess",{hypothesis});
  if(epoch!==memoryEpoch||hypothesis!==$("memoryFormalInput").value.trim())return;
  const epistemic={SUPPORTED:"Respaldada por tus notas.",REFUTED:"Refutada por tus notas.",CONTRADICTORY:"Conflicto: hay soporte y refutación.",UNKNOWN:"Evidencia insuficiente."};
  const other={AMBIGUOUS:"Afirmación ambigua: aclara la entidad o expresión.",UNRESOLVED:"Afirmación fuera del dominio formal admitido.",SYSTEM_ERROR:"Error técnico de verificación.",INVALID_INPUT:"Afirmación no válida.",NON_FACTUAL_MODAL:"La afirmación no expresa un hecho actual.",DISABLED:"La memoria está pausada."};
  if(!r||!Array.isArray(r.support_ids)||!Array.isArray(r.refute_ids)||!r.support_ids.concat(r.refute_ids).every(x=>typeof x==="string"))throw Error("Recibo inválido");
  if(r.status==="EVALUATED"&&Object.hasOwn(epistemic,r.epistemic)){
   out.textContent=epistemic[r.epistemic]+" Soportes: "+r.support_ids.length+" · refutaciones: "+r.refute_ids.length+".";
  }else if(Object.hasOwn(other,r.status)&&r.epistemic==null)out.textContent=other[r.status];
  else throw Error("Estado de verificación inválido");
 }catch(e){if(epoch===memoryEpoch)out.textContent="No se confirmó la verificación: "+String(e);}
 finally{busy=false;controls();}
};
$("memorySuggestToggle").onclick=()=>memoryAction("memory_set_suggestions",{enabled:!personalMemory.suggestions},"Preferencia de sugerencias guardada.");
$("memoryIntelligentToggle").onclick=()=>memoryAction("memory_set_intelligent",{enabled:!personalMemory.intelligent},"Preferencia de análisis local guardada.");
async function showMemoryRevisions(id){
 if(busy||pendingSave||!api)return;const epoch=memoryEpoch;
 try{const rows=await api.invoke("memory_revisions",{id});if(epoch!==memoryEpoch)return;
  const list=$("memoryRevisionList");list.replaceChildren();
  const title=document.createElement("h3");title.textContent="Versiones anteriores (no se usan en el chat)";list.append(title);
  if(!rows.length){const p=document.createElement("p");p.textContent="Sin revisiones conservadas.";list.append(p);}
  for(const r of rows){const row=document.createElement("div");row.className="memory-note";const p=document.createElement("p");p.textContent=r.text;const b=document.createElement("button");b.type="button";b.textContent="Eliminar revisión";
   b.onclick=async()=>{if(!confirm("¿Borrar esta versión anterior?"))return;if(await memoryAction("memory_delete_revision",{id:r.revision_id},"Revisión eliminada."))await showMemoryRevisions(id);};
   const restore=document.createElement("button");restore.type="button";restore.textContent="Restaurar esta versión";
   restore.onclick=async()=>{const current=personalMemory?.notes.find(n=>n.id===id);if(!current||busy||!confirm("¿Restaurar esta versión y conservar la actual como revisión?"))return;
    if(await memoryAction("memory_restore_revision",{id,revisionId:r.revision_id,expected:current.text},"Versión restaurada.")){resetMemoryEdit();memoryControls();await showMemoryRevisions(id);}};
   row.append(p,b,restore);list.append(row);}
  list.scrollIntoView?.({block:"nearest"});
 }catch(e){memoryNotice("Revisiones no confirmadas: "+String(e));}
}
$("memoryReview").onclick=async()=>{
 const old=personalMemory?.notes.find(n=>n.id===memoryEditId),proposed=$("memoryText").value.trim();
 if(!old||$("memoryReview").disabled)return;
 busy=true;phase="processing";operationId=crypto.randomUUID();controls();$("memoryReviewResult").textContent="Comparando con el modelo local…";
 try{const r=await api.invoke("memory_review",{id:old.id,expected:old.text,proposed,operationId});$("memoryReviewResult").textContent=(r.origin==="symbolic"?"Comparación directa (no aplicada): ":"Sugerencia del modelo (no aplicada): ")+({compatible:"Compatible",revise:"Posible actualización",duplicate:"Posible duplicado",contradict:"Posible contradicción",unrelated:"No relacionado",uncertain:"Incierto"}[r.action]||"Incierto")+" · "+r.reason;}
 catch(e){$("memoryReviewResult").textContent="No se confirmó la revisión: "+String(e);await reconcileModel();}
 finally{busy=false;phase="idle";operationId=null;cancelPendingId=null;controls();}
};
$("memoryRevise").onclick=async()=>{
 const old=personalMemory?.notes.find(n=>n.id===memoryEditId);if(!old||$("memoryRevise").disabled||!confirm("¿Reemplazar el recuerdo activo y conservar su versión anterior fuera del chat?"))return;
 const command=memoryDraftCandidate?"memory_candidate_approve":"memory_revise";
 if(await memoryAction(command,{...(memoryDraftCandidate?{candidate:memoryDraftCandidate,target:old.id}:{id:old.id}),expected:old.text,text:$("memoryText").value.trim(),category:$("memoryCategory").value,importance:Number($("memoryImportance").value),relevantOnly:$("memoryScope").value==="relevant"},"Revisión aprobada y guardada.")){resetMemoryEdit();memoryControls();await showMemoryRevisions(old.id);}
};
$("memoryConsolidate").onclick=async()=>{
 if(busy||!api)return;const epoch=memoryEpoch;busy=true;controls();memoryNotice("Buscando grupos similares…");
 try{const groups=await api.invoke("memory_consolidation_candidates");if(epoch!==memoryEpoch)return;
  const list=$("memoryClusters");list.replaceChildren();
  if(!groups.length)list.textContent="No hay grupos candidatos.";
  for(const group of groups){const row=document.createElement("div");row.className="memory-note";const p=document.createElement("p");p.textContent=group.map(n=>n.text).join(" · ");const button=document.createElement("button");button.type="button";button.textContent="Revisar primer recuerdo";button.onclick=()=>{if(busy)return;const old=group[0];resetMemoryEdit();memoryEditId=old.id;memoryDraftSource=old.source||"user";$("memoryText").value=old.text;$("memoryCategory").value=old.category||"general";$("memoryImportance").value=String(old.importance||3);$("memoryScope").value=old.relevant_only?"relevant":"always";$("memoryEditHeading").textContent="Editar nota";$("memoryCancelEdit").hidden=false;memoryControls();$("memoryText").focus();};row.append(p,button);list.append(row);}
  memoryNotice("Grupos candidatos; no se ha modificado ninguna nota.");
 }catch(e){memoryNotice("Consolidación no confirmada: "+String(e));}finally{busy=false;controls();}
};
$("memoryUsageRefresh").onclick=async()=>{
 if(busy||pendingSave||!api)return;
 try{const epoch=memoryEpoch;const usage=await api.invoke("memory_recent_usage");if(epoch!==memoryEpoch)return;const list=$("memoryUsageList");list.replaceChildren();
  if(!usage.length){list.textContent="No hay usos registrados.";return;}
  for(const u of usage){const p=document.createElement("p");p.textContent=new Date(u.ts*1000).toLocaleString()+" · "+(u.chat_id?("Chat "+u.chat_id.slice(0,8)+" · mensaje "+(u.turn_index+1)):u.turn_id.slice(0,8))+" · #"+u.rank+" · "+u.text;list.append(p);}
 }catch(e){memoryNotice("No se confirmó el registro de usos: "+String(e));}
};
$("memorySimilar").onclick=async()=>{
 if(busy||pendingSave||!api)return;
 const draft=$("memoryText").value.trim(),draftId=memoryEditId,editId=personalMemory?.notes.some(n=>n.id===draftId)?draftId:null,epoch=memoryEpoch;
 if(!draft)return;
 try{const similar=memoryDraftCandidate&&!editId?(await api.invoke("memory_review_neighbors",{text:draft,category:$("memoryCategory").value,excludeId:null})).map(note=>({note})):await api.invoke("memory_similar",{text:draft,excludeId:editId});
  if(epoch!==memoryEpoch||draft!==$("memoryText").value.trim()||draftId!==memoryEditId)return;
  const list=$("memorySimilarResults");list.replaceChildren();
  if(!similar.length){list.textContent="No hay coincidencias similares.";return;}
  for(const hit of similar){const row=document.createElement("div");row.className="memory-note";const p=document.createElement("p");p.textContent=hit.note.text;const b=document.createElement("button");b.type="button";b.textContent=editId?"Fusionar con esta nota":"Comparar con esta nota";
   b.onclick=async()=>{
    if(busy||pendingSave||draft!==$("memoryText").value.trim()||draftId!==memoryEditId)return;
    if(editId){if(memoryDraftCandidate){memoryNotice("Aprueba la propuesta como revisión de una sola nota; la fusión requiere edición manual.");return;}if(!confirm("¿Conservar el texto de tu edición como resultado de fusionar las dos notas? La otra se eliminará."))return;
     if(await memoryAction("memory_merge",{keepId:editId,removeId:hit.note.id,text:draft},"Notas fusionadas.")){resetMemoryEdit();memoryControls();}
    }else{if(!confirm("¿Abrir la nota existente y conservar tu borrador como nuevo texto editable?"))return;
     memoryEditId=hit.note.id;memoryDraftSource=hit.note.source||"user";$("memoryScope").value=hit.note.relevant_only?"relevant":"always";$("memoryCategory").value=hit.note.category||"general";$("memoryImportance").value=String(hit.note.importance||3);$("memoryEditHeading").textContent="Editar nota";$("memoryCancelEdit").hidden=false;list.replaceChildren();memoryControls();}
   };row.append(p,b);list.append(row);}
 }catch(e){memoryNotice("No se confirmó la búsqueda: "+String(e));}
};
$("memorySuggestionDismiss").onclick=async()=>{
 if(busy||!suggestedMemory)return;
 if(suggestedMemory.id){await memoryAction("memory_candidate_dismiss",{id:suggestedMemory.id},"Propuesta descartada.");}
 else advanceMemorySuggestion();
};
$("memorySuggestionReview").onclick=async()=>{
 if(busy||pendingSave||!suggestedMemory||!personalMemory?.enabled)return;
 if($("memoryText").value.trim()&&!confirm("¿Descartar el borrador de memoria sin guardar?"))return;
 const selected=suggestedMemory;
 // Do not destroy a manual draft or display candidate evidence until the
 // authoritative memory read confirms the proposal still exists and is enabled.
 if(!await showMemory())return;
 const draft=selected.id?(personalMemory.candidates||[]).find(p=>p.id===selected.id):selected;
 if(!draft||!personalMemory.enabled||(selected.id?!personalMemory.intelligent:!personalMemory.suggestions)){
  memoryNotice("La propuesta ya no está disponible. No se guardó ningún recuerdo.");return;
 }
 if(!draft.id&&suggestedMemory===selected)advanceMemorySuggestion();
 resetMemoryEdit();memoryDraftSource="suggested";memoryDraftCandidate=draft.id||null;memoryDraftLegacy=draft.id?null:draft;
 $("memoryText").value=draft.text;$("memoryCategory").value=draft.category;$("memoryImportance").value=String(draft.importance);$("memoryScope").value="relevant";
 $("memoryEditHeading").textContent="Revisar propuesta";$("memoryCancelEdit").hidden=false;
 syncMemoryCandidates();
 if(draft.evidence){$("memoryDraftEvidence").hidden=false;$("memoryDraftEvidence").textContent="Evidencia literal: "+draft.evidence+(draft.origin==="explicit"?" · sugerencia literal por regla (no inferencia del modelo)":" · confianza declarada por el modelo "+draft.confidence+"/5 (no verificada)");await $("memorySimilar").onclick();}
 memoryControls();$("memoryText").focus();
};
$("memoryPendingReview").onclick=()=>$("memorySuggestionReview").onclick();
$("memoryPendingDismiss").onclick=()=>$("memorySuggestionDismiss").onclick();
$("memoryCancelEdit").onclick=()=>{
 const legacy=memoryDraftLegacy;
 resetMemoryEdit();syncMemoryCandidates();
 if(legacy&&personalMemory?.enabled&&personalMemory?.suggestions){
  offerMemorySuggestions([legacy,...memoryProposalQueue.filter(p=>p.id||p.text!==legacy.text)]);
 }
 memoryControls();$("memoryText").focus();
};
$("memorySave").onclick=async()=>{
 if($("memorySave").disabled)return;
 if(!memoryEditId&&memoryDraftSource==="suggested"){
  const draft=$("memoryText").value.trim(),epoch=memoryEpoch;busy=true;controls();
  let hits;
  try{hits=memoryDraftCandidate?await api.invoke("memory_review_neighbors",{text:draft,category:$("memoryCategory").value,excludeId:null}):await api.invoke("memory_similar",{text:draft,excludeId:null});}
  catch(e){memoryNotice("No se confirmó la revisión de similares: "+String(e));return;}
  finally{busy=false;controls();}
  if(epoch!==memoryEpoch||draft!==$("memoryText").value.trim())return;
  if(hits.length&&!confirm("Hay recuerdos que conviene comparar. ¿Conservar esta propuesta como nota independiente? Puedes cancelar y revisar coincidencias.")){await $("memorySimilar").onclick();return;}
 }
 if(memoryDraftCandidate){
  if(memoryEditId){memoryNotice("Usa Guardar como revisión para aprobar un reemplazo conservando la versión anterior.");return;}
  if(await memoryAction("memory_candidate_approve",{candidate:memoryDraftCandidate,text:$("memoryText").value.trim(),relevantOnly:$("memoryScope").value==="relevant",category:$("memoryCategory").value,importance:Number($("memoryImportance").value)},"Propuesta aprobada y guardada.")){resetMemoryEdit();syncMemoryCandidates();memoryControls();$("memoryText").focus();}
  return;
 }
 if(!memoryEditId)memoryEditId=crypto.randomUUID();
 if(await memoryAction("memory_save",{id:memoryEditId,text:$("memoryText").value.trim(),relevantOnly:$("memoryScope").value==="relevant",category:$("memoryCategory").value,importance:Number($("memoryImportance").value),source:memoryDraftSource},"Nota guardada.")){resetMemoryEdit();memoryControls();$("memoryText").focus();}
};
$("memoryClear").onclick=async()=>{
 if(!confirm("¿Borrar todas las notas y pausar la memoria? Se bloqueará recuperar notas olvidadas desde copias anteriores. No se borrarán el historial ni los archivos de respaldo."))return;
 if(await memoryAction("memory_clear",{},"Memoria vacía y pausada.")){resetMemoryEdit();memoryControls();}
};
function setSettings(open,focus=false,source="toggle"){
 const wasOpen=!$("settings").hidden;
 clearMemoryBackupPreview();
 $("memoryView").hidden=true;$("main").classList.toggle("memory-open",false);$("memoryOpen").setAttribute("aria-expanded","false");
 $("settings").hidden=!open;$("timeline").hidden=open;
  $("researchPanel").hidden=open;$("form").hidden=open;$("metricDetails").closest(".foot").hidden=open;
 $("main").classList.toggle("settings-open",open);
 $("toggle").setAttribute("aria-expanded",String(open));
 $("toggle").textContent=open?"Volver al chat":"Modelos";
 $("quickSettings").hidden=open;
 if(open&&!wasOpen){settingsReturnFocus=source;$("settingsScroll").scrollTop=0;}
 updateChatTitle();
 if(open&&!wasOpen&&api)refreshRecent(false);
 if(!open&&wasOpen)syncLatest();
 if(focus)(open?$("settingsTitle"):$(settingsReturnFocus)).focus();
}
function focusSection(id){
 if($("toggle").disabled)return;
 if($("settings").hidden)setSettings(true,false,"quickSettings");
 $(id).focus();
}
$("quickSettings").onclick=()=>{$("advancedSettings").open=true;focusSection("advancedHeading");};
$("goFiles").onclick=()=>focusSection("filesHeading");
$("goExecution").onclick=()=>focusSection("executionHeading");
$("goAdvanced").onclick=()=>focusSection("advancedHeading");
function atLatest(){const t=$("timeline");return t.scrollHeight-t.scrollTop-t.clientHeight<=64;}
function jumpLatest(){$("timeline").scrollTop=$("timeline").scrollHeight;$("jumpLatest").hidden=true;}
function syncLatest(){ $("jumpLatest").hidden=atLatest(); }
$("timeline").addEventListener("scroll",syncLatest,{passive:true});
$("jumpLatest").onclick=jumpLatest;
function refreshThemeLabel(){
 const light=document.body.classList.contains("light");
 $("theme").textContent=light?"Oscuro":"Claro";$("theme").setAttribute("aria-pressed",String(light));$("theme").setAttribute("aria-label",light?"Activar tema oscuro":"Activar tema claro");
}
function updateChatTitle(){
 const title=!$("memoryView").hidden?"Memoria personal":$("settings").hidden?(current?.title||"Nueva conversación"):"Modelos y ajustes";
 $("conversationTitle").textContent=title;$("conversationTitle").title=title;
}
function updateEngineState(){
 const view=MiniConversation.enginePresentation(phase,busy,ready);
 if($("engineState").textContent!==view.label)$("engineState").textContent=view.label;
 if($("engineSummary").dataset.state!==view.state)$("engineSummary").dataset.state=view.state;
}
function samplingValues(){const out={};for(const [id,key] of [["topP","top_p"],["topK","top_k"],["minP","min_p"],["repeatPenalty","repeat_penalty"],["seed","seed"]]){const value=$(id).value.trim();if(value)out[key]=Number(value);}return out;}
function setDisabled(ids,value){
 const disabled=Boolean(value);for(const id of ids){const el=$(id);if(el.disabled!==disabled)el.disabled=disabled;}
}
function updateComposer(){
 setDisabled(["send"],busy||pendingSave||!ready||current?.messages.at(-1)?.role==="user"||!MiniConversation.hasDraft($("prompt").value));
 researchControls();
}
function selectedModelIssue(){
 const option=$("models").selectedOptions[0];
 const declared=key=>option?.dataset[key]?Number(option.dataset[key]):undefined;
 return MiniConversation.profileIssue({context:Number($("context").value),nativeContext:declared("nativeContext"),gpu:$("gpu").value==="gpu",layers:Number($("layers").value),blockCount:declared("blocks")});
}
function controls(){
 invalidateEstimate();
 const unavailable=busy||!api, locked=busy||pendingSave, generating=phase==="generating"||phase==="processing", loading=phase==="loading";
 const lastRole=current?.messages.at(-1)?.role, hasMessages=Boolean(current?.messages.length), canBranch=MiniConversation.lastUser(current)>=0;
 updateEngineState();$("timeline").setAttribute("aria-busy",String(generating));$("status").dataset.pending=String(pendingSave);
 setDisabled(["folder","models","modelSearch","context","gpu","max","temp","topP","topK","minP","repeatPenalty","seed","samplerPreset","applySamplerPreset","resetSampler","backup","refreshGpu","refreshMemory"],unavailable);
 setDisabled(["layers","kv"],unavailable||$("gpu").value!=="gpu");
 const selected=Boolean($("models").value)&&!$("models").selectedOptions[0]?.disabled&&scannedFolder===folderPath();
 const issue=selected?selectedModelIssue():"";
 if($("modelValidation").textContent!==issue)$("modelValidation").textContent=issue;
 $("modelValidation").hidden=!issue;
 const summary=loading?"Cargando modelo…":!selected?"Selecciona un archivo GGUF.":issue?issue:($("models").selectedOptions[0]?.dataset.name||"Modelo seleccionado")+" · "+$("context").value+" tokens · "+($("gpu").value==="cpu"?"CPU":"GPU híbrida");
 if($("selectionSummary").textContent!==summary)$("selectionSummary").textContent=summary;
 const gpu=$("gpu").value==="gpu";
 $("profileHint").hidden=!gpu;
 if(gpu)$("profileHint").textContent="Se utiliza un perfil híbrido de "+$("layers").value+" capa(s). Puedes ajustarlo en las opciones avanzadas; la carga debe validar el modelo.";
 $("chatActions").hidden=!hasMessages;
 $("pagination").hidden=!MiniConversation.showPagination(historyOffset,chats.length);
 $("prompt").placeholder=ready?"Escribe tu mensaje…":"Prepara tu mensaje…";
 setDisabled(["load"],unavailable||!selected||Boolean(issue));
 setDisabled(["scan"],unavailable||!folderPath());
 setDisabled(["recentModels","recentRefresh"],unavailable||recentPending);
 setDisabled(["recentOpen"],unavailable||recentPending||!recentCatalog.some(row=>row.id===$("recentModels").value));
 setDisabled(["estimateMemory"],unavailable||!selected||Boolean(issue));
 const canApplySuggestion=selected&&gpu&&$("kv").value==="no"&&suggestedLayers!==null&&estimateSnapshot===estimateKey()&&Number($("layers").value)!==suggestedLayers;
 $("applyGpuSuggestion").hidden=!canApplySuggestion;setDisabled(["applyGpuSuggestion"],unavailable||!canApplySuggestion);
 setDisabled(["unload"],unavailable||!ready);$("unload").hidden=!ready;
 setDisabled(["new"],locked);
 setDisabled(["zoom"],!zoomApi||zoomBusy);
 setDisabled(["historySearch"],unavailable);
 setDisabled(["prevHistory"],locked||!api||historyOffset===0);
 setDisabled(["moreHistory"],locked||!api||chats.length<50);
 setDisabled(["restoreHistory","importBackup","showImportJson","importJson"],locked||!api);
 setDisabled(["renameChat","forkChat","exportJson"],locked||!api||!hasMessages);
 setDisabled(["regenerateChat","editTurn"],locked||!api||!canBranch);
 setDisabled(["exportChat"],busy||!hasMessages);
 setDisabled(["saveProfile","restoreProfile","closeJson","jsonInput"],busy);
 updateComposer();memoryControls();
 setDisabled(["retry"],locked||!ready||lastRole!=="user");$("retry").hidden=busy||lastRole!=="user";
 const stopWasFocused=document.activeElement===$("stop");
 setDisabled(["stop"],(!loading&&!generating)||!operationId||Boolean(cancelPendingId));$("stop").hidden=!loading&&!generating;
 if(stopWasFocused&&$("stop").hidden)($("settings").hidden?$("prompt"):$("settingsTitle")).focus();
 setDisabled(["saveAgain","discardSave"],busy);$("saveAgain").hidden=!pendingSave;$("discardSave").hidden=!pendingSave;
 $("discardSave").textContent=pendingSaveKind==="user"?"Recuperar como borrador":"Descartar sin guardar";
 setDisabled(["toggle","quickSettings"],generating||phase==="saving"||(!$("memoryView").hidden&&busy));
 $("loadProgress").hidden=!loading;
 for(const el of $("history").querySelectorAll("button"))if(el.disabled!==locked)el.disabled=locked;
 for(const el of $("timeline").querySelectorAll("button[data-memory-action]"))el.disabled=locked||current?.messages[Number(el.dataset.turnIndex)]?.role!=="user";
 for(const el of $("timeline").querySelectorAll("button[data-turn-action]")){
  const valid=current?.messages[Number(el.dataset.turnIndex)]?.role===(el.dataset.turnAction==="edit"?"user":"assistant");
  el.disabled=Boolean(locked||!valid||(el.dataset.turnAction==="regenerate"&&!ready));
 }
}
function resetTurnEvidence(){
 $("contextMeter").hidden=true;$("contextMeter").value=0;$("memoryTurnSources").hidden=true;$("memoryTurnSources").textContent="";clearMemorySuggestion();
 $("budget").textContent=ready?"Ventana confirmada: "+ready.context:"Contexto pendiente";
 $("metrics").textContent="Métricas pendientes";$("finishReason").textContent="";
}
function active(r){if(estimateSnapshot!==null){estimateSnapshot=null;suggestedLayers=null;$("estimateResult").textContent="Estado del motor actualizado; vuelve a estimar memoria.";}ready=r;$("contextMeter").max=r?.context||8192;$("contextMeter").value=0;$("active").textContent=r? r.model+" · "+r.context+" tokens · "+r.profile:"Sin modelo cargado";$("active").title=r?$("active").textContent+" · SHA-256 local: "+(r.sha256||"no observado")+" · Licencia declarada (no verificada): "+(r.declared_license||"sin declaración GGUF"):"";$("modelIdentity").textContent=r?$("active").title:"Sin identidad de modelo cargado.";resetTurnEvidence();controls();}
// Query authoritative native state after failure; never assume an old model survived.
async function reconcileModel(){
 try{active(await api.invoke("current_model"));}catch(_){active(null);}
 return Boolean(ready);
}
async function copyText(text){try{await navigator.clipboard.writeText(text);return true;}catch(_){status("Portapapeles no disponible");return false;}}
function message(role,text,index=null){const box=document.createElement("article");box.className="msg "+role;
 const title=document.createElement("div");title.className="role";
 if(role==="assistant"){const avatar=document.createElement("span");avatar.className="avatar";avatar.textContent="M";avatar.setAttribute("aria-hidden","true");title.append(avatar);}
 const label=document.createElement("span");label.textContent=role==="user"?"Tú":role==="system"?"Sistema":"Asistente";title.append(label);
 box.setAttribute("aria-label",label.textContent);
 const actions=document.createElement("div");actions.className="message-actions";
 const copy=document.createElement("button");copy.type="button";copy.textContent="Copiar";copy.setAttribute("aria-label","Copiar mensaje de "+(role==="user"?"usuario":role==="assistant"?"asistente":"sistema"));const pre=document.createElement("pre");pre.textContent=text;copy.onclick=async()=>{if(await copyText(box.dataset.raw??pre.textContent))status("Mensaje copiado al portapapeles");};actions.append(copy);
 if(Number.isInteger(index)&&["user","assistant"].includes(role)){
  const turn=document.createElement("button");turn.type="button";turn.dataset.turnIndex=String(index);
  if(role==="user"){
   turn.textContent="Editar";turn.dataset.turnAction="edit";turn.title="Editar este mensaje en una rama independiente";turn.setAttribute("aria-label",turn.title);
   turn.onclick=()=>branchTurn(true,index);
   const remember=document.createElement("button");remember.type="button";remember.textContent="Recordar";remember.dataset.memoryAction="draft";remember.dataset.turnIndex=String(index);
   remember.title="Preparar una nota personal a partir de este mensaje; no se guarda automáticamente";
   remember.onclick=async()=>{
    if(busy||pendingSave||current?.messages[index]?.role!=="user")return;
    const content=current.messages[index].content;
    if($("memoryText").value.trim()&&!confirm("¿Descartar el borrador de memoria sin guardar?"))return;
    resetMemoryEdit();$("memoryText").value=content;
    await showMemory();memoryControls();$("memoryText").focus();
   };
   remember.disabled=busy||pendingSave;actions.append(remember);
  }else{
   turn.textContent="Crear variante";turn.dataset.turnAction="regenerate";turn.title="Generar otra respuesta en una rama independiente";turn.setAttribute("aria-label",turn.title);
   turn.onclick=()=>{const prior=current?.messages.slice(0,index).findLastIndex(m=>m.role==="user")??-1;if(prior>=0)return branchTurn(false,prior,true);};
  }
  turn.disabled=busy||pendingSave||(role==="assistant"&&(!ready||current?.messages[index]?.role!=="assistant"));actions.append(turn);
 }
 box.append(title,pre,actions);$("timeline").append(box);return {box,pre};}
function formatReply(view,text){view.box.dataset.raw=text;const body=document.createElement("div");body.className="markdown";MiniRenderer.render(document,body,text,copyText);view.pre.replaceWith(body);}

function render(){
 updateChatTitle();$("timeline").replaceChildren();
 if(!current||!current.messages.length){
  const d=document.createElement("div");d.id="welcome";d.className="welcome";
  const h=document.createElement("h1");h.textContent=ready?"¿En qué puedo ayudarte?":"Comienza con un modelo local";
  const p=document.createElement("p");p.textContent=ready?"Escribe una pregunta o elige una idea.":"Selecciona un archivo GGUF de tu equipo. El chat funciona sin servicio remoto obligatorio.";
  d.append(h,p);
  if(!ready){
   const choose=document.createElement("button");choose.type="button";choose.className="primary welcome-action";choose.textContent="Elegir modelo local";
   choose.onclick=()=>{setSettings(true);$("folder").focus();};d.append(choose);
  }else{
   const options=document.createElement("div");options.className="suggestions";
   for(const [label,prefix] of [["Explorar una idea","Ayúdame a explorar una idea: "],["Explicar un concepto","Explícame de manera sencilla: "],["Escribir código","Ayúdame a escribir código para: "]]){
    const button=document.createElement("button");button.type="button";button.textContent=label;
    button.addEventListener("click",()=>{
     if(MiniConversation.canSuggest($("prompt").value)){$("prompt").value=prefix;updateComposer();}
     else status("Conservé tu borrador. Puedes editarlo antes de enviar.");
     $("prompt").focus();
    });
    options.append(button);
   }
   d.append(options);
  }
  $("timeline").append(d);
 }else current.messages.forEach((m,index)=>{const v=message(m.role,m.content,index);if(m.role==="assistant")formatReply(v,m.content);});
 jumpLatest();
 for(const b of $("history").querySelectorAll("button[data-chat-id]")){if(current?.id===b.dataset.chatId)b.setAttribute("aria-current","true");else b.removeAttribute("aria-current");}
}
function confirmDraftChange(targetId){
 return current?.id===targetId||!MiniConversation.hasDraft($("prompt").value)||confirm("Hay un mensaje sin enviar. ¿Cambiar de conversación y descartar ese borrador?");
}
function openChat(chat){
 if(current?.id!==chat?.id){$("prompt").value="";clearResearch();$("researchPanel").open=false;resetTurnEvidence();}
 current=chat;setSettings(false);render();if(narrow.matches)setSidebar(false);controls();status(ready?"Conversación lista.":"Selecciona un modelo local para enviar.");$("prompt").focus();
}
function newChat(focus=true){
 if(busy||pendingSave)return;
 if(!current||!current.messages.length){if(!current){current={id:crypto.randomUUID(),title:"Nueva conversación",messages:[]};render();}setSettings(false);if(narrow.matches)setSidebar(false);controls();if(focus){const action=$("timeline").querySelector(".welcome-action");if(!ready&&action&&!MiniConversation.hasDraft($("prompt").value))action.focus();else $("prompt").focus();}return;}
 if(!confirmDraftChange(null))return;
 openChat({id:crypto.randomUUID(),title:"Nueva conversación",messages:[]});
}
async function history(offset=0){
 const epoch=++historyEpoch;
 const rows=await api.invoke("search_chats",{query:$("historySearch").value.trim(),offset});
 if(epoch!==historyEpoch)return;
 chats=rows;historyOffset=offset;renderHistory();
}
function renderHistory(){
 $("history").replaceChildren();
 if(!chats.length){const empty=document.createElement("p");empty.className="history-empty";empty.textContent=$("historySearch").value.trim()?"Sin conversaciones coincidentes":"Todavía no hay conversaciones."; $("history").append(empty);}
 for(const c of chats){
  const b=document.createElement("button");b.textContent=c.title;b.title=c.title;b.dataset.chatId=c.id;if(current?.id===c.id)b.setAttribute("aria-current","true");
  b.onclick=async()=>{if(busy||pendingSave||!confirmDraftChange(c.id))return;busy=true;controls();try{openChat(await api.invoke("get_chat",{id:c.id}));}catch(e){status(String(e))}finally{busy=false;controls();}};
  const row=document.createElement("div");row.append(b);
  const del=document.createElement("button");del.textContent="×";del.title="Eliminar conversación";del.setAttribute("aria-label","Eliminar conversación: "+c.title);
  del.onclick=async()=>{if(busy||pendingSave||!confirm(current?.id===c.id&&MiniConversation.hasDraft($("prompt").value)?"¿Eliminar esta conversación y su borrador sin enviar?":"¿Eliminar esta conversación?"))return;busy=true;controls();try{await api.invoke("delete_chat",{id:c.id});if(current?.id===c.id){openChat(null);}await history();}catch(e){status(String(e))}finally{busy=false;controls();}};
  row.append(del);$("history").append(row);
 }
 $("pageHistory").textContent="Página "+(historyOffset/50+1);
 $("prevHistory").disabled=busy||pendingSave||historyOffset===0;
 controls();
}
$("prevHistory").onclick=()=>history(Math.max(0,historyOffset-50)).catch(e=>status(String(e)));
$("moreHistory").onclick=()=>history(historyOffset+50).catch(e=>status(String(e)));
$("exportChat").onclick=()=>{if(current?.messages.length)copyText(MiniRenderer.exportMarkdown(current)).then(ok=>{if(ok)status("Conversación copiada como Markdown")});};
$("exportJson").onclick=async()=>{if(busy||pendingSave||!current?.messages.length)return;
 busy=true;controls();try{const raw=await api.invoke("export_chat_json",{id:current.id});if(await copyText(raw))status("JSON copiado al portapapeles. Contiene texto de la conversación.");}catch(e){status(String(e))}finally{busy=false;controls();}
};
$("showImportJson").onclick=()=>{if(!busy&&!pendingSave){$("jsonPanel").hidden=false;$("jsonInput").focus();}};
$("closeJson").onclick=()=>{if(!busy){$("jsonInput").value="";$("jsonPanel").hidden=true;$("showImportJson").focus();}};
$("importJson").onclick=async()=>{if(busy||pendingSave||!api)return;
 const raw=$("jsonInput").value;
 if(!raw.trim()||new TextEncoder().encode(raw).length>2*1024*1024)return status("JSON vacío o demasiado grande");
 if(!confirm("Importar como conversación nueva, sin modificar el original?")||!confirmDraftChange(null))return;
 busy=true;controls();try{
  const imported=await api.invoke("import_chat_json",{raw});$("jsonInput").value="";$("jsonPanel").hidden=true;openChat(imported);
  try{await history();status("Conversación importada como copia independiente");}catch(e){status("Importación guardada; no se actualizó la lista: "+String(e));}
 }catch(e){status(String(e))}finally{busy=false;controls();}
};
async function branchTurn(edit,index=MiniConversation.lastUser(current),generate=false){
 if(busy||pendingSave||!current?.messages.length)return;
 if(index<0||current.messages[index]?.role!=="user"||!confirmDraftChange(null)||(generate&&!ready))return;
 let replacement;if(edit){replacement=prompt("Editar este mensaje; se creará una rama sin modificar el original",current.messages[index].content);if(replacement===null)return;}
 let branched=false;
 try{
  const fork=MiniConversation.branch(current,crypto.randomUUID(),index,replacement);
  busy=true;controls();await api.invoke("save_chat",{chat:fork});openChat(fork);branched=true;status("Rama guardada. Original conservada. Pulsa Reintentar turno."+await historyWarning());
 }catch(e){status(String(e))}finally{busy=false;controls();}
 if(generate&&branched&&ready)await generateTurn();
}
$("regenerateChat").onclick=()=>branchTurn(false);
$("editTurn").onclick=()=>branchTurn(true);
$("applySamplerPreset").onclick=()=>{
 if(busy||!api)return;
 try{
  for(const [id,value] of Object.entries(MiniConversation.samplerPreset($("samplerPreset").value)))$(id).value=value;
  status("Perfil de generación aplicado. Conserva contexto, modelo, capas, semilla y salida máxima.");
 }catch(e){status(String(e));}
 controls();
};
$("resetSampler").onclick=()=>{
 if(busy||!api)return;
 for(const [id,value] of Object.entries({max:"1024",temp:"0.7",topP:"",topK:"",minP:"",repeatPenalty:"",seed:"",samplerPreset:"balanced"}))$(id).value=value;
 status("Generación restablecida; valores vacíos usan los predeterminados del motor. No se modificó el modelo.");
 controls();
};
const profileFields=["folder","context","gpu","layers","kv","max","temp","topP","topK","minP","repeatPenalty","seed"];
$("saveProfile").onclick=()=>{try{const values=Object.fromEntries(profileFields.map(id=>[id,$(id).value]));localStorage.setItem("mcf-profile-v1",JSON.stringify(values));status("Preferencias locales guardadas; no se carga ningún modelo automáticamente");}catch(e){status(String(e))}};
$("restoreProfile").onclick=()=>{try{const raw=localStorage.getItem("mcf-profile-v1");if(!raw){status("Sin preferencias guardadas");return;}const values=JSON.parse(raw);for(const id of profileFields){if(typeof values[id]==="string"&&values[id].length<=4096)$(id).value=values[id];}invalidateCatalog();controls();status("Preferencias recuperadas. Explora y selecciona el modelo manualmente.");}catch(e){status(String(e))}};
$("forkChat").onclick=async()=>{if(busy||pendingSave||!current?.messages.length||!confirmDraftChange(null))return;const original=current;const fork={id:crypto.randomUUID(),title:("Copia: "+original.title).slice(0,100),messages:structuredClone(original.messages)};busy=true;controls();try{await api.invoke("save_chat",{chat:fork});openChat(fork);await history();status("Conversación duplicada; original conservada");}catch(e){status(String(e))}finally{busy=false;controls();}};
$("restoreHistory").onclick=async()=>{
 if(busy||pendingSave)return;busy=true;controls();try{
  const names=await api.invoke("list_backups");if(!names.length){status("No hay respaldos locales");return;}
  const list=$("backupList");list.replaceChildren();for(const name of names){const o=document.createElement("option");o.value=name;o.textContent=name;list.append(o);}
  $("restorePanel").hidden=false;
 }catch(e){status(String(e))}finally{busy=false;controls();}
};
$("importBackup").onclick=async()=>{if(busy||pendingSave||!$("backupList").value||!confirm("Importar conversaciones como copias nuevas, sin sustituir el historial actual?"))return;
 busy=true;controls();try{const n=await api.invoke("import_backup",{name:$("backupList").value});await history();$("restorePanel").hidden=true;status(n+" conversaciones recuperadas como copias");}catch(e){status(String(e))}finally{busy=false;controls();}};
$("renameChat").onclick=async()=>{if(busy||pendingSave||!current?.messages.length)return;const title=prompt("Nuevo título",current.title);if(!title?.trim())return;busy=true;controls();try{await api.invoke("rename_chat",{id:current.id,title:title.trim()});current.title=title.trim();updateChatTitle();await history();status("Título actualizado");}catch(e){status(String(e))}finally{busy=false;controls();}};
$("backup").onclick=async()=>{if(busy||!api)return;busy=true;controls();try{const path=await api.invoke("backup_history");status("Copia local verificada: "+path);}catch(e){status(String(e))}finally{busy=false;controls();}};
// A successful SQLite write remains authoritative even if the secondary list cannot refresh.
async function historyWarning(){try{await history();return "";}catch(_){return " · no se actualizó la lista; vuelve a buscar.";}}
async function save(){
 const snapshot=structuredClone(current);
 let confirmedByReadback=false;
 try{await api.invoke("save_chat",{chat:snapshot});}
 catch(writeError){
  // A lost acknowledgement is ambiguous. Query the same SQLite-backed chat once;
  // neither repeat the write automatically nor proceed on a divergent snapshot.
  let observed;
  try{observed=await api.invoke("get_chat",{id:snapshot.id});}catch(_){throw writeError;}
  if(!MiniConversation.sameSnapshot(snapshot,observed))throw writeError;
  confirmedByReadback=true;
 }
 return (confirmedByReadback?" · Confirmado mediante lectura local.":"")+await historyWarning();
}
$("saveAgain").onclick=async()=>{if(busy||!pendingSave)return;busy=true;phase="saving";controls();try{const user=pendingSaveKind==="user";const warning=await save();pendingSave=false;pendingSaveKind=null;status((user?"Mensaje guardado. Pulsa Reintentar turno.":"Guardado confirmado")+warning);}catch(e){status("Guardado pendiente; la copia en memoria no acredita persistencia: "+String(e));}finally{busy=false;phase="idle";controls();}};
$("discardSave").onclick=async()=>{
 if(busy||!pendingSave)return;
 if(pendingSaveKind==="user"){
  if(MiniConversation.hasDraft($("prompt").value)){status("Conserva o vacía el borrador actual antes de recuperar el mensaje pendiente.");$("prompt").focus();return;}
  if(!confirm("¿Recuperar el mensaje como borrador en una conversación nueva, sin modificar el historial guardado?"))return;
  const draft=current.messages.at(-1).content;
  pendingSave=false;pendingSaveKind=null;
  // An IPC failure does not prove that a database write failed. Do not overwrite or delete anything.
  openChat({id:crypto.randomUUID(),title:"Nueva conversación",messages:[]});
  $("prompt").value=draft;updateComposer();status("Mensaje recuperado como borrador. El historial guardado no se modificó.");return;
 }
 if(!confirm("¿Descartar la respuesta no confirmada? Puedes copiarla antes."))return;
 busy=true;controls();try{current=await api.invoke("get_chat",{id:current.id});pendingSave=false;pendingSaveKind=null;render();status("Se recuperó la última versión guardada."+await historyWarning());}catch(e){status(String(e));}finally{busy=false;controls();}
};
async function refreshMemory(){if(!api)return;try{const m=await api.invoke("physical_memory");const gib=n=>(n/1073741824).toFixed(2);$("physical").textContent="RAM libre "+gib(m.physical_available_bytes)+" / "+gib(m.physical_total_bytes)+" GiB · margen de commit del proceso "+gib(m.commit_available_bytes)+" GiB · "+m.logical_cpus+" hilos lógicos";}catch(e){$("physical").textContent="Memoria no observada: "+String(e);}}
$("refreshMemory").onclick=refreshMemory;
$("refreshGpu").onclick=async()=>{if(busy||!api)return;busy=true;controls();try{
 const rows=await api.invoke("gpu_memory");const gib=n=>(n/1073741824).toFixed(2);
 $("gpuReading").textContent=rows.map(g=>g.name+" · VRAM libre "+gib(g.free_bytes)+" / "+gib(g.total_bytes)+" GiB").join(" | ")+" (NVML, no presupuesto DXGI)";
}catch(e){$("gpuReading").textContent="VRAM desconocida: "+String(e);}finally{busy=false;controls();}};
$("estimateMemory").onclick=async()=>{if(busy||$("estimateMemory").disabled)return;estimateSnapshot=estimateKey();suggestedLayers=null;busy=true;controls();try{
 const folder=folderPath(),path=$("models").value,context=Number($("context").value),gib=n=>(n/1073741824).toFixed(2);
 if($("gpu").value==="gpu"){
  const e=await api.invoke("estimate_hybrid_memory",{folder,path,profile:{context,gpu:true,layers:Number($("layers").value),quant_kv:$("kv").value==="yes"}});
  $("estimateResult").textContent="Híbrido/F16 (estimación): RAM/commit "+gib(e.host_estimate_bytes)+" GiB · GPU "+gib(e.gpu_estimate_bytes)+" / "+gib(e.available_vram_bytes)+" GiB libres · "+(e.fits_estimate?"dentro del presupuesto observado":"supera presupuesto observado")+"; requiere medición real.";
  const n=e.suggested_gpu_layers, bytes=e.suggested_gpu_estimate_bytes, reserve=e.suggestion_reserve_bytes;
  if(Number.isSafeInteger(n)&&n>=2&&n<=128&&Number.isSafeInteger(bytes)&&bytes>0&&Number.isSafeInteger(reserve)&&reserve>0&&bytes+reserve<=e.available_vram_bytes){
   const blocks=Number($("models").selectedOptions[0]?.dataset.blocks);
   if(Number.isSafeInteger(blocks)&&blocks>0&&n<=blocks+1)suggestedLayers=n;
   $("estimateResult").textContent+=" Candidato estimado: "+n+" capas ("+gib(bytes)+" GiB, reserva adicional "+gib(reserve)+" GiB). Puedes ajustar Capas GPU; no se carga automáticamente.";
  }else if(n===null&&bytes===null){
   $("estimateResult").textContent+=" No se estima espacio para offload de capas repetidas; considera CPU o un modelo menor.";
  }
 }else{
  const e=await api.invoke("estimate_memory",{folder,path,context});
  $("estimateResult").textContent="CPU/F16 estimación: "+gib(e.estimate_bytes)+" GiB (KV "+gib(e.kv_bytes)+", margen "+gib(e.allowance_bytes)+") · "+(e.fits_estimate?"dentro del presupuesto observado":"supera presupuesto observado")+"; no garantiza carga.";
 }
}catch(e){$("estimateResult").textContent=String(e);}finally{busy=false;controls();}};
$("applyGpuSuggestion").onclick=()=>{
 if($("applyGpuSuggestion").disabled||suggestedLayers===null||estimateSnapshot!==estimateKey())return;
 const n=suggestedLayers;$("layers").value=String(n);controls();
 $("estimateResult").textContent="Se solicitarán "+n+" capas GPU. Vuelve a estimar si deseas revisar el nuevo perfil; la carga aún no se ha iniciado.";
 $("layers").focus();
};
$("historySearch").oninput=()=>{++historyEpoch;clearTimeout(historyTimer);historyTimer=setTimeout(()=>history().catch(e=>status(String(e))),200);};$("new").onclick=()=>newChat();try{document.body.classList.toggle("light",localStorage.getItem("mcf-theme")==="light");}catch(_){}refreshThemeLabel();$("theme").onclick=()=>{const light=document.body.classList.toggle("light");try{localStorage.setItem("mcf-theme",light?"light":"dark");}catch(_){}refreshThemeLabel();};$("toggle").onclick=()=>{setSettings($("settings").hidden,true);};
function catalogPlaceholder(message){
 rankModels=false;
 $("modelSearch").value="";$("modelSearchGroup").hidden=true;$("modelCount").textContent="";
 $("models").setAttribute("size","1");$("models").replaceChildren();
 const option=document.createElement("option");
 option.value="";option.textContent=message;$("models").append(option);
}
$("scan").onclick=async()=>{
 if($("scan").disabled)return;
 busy=true;scannedFolder=null;
 if(estimateSnapshot!==null){estimateSnapshot=null;suggestedLayers=null;$("estimateResult").textContent="Catálogo actualizado; vuelve a estimar memoria.";}
 const folder=folderPath();$("folder").value=folder;
 catalogPlaceholder("Buscando archivos GGUF…");updateModelDescription();status("Buscando modelos en la carpeta local…");controls();
 try{
  const models=await api.invoke("scan_models",{folder});
  $("models").replaceChildren();scannedFolder=folder;
  rankModels=["qwen3-embedding-0.6b-q8_0.gguf","qwen3-reranker-0.6b-q8_0.gguf"].every(name=>models.some(m=>m.name?.toLowerCase()===name));
  let admitted=0;
  for(const m of models){
   const o=document.createElement("option");o.value=m.path;
   const quant=MiniConversation.fileTypeLabel(m.file_type),size=MiniConversation.fileSizeLabel(m.bytes);
   o.textContent=m.name+" · "+quant+" · "+size;
   o.dataset.quant=quant;o.dataset.size=size;o.dataset.name=m.name;
   o.dataset.license=m.declared_license||"No informada";o.dataset.metadataStatus=m.metadata_status;
   if(Number.isSafeInteger(m.bytes))o.dataset.bytes=String(m.bytes);
   o.disabled=m.metadata_status!=="inspected"||!m.native_context||m.native_context<8192;
   if(o.disabled)o.textContent+=m.metadata_status!=="inspected"?" · "+m.metadata_status:" · No admisible (8K)";
   else admitted++;
   if(m.native_context)o.dataset.nativeContext=String(m.native_context);
   if(m.block_count)o.dataset.blocks=String(m.block_count);
   o.title=m.metadata_status+" | arquitectura: "+(m.architecture||"no informada")+(Number.isSafeInteger(m.file_type)?" | tipo GGUF declarado: "+m.file_type:"")+" | licencia declarada: "+(m.declared_license||"no informada")+" | capas: "+(m.block_count??"?")+" | cabezas KV: "+(m.kv_heads??"?")+" | embedding: "+(m.embedding_length??"?");
   $("models").append(o);
  }
  if(!models.length)catalogPlaceholder("Sin modelos en esta carpeta");
  else{
   const first=Array.from($("models").options).find(o=>!o.disabled);
   if(first)$("models").value=first.value;
   $("models").setAttribute("size",String(Math.min(5,Math.max(2,models.length))));
   $("modelSearchGroup").hidden=false;filterCatalog();
  }
  updateModelDescription();
  status(!models.length?"No se encontraron archivos GGUF. Elige otra carpeta.":admitted?admitted+" de "+models.length+" archivos con metadatos admisibles y contexto declarado ≥8192.":"Ningún archivo supera la prevalidación. Consulta los motivos del catálogo.");
 }catch(e){
  catalogPlaceholder("No se pudo explorar la carpeta");updateModelDescription();
  status("No se pudo consultar la carpeta local. Revisa la ruta y vuelve a buscar. "+String(e),"error");
 }finally{busy=false;controls();}
};
async function refreshRecent(announce){
 if(recentPending||!api)return;
 recentPending=true;const prior=$("recentModels").value,hadRecent=recentCatalog.length>0;controls();
 try{
  recentCatalog=await api.invoke("catalog_models");
  $("recentModels").replaceChildren();
  const blank=document.createElement("option");blank.value="";blank.textContent=recentCatalog.length?"Selecciona una referencia":"Sin modelos recientes";$("recentModels").append(blank);
  for(const row of recentCatalog){
   const option=document.createElement("option");option.value=row.id;
   option.textContent=row.model.name+" · "+(row.last_result==="ready"?"Carga confirmada":row.last_result==="cancelled"?"Carga cancelada":"Fallo de carga");
   option.title="SHA-256 observado: "+row.sha256+" · referencia histórica";$("recentModels").append(option);
  }
  const preferred=recentCatalog.find(row=>row.id===prior)||recentCatalog.find(row=>row.last_result==="ready");
  $("recentModels").value=preferred?.id||"";
  if(!announce&&!hadRecent&&recentCatalog.length&&!$("settings").hidden&&!folderPath())$("recentGroup").open=true;
  if(announce&&!busy)status(recentCatalog.length+" referencias locales; selección pendiente");
 }catch(e){recentCatalog=[];$("recentModels").replaceChildren();const option=document.createElement("option");option.value="";option.textContent="Referencias no disponibles";$("recentModels").append(option);if(announce&&!busy)status("Catálogo no disponible: "+String(e));}
 finally{recentPending=false;controls();}
}
$("recentRefresh").onclick=()=>{if(!$("recentRefresh").disabled)return refreshRecent(true);};
$("recentModels").addEventListener("change",controls);
$("recentOpen").onclick=async()=>{
 if($("recentOpen").disabled)return;
 const row=recentCatalog.find(item=>item.id===$("recentModels").value);
 if(!row)return;
 $("folder").value=row.folder;invalidateCatalog();controls();
 await $("scan").onclick();
 const option=Array.from($("models").options).find(item=>item.value===row.model.path&&!item.disabled);
 if(!option||scannedFolder!==row.folder.trim()){status("La referencia no está disponible o no es admisible. Selecciona un archivo válido.");return;}
 $("models").value=option.value;filterCatalog();updateModelDescription();controls();
 status("Referencia encontrada; pulsa Cargar modelo para revalidar identidad y contexto.");
};
function invalidateCatalog(){
 if(scannedFolder===folderPath())return;
 scannedFolder=null;catalogPlaceholder("Busca modelos en la carpeta");updateModelDescription();
}
function updateModelDescription(){
 const option=$("models").selectedOptions[0],selected=Boolean(option?.value);
 $("modelFacts").hidden=!selected;
 if(!selected){
  $("modelDetails").open=false;
  $("modelDescription").textContent="Busca en una carpeta local para descubrir tus modelos.";
  return;
 }
 $("modelDescription").textContent=option.disabled?(option.dataset.metadataStatus!=="inspected"?option.dataset.metadataStatus:"El contexto declarado no permite la carga mínima de 8192 tokens."):"Archivo detectado. Se verificará su identidad, contexto y admisión al cargar.";
 $("factSize").textContent=option.dataset.size||"No observado";
 $("factSize").title=option.dataset.bytes?option.dataset.bytes+" bytes":"";
 $("factQuant").textContent=option.dataset.quant||"No declarada";
 $("factContext").textContent=option.dataset.nativeContext?Number(option.dataset.nativeContext).toLocaleString("es-MX")+" tokens":"No declarado";
 $("factLicense").textContent=option.dataset.license||"No informada";
 $("modelTechnical").textContent=option.title||"Metadatos no disponibles";
}
// Filter only presentation, never admission, selection or load.
function filterCatalog(){
 const query=$("modelSearch").value.trim().toLocaleLowerCase();
 const selection=$("models").value;
 let matches=0,total=0,kept=false;
 for(const option of $("models").options){
  if(!option.value)continue;
  total++;
  const match=option.textContent.toLocaleLowerCase().includes(query);
  if(match)matches++;
  const pinned=option.value===selection&&!match;
  if(pinned)kept=true;
  option.hidden=!match&&!pinned;
 }
 const summary=total?(matches+" de "+total+" archivo(s)"+(kept?" · selección conservada":"")):"";
 if($("modelCount").textContent!==summary)$("modelCount").textContent=summary;
}
for(const event of ["input","change"])$("modelSearch").addEventListener(event,filterCatalog);
$("models").addEventListener("change",()=>{filterCatalog();updateModelDescription();controls();});
$("folder").addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.isComposing&&!$("scan").disabled){e.preventDefault();$("scan").onclick();}});
$("folder").addEventListener("input",()=>{invalidateCatalog();controls();});
$("gpu").addEventListener("change",()=>{
 // A single layer is a conservative initial request, not a claim of compatibility.
 if($("gpu").value==="gpu"&&Number($("layers").value)===0)$("layers").value="1";
 controls();
});
for(const id of ["context","layers","kv"])$(id).addEventListener("change",controls);
$("layers").addEventListener("input",controls);
// Native WebDriver clear/autofill can dispatch change rather than input; blur is a final resync.
for(const event of ["input","change","blur"])$("prompt").addEventListener(event,updateComposer);
$("settings").addEventListener("keydown",event=>{if(event.key==="Escape"&&!$("toggle").disabled){event.preventDefault();setSettings(false,true);}});
document.addEventListener("keydown",event=>{
 if(!event.ctrlKey||event.altKey||event.metaKey||event.isComposing||event.repeat)return;
 const key=event.key.toLowerCase();
 if(zoomApi&&["+", "=", "-", "0"].includes(key)){
  event.preventDefault();const index=zoomLevels.indexOf(zoomCurrent);
  applyZoom(key==="0"?1:zoomLevels[Math.max(0,Math.min(zoomLevels.length-1,index+(key==="-"?-1:1)))]);
 }
 else if(key==="n"&&!$("new").disabled){event.preventDefault();newChat();}
 else if(key==="f"&&!$("historySearch").disabled){event.preventDefault();setSidebar(true);$("historySearch").focus();}
 else if(key===","&&!$("toggle").disabled){event.preventDefault();if(narrow.matches)setSidebar(false);setSettings($("settings").hidden,true);}
});
$("load").onclick=async()=>{if($("load").disabled)return;busy=true;phase="loading";operationId=crypto.randomUUID();active(null);status("Validando modelo GGUF…");refreshMemory();const id=operationId;$("loadProgress").removeAttribute("value");
 const progress=MiniStream.loadProgress(id,(message,event)=>{
  if(operationId!==id||cancelPendingId)return;
  status(message);
  if(event.stage==="hashing_model"){const p=Math.floor(event.bytes_read/event.bytes_total*100);$("loadProgress").setAttribute("value",String(p));}
  else $("loadProgress").removeAttribute("value");
 });try{const channel=new api.Channel();channel.onmessage=event=>progress.receive(event);const gpu=$("gpu").value==="gpu";const r=await api.invoke("load_model",{operationId,onProgress:channel,folder:folderPath(),path:$("models").value,profile:{context:Number($("context").value),gpu,layers:gpu?Number($("layers").value):0,quant_kv:gpu&&$("kv").value==="yes"}});operationId=null;cancelPendingId=null;active(r);status(r.catalog_persisted===false?"Modelo disponible; no se pudo guardar la referencia local.":"Modelo disponible");setSettings(false);if(!current?.messages.length)render();$("prompt").focus();}catch(e){operationId=null;cancelPendingId=null;const preserved=await reconcileModel();status(String(e)+(preserved?". Modelo anterior disponible.":""),"error");}finally{progress.close();operationId=null;cancelPendingId=null;busy=false;phase="idle";controls();}};
$("unload").onclick=async()=>{busy=true;controls();try{await api.invoke("unload");active(null);status("Motor descargado");if(!current?.messages.length)render();}catch(e){const preserved=await reconcileModel();if(!current?.messages.length)render();status(String(e)+(preserved?". Modelo todavía disponible.":". Modelo no disponible."));}finally{busy=false;controls();}};
$("stop").onclick=async()=>{
 const id=operationId;if(!id||cancelPendingId)return;
 cancelPendingId=id;controls();
 try{
  const accepted=await api.invoke("cancel",{operationId:id});
  if(operationId!==id)return;
  if(accepted){status("Cancelación solicitada; esperando fin de operación");return;}
  cancelPendingId=null;status("Operación no activa todavía o ya finalizada");
 }catch(e){if(operationId===id){cancelPendingId=null;status(String(e));}}
 finally{if(operationId===id)controls();}
};
function validGeneration(){
 for(const id of ["max","temp","topP","topK","minP","repeatPenalty","seed"]){
  const field=$(id);
  if(!field.checkValidity()||(["max","temp"].includes(id)&&!field.value.trim())){
   setSettings(true);$("advancedSettings").open=true;
   status("Revisa el valor de "+field.closest("label").textContent.trim());field.focus();field.reportValidity();return false;
  }
 }
 return true;
}
async function generateTurn(){
 if(busy||pendingSave||!ready||!current||current.messages.at(-1)?.role!=="user"||!validGeneration())return;
 setSettings(false);
 busy=true;phase="saving";resetTurnEvidence();controls();render();status("Guardando mensaje…");const reply=message("assistant","",current.messages.length);
 let answer="",reason="",userSaved=false,finished=false,session=null,auditWarning=null;
 const detail=document.createElement("details");detail.hidden=true;
 const summary=document.createElement("summary");summary.textContent="Razonamiento emitido por el modelo";
 const reasoning=document.createElement("pre");detail.append(summary,reasoning);reply.box.insertBefore(detail,reply.pre);
 function paintReply(){
  const follow=atLatest();reply.pre.textContent=answer;reasoning.textContent=reason;detail.hidden=!reason;
  if(follow)jumpLatest();else syncLatest();
 }
 const batch=MiniStream.frameBatch(paintReply,fn=>requestAnimationFrame(fn),id=>cancelAnimationFrame(id));

 try{
  await save();userSaved=true;const channel=new api.Channel();const maxTokens=Number($("max").value);
  session=MiniStream.create(5000,event=>{
   const d=event.data;
   if(event.kind==="budget"){if(d.output_limit!==maxTokens||d.prompt_tokens+d.output_limit+32>ready.context)throw Error("Presupuesto incoherente con el contexto o la salida solicitada");$("budget").textContent=d.prompt_tokens+" entrada / "+ready.context+" · salida hasta "+d.output_limit+(Number.isSafeInteger(d.memory_notes)?" · "+d.memory_notes+" nota(s) de memoria":"")+(Number.isSafeInteger(d.memory_tokens)?" · "+d.memory_tokens+"/600 tokens memoria · "+(d.memory_candidates-d.memory_notes)+" candidatas omitidas":"");if(Array.isArray(d.memory_ids)&&d.memory_ids.length){const labels=d.memory_ids.map(id=>personalMemory?.notes.find(n=>n.id===id)?.text||id);$("memoryTurnSources").textContent="Recuerdos incluidos: "+labels.join(" · ");$("memoryTurnSources").hidden=false;}$("contextMeter").max=ready.context;$("contextMeter").value=d.prompt_tokens+d.output_limit+32;$("contextMeter").hidden=false;}
   if(event.kind==="token"||event.kind==="reasoning"){
    if(phase==="processing"){phase="generating";controls();if(!cancelPendingId)status("Generando respuesta…");}
    if(event.kind==="token")answer+=d;else reason+=d;
    batch.schedule();
   }
   if(event.kind==="metrics"){
    const first=d.ttft_ms==null?"TTFT desconocido":"TTFT "+d.ttft_ms+" ms";
    const count=d.completion_tokens==null?"tokens desconocidos":d.completion_tokens+" tokens";
    const rate=d.tokens_per_second==null?"tasa desconocida":d.tokens_per_second.toFixed(2)+" tok/s extremo a extremo";
    const decode=Number.isFinite(d.decode_tokens_per_second)?" · "+d.decode_tokens_per_second.toFixed(2)+" tok/s decodificación (motor)":"";
    $("metrics").textContent=first+" · "+count+" · "+rate+decode+" · "+(d.elapsed_ms/1000).toFixed(2)+" s";
   }
  });
  channel.onmessage=session.receive;
  operationId=crypto.randomUUID();phase="processing";controls();status("Preparando contexto…");
  const result=await session.join(api.invoke("chat",{operationId,messages:current.messages,maxTokens,temperature:Number($("temp").value),sampling:samplingValues(),onEvent:channel,chatId:current.id,turnIndex:current.messages.length-1}).then(warning=>{auditWarning=warning;return warning;}));
  operationId=null;cancelPendingId=null;batch.flush();if(!answer.trim())throw Error("Sin respuesta textual");
  finished=true;current.messages.push({role:"assistant",content:answer});phase="saving";controls();status("Guardando respuesta…");
  const follow=atLatest();formatReply(reply,answer);if(follow)jumpLatest();else syncLatest();$("finishReason").textContent="Motivo de término informado por el motor: "+result.finish_reason;
  const warning=await save();status(MiniConversation.completionStatus(result.finish_reason)+warning+(typeof auditWarning==="string"?" · "+auditWarning:""));
  const userText=current.messages.at(-2)?.content;
  if(personalMemory?.enabled&&personalMemory?.intelligent&&typeof userText==="string"){
   operationId=crypto.randomUUID();phase="processing";controls();status("Respuesta guardada · buscando posibles recuerdos (opcional)…");
   try{const receipt=await api.invoke("memory_extract",{userText,operationId});const proposals=receipt.candidates;personalMemory=await api.invoke("memory_get");if(proposals.length)offerMemorySuggestions(proposals);else syncMemoryCandidates();status("Respuesta guardada · "+(proposals.length?"revisa las propuestas de memoria.":"sin propuestas de memoria.")+(receipt.stats.fallback?" · el GGUF no propuso un hecho validado; sugerencia literal por regla.":""));}
   catch(e){await reconcileModel();status("Respuesta guardada · análisis de memoria no confirmado: "+String(e),"warning");}
   finally{operationId=null;cancelPendingId=null;}
  }
  if(!suggestedMemory&&personalMemory?.enabled&&personalMemory?.suggestions){const proposal=MiniConversation.suggestMemory(userText);if(proposal){try{if(await api.invoke("memory_suggestion_allowed",{text:proposal.text}))offerMemorySuggestions([proposal]);}catch(_){/* No mostrar sugerencias sin comprobar el borrado. */}}}
 }catch(e){
  operationId=null;cancelPendingId=null;batch.flush();
  if(finished){pendingSave=true;pendingSaveKind="assistant";status("Respuesta completa, pero no se confirmó el guardado. Conserva la copia en memoria: "+String(e),"warning");}
  else if(!userSaved){pendingSave=true;pendingSaveKind="user";render();status("No se confirmó el guardado del mensaje; se conserva la copia en memoria. Reintenta el guardado o recupera el texto como borrador. "+String(e),"warning");}
  else{const preserved=await reconcileModel();status("Turno incompleto: "+String(e)+(preserved?". Modelo disponible; corrige la entrada y reintenta.":". Recarga el modelo y reintenta."),"warning");reply.pre.textContent=answer?answer+"\n[respuesta parcial, no guardada]":"No se recibió una respuesta completa. Puedes reintentar el turno.";}
 }finally{batch.close();session?.close();operationId=null;cancelPendingId=null;busy=false;phase="idle";controls();}
}
$("retry").onclick=generateTurn;
$("form").onsubmit=e=>{e.preventDefault();if(busy||pendingSave||!ready)return;const text=$("prompt").value.trim();if(!text||!validGeneration())return;setSettings(false);if(!current)current={id:crypto.randomUUID(),title:"Nueva conversación",messages:[]};if(current.messages.at(-1)?.role==="user")return status("Turno anterior incompleto: pulsa Reintentar turno.");current.messages.push({role:"user",content:text});if(current.messages.length===1)current.title=text.slice(0,70);$("prompt").value="";clearResearch();$("researchPanel").open=false;$("prompt").focus();generateTurn();};
$("prompt").addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey&&!e.isComposing&&!$("send").disabled){e.preventDefault();$("form").requestSubmit();}});
if(api){newChat(false);const epoch=memoryEpoch;api.invoke("memory_get").then(m=>{if(epoch===memoryEpoch){personalMemory=m;renderPersonalMemory();}}).catch(()=>{if(epoch===memoryEpoch){$("memoryBadge").textContent="Sin confirmar";}});status("Selecciona un modelo local para enviar.");history().catch(e=>status(String(e)));refreshMemory();try{const saved=Number(localStorage.getItem("mcf-zoom"));if(zoomLevels.includes(saved)&&saved!==1)applyZoom(saved,false);}catch(_){}}else{render();renderHistory();status("Vista estática: abre la aplicación Tauri para usar el motor.");}controls();



