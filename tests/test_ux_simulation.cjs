const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),{randomUUID}=require('node:crypto');
// Offline UX scenario tests: the real frontend scripts run in an intentionally small DOM/IPC fixture.
// This does not model layout, browser event dispatch, native WebView2, GGUF inference or persistence.
const dir=path.join(__dirname,'..','frontend');
const {test}=require('node:test');
// Parse only the project's static, well-formed markup; no general-purpose HTML parsing is attempted.
function staticMarkup(source){
 const root={tag:'document',attrs:{},text:'',children:[]},stack=[root];
 const voidTags=new Set(['meta','link','input','br','hr','img','area','base','embed','param','source','track','wbr','col']);
 for(const token of source.matchAll(/<!--[\s\S]*?-->|<![^>]*>|<\/?[A-Za-z][^>]*>|[^<]+/g)){
  const raw=token[0],parent=stack.at(-1);
  if(raw.startsWith('<!'))continue;
  if(raw.startsWith('</')){assert.equal(parent.tag,raw.slice(2,-1).trim().toLowerCase(),'unbalanced fixture HTML');stack.pop();continue;}
  if(!raw.startsWith('<')){parent.text+=raw;continue;}
  const match=/^<([\w-]+)([\s\S]*?)>$/.exec(raw);assert.ok(match,'fixture tag');
  const tag=match[1].toLowerCase(),attrs={};
  for(const a of match[2].matchAll(/([\w:-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g))attrs[a[1]]=a[2]??a[3]??a[4]??'';
  const node={tag,attrs,text:'',children:[]};parent.children.push(node);if(!voidTags.has(tag))stack.push(node);
 }
 assert.equal(stack.length,1,'unbalanced fixture HTML');return root;
}
const html=staticMarkup(fs.readFileSync(path.join(dir,'index.html'),'utf8'));
function environment({narrow=false,db=new Map(),storage=new Map(),recent=false,personal={enabled:true,notes:[]}}={}){
 let doc, clipboard='', activeModel=null, nextScan='normal', nextLoad='normal', nextChat='normal',failHistoryAt=null,historyCount=0,nextUnload='normal',cancelAck=null,persistWait=null,holdSaveAt=null,saveCount=0,failSaveAt=null,lostAckAt=null,readbackMode=null,pending=null,confirms=[],promptText='Edited question',zoom=1,memoryGetFailure=false;
 const calls=[],frames=new Map();let fid=0;const backupName='memory-fixture.json',backupNote={id:'backup-id',text:'Nota restaurable',category:'proyecto',importance:4,relevant_only:true};
 const toAttr=k=>k.replace(/[A-Z]/g,m=>'-'+m.toLowerCase());
 function matches(el,s){if(!el||el.tag==='#text')return false;const m=/^(?:([a-zA-Z0-9_-]+))?(?:#([\w-]+))?(?:\.([\w-]+))?(?:\[([\w-]+)(?:="?([\w-]+)"?)?\])?$/.exec(s);if(!m)throw Error('selector '+s);return(!m[1]||el.tag===m[1].toLowerCase())&&(!m[2]||el.id===m[2])&&(!m[3]||el.classList.contains(m[3]))&&(!m[4]||(el.hasAttribute(m[4])&&(m[5]===undefined||el.getAttribute(m[4])===m[5])));}
 class El{
  constructor(tag,attrs={},t=''){this.tag=tag;this.attrs={...attrs};this.children=[];this._text=t;this.parent=null;this.events={};this.scrollHeight=100;this.scrollTop=0;this.clientHeight=100;this._value=attrs.value;this.hidden='hidden'in attrs;this.disabled='disabled'in attrs;this.open='open'in attrs;this.inert=false;this.dataset=new Proxy({}, {get:(_,k)=>this.attrs['data-'+toAttr(k)],set:(_,k,v)=>(this.attrs['data-'+toAttr(k)]=String(v),true)});this.classList={contains:(x)=>this.className.split(/\s+/).includes(x),toggle:(x,force)=>{const a=new Set(this.className.split(/\s+/).filter(Boolean));const yes=force??!a.has(x);if(yes)a.add(x);else a.delete(x);this.className=[...a].join(' ');return yes}};}
  get id(){return this.attrs.id||''} set id(v){this.attrs.id=v} get className(){return this.attrs.class||''}set className(v){this.attrs.class=v}get textContent(){return this._text+this.children.map(x=>x.textContent).join('')}set textContent(v){this.replaceChildren();this._text=String(v)}
  setAttribute(k,v){this.attrs[k]=String(v)} getAttribute(k){return this.attrs[k]??null} hasAttribute(k){return k in this.attrs}removeAttribute(k){delete this.attrs[k]}
  get value(){if(this.tag==='select'){const opts=this.options;return opts.some(o=>o.value===this._value)?this._value:(opts.find(o=>!o.disabled)?.value??'')}if(this.tag==='option')return this._value??this.textContent;return this._value??''}set value(v){this._value=String(v)}
  get options(){return this.children.filter(c=>c.tag==='option')}get selectedOptions(){return this.options.filter(o=>o.value===this.value).slice(0,1)}
  append(...xs){for(const x of xs){x.parent=this;this.children.push(x)}}replaceChildren(...xs){this.children.forEach(c=>c.parent=null);this.children=[];this._text='';if(this.tag==='select')this._value=undefined;this.append(...xs)}
  insertBefore(x,b){x.parent=this;let i=this.children.indexOf(b);if(i<0)throw Error('insert');this.children.splice(i,0,x)}replaceWith(x){if(!this.parent)throw Error('no parent');const i=this.parent.children.indexOf(this);this.parent.children[i]=x;x.parent=this.parent;this.parent=null}
  querySelectorAll(s){const acc=[];for(const c of this.children){if(matches(c,s))acc.push(c);acc.push(...c.querySelectorAll(s))}return acc}querySelector(s){return this.querySelectorAll(s)[0]??null}closest(s){for(let n=this;n;n=n.parent){if(matches(n,s))return n}return null}contains(n){while(n){if(n===this)return true;n=n.parent}return false}
  addEventListener(n,cb){(this.events[n]??=[]).push(cb)}async dispatch(n,props={}){const e={key:'',preventDefault(){},...props};if(typeof this['on'+n]==='function')await this['on'+n](e);for(const fn of this.events[n]??[])await fn(e)}
  focus(){doc.activeElement=this}checkValidity(){const n=Number(this.value);if(this.attrs.type==='number'&&this.value!=='')return Number.isFinite(n)&&(!('min'in this.attrs)||n>=Number(this.attrs.min))&&(!('max'in this.attrs)||n<=Number(this.attrs.max));return true}reportValidity(){return this.checkValidity()}
  requestSubmit(){return this.dispatch('submit')}
 }
 function build(n){const e=new El(n.tag,n.attrs,n.text);e.append(...n.children.map(build));return e}
 const root=build(html);doc={body:root.querySelector('body'),activeElement:null,createElement:t=>new El(t),createTextNode:t=>new El('#text',{},t),getElementById:id=>root.querySelector('#'+id),addEventListener:(...args)=>root.addEventListener(...args)};doc.activeElement=doc.body;
 const $=id=>{const e=doc.getElementById(id);if(!e)throw Error('missing '+id);return e};
 const model={path:'C:/GGUF/good.gguf',name:'Fixture 3B',bytes:2147483648,file_type:15,native_context:8192,metadata_status:'inspected',declared_license:'MIT',block_count:28,architecture:'fixture'},bad={...model,path:'C:/GGUF/bad.gguf',name:'Fixture 4K',native_context:4096};
 const response='## Respuesta de prueba\n\n**Texto**\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n\n```js\nconst foo = 1;\n```';
 const backend={Channel:class{},invoke:async(command,args={})=>{calls.push(command);switch(command){
 case 'memory_backup_create':return backupName;
 case 'memory_backup_list':return [{name:backupName,modified_epoch:1}];
 case 'memory_backup_preview':return {sha256:'a'.repeat(64),notes:[backupNote],existing:0,conflicts:0,forgotten:0,duplicates:0};
 case 'memory_backup_restore':assert.deepEqual(Array.from(args.ids),[backupNote.id]);assert.equal(args.name,backupName);assert.equal(args.expectedSha256,'a'.repeat(64));personal.notes.push(backupNote);return structuredClone(personal);
 case 'memory_get':if(memoryGetFailure)throw Error('Memoria no disponible');return structuredClone(personal);
 case 'memory_save':{const note={id:args.id,text:args.text,...(args.relevantOnly?{relevant_only:true}:{}),...(args.category&&args.category!=="general"?{category:args.category}:{}),...(args.importance&&args.importance!==3?{importance:args.importance}:{}),...(args.source==="suggested"?{source:args.source}:{})};const i=personal.notes.findIndex(n=>n.id===args.id);if(i>=0)personal.notes[i]=note;else personal.notes.push(note);return structuredClone(personal);}
 case 'memory_delete':personal.notes=personal.notes.filter(n=>n.id!==args.id);return structuredClone(personal);
 case 'memory_clear':personal.notes=[];personal.enabled=false;delete personal.suggestions;return structuredClone(personal);
 case 'memory_set_enabled':personal.enabled=args.enabled;return structuredClone(personal);
 case 'memory_suggestion_allowed':return true;
 case 'memory_set_suggestions':personal.suggestions=args.enabled;return structuredClone(personal);
 case 'memory_set_intelligent':personal.intelligent=args.enabled;if(!args.enabled)personal.candidates=[];return structuredClone(personal);
 case 'memory_extract':personal.candidates=[...(personal.candidates||[]),{id:randomUUID(),text:args.userText,evidence:args.userText,category:"preferencia",importance:4,confidence:5},{id:randomUUID(),text:"Otra propuesta revisable",evidence:args.userText,category:"general",importance:3,confidence:4}];return {candidates:structuredClone(personal.candidates),stats:{accepted:2,fallback:false}};
 case 'memory_candidate_approve':{const i=(personal.candidates||[]).findIndex(x=>x.id===args.candidate);if(i<0)throw Error("stale candidate");const note={id:args.target||randomUUID(),text:args.text,category:args.category,importance:args.importance,relevant_only:args.relevantOnly,source:"suggested"};if(args.target){const at=personal.notes.findIndex(n=>n.id===args.target&&n.text===args.expected);if(at<0)throw Error("stale target");personal.notes[at]=note;}else personal.notes.push(note);personal.candidates.splice(i,1);return structuredClone(personal);}
 case 'memory_candidate_dismiss':personal.candidates=personal.candidates.filter(p=>p.id!==args.id);return structuredClone(personal);
 case 'memory_review_neighbors':return structuredClone(personal.notes.filter(n=>n.id!==args.excludeId));
 case 'memory_restore_revision':return structuredClone(personal);
 case 'memory_review':return {action:"contradict",reason:"Revisar preferencia"};
 case 'memory_revise':{const n=personal.notes.find(n=>n.id===args.id);if(n.text!==args.expected)throw Error("stale");n.text=args.text;return structuredClone(personal);}
 case 'memory_revisions':return [];
 case 'memory_delete_revision':return structuredClone(personal);
 case 'memory_semantic_status':return null;
 case 'memory_semantic_start':throw Error("Encoder no supera aceptación");
 case 'memory_semantic_stop':return structuredClone(personal);
 case 'memory_formal_assess':{
  if(!personal.enabled)return {status:'DISABLED',epistemic:null,support_ids:[],refute_ids:[]};
  const support_ids=personal.notes.filter(n=>n.text===args.hypothesis).map(n=>n.id);
  return {status:'EVALUATED',epistemic:support_ids.length?'SUPPORTED':'UNKNOWN',support_ids,refute_ids:[]};
 }
 case 'memory_lookup_typed':{
  if(!personal.enabled)return {status:'disabled',notes:[]};
  if(args.query!=='¿En qué colonia vivo?')return {status:'unsupported',notes:[]};
  const notes=personal.notes.filter(n=>n.text.startsWith('Vivo en la colonia '));
  return {status:notes.length===1?'evidence':notes.length?'conflict':'no_structured_evidence',notes:notes.length===1?structuredClone(notes):[]};
 }
 case 'memory_search':return structuredClone(personal.notes.filter(n=>n.text.toLowerCase().includes(args.query.toLowerCase())&&(!args.category||(n.category||'general')===args.category)));
 case 'memory_similar':return personal.notes.filter(n=>n.id!==args.excludeId&&n.text.includes('Rust')).map(note=>({note,similarity:0.8}));
 case 'memory_merge':{const keep=personal.notes.find(n=>n.id===args.keepId);keep.text=args.text;personal.notes=personal.notes.filter(n=>n.id!==args.removeId);return structuredClone(personal);}
 case 'memory_recent_usage':return [];
 case 'physical_memory':return {physical_available_bytes:8*2**30,physical_total_bytes:16*2**30,commit_available_bytes:12*2**30,logical_cpus:8};
 case 'search_chats':if(++historyCount===failHistoryAt)throw Error('Historial no disponible');return [...db.values()].filter(c=>c.title.toLowerCase().includes(args.query.toLowerCase())).slice(args.offset,args.offset+50).map(({id,title})=>({id,title}));
 case 'estimate_hybrid_memory':return {host_estimate_bytes:3*2**30,gpu_estimate_bytes:2**30,available_vram_bytes:3*2**30,fits_estimate:true,suggested_gpu_layers:19,suggested_gpu_estimate_bytes:2*2**30,suggestion_reserve_bytes:256*2**20};
 case 'rank_sources':return nextScan==='invalidRank'?[1,1]:[1,0];
 case 'scan_models':if(nextScan==='rank'||nextScan==='invalidRank')return [model,...['Qwen3-Embedding-0.6B-Q8_0.gguf','qwen3-reranker-0.6b-q8_0.gguf'].map(name=>({...bad,name,path:name}))];if(nextScan==='missing')throw Error('Carpeta no encontrada');return nextScan==='empty'?[]:nextScan==='split'?[model,{...bad,native_context:8192,metadata_status:'GGUF dividido'}]:[model,bad];
 case 'load_model':if(nextLoad==='held'){
  args.onProgress.onmessage({operation_id:args.operationId,stage:'validating_model',bytes_read:null,bytes_total:null});
  args.onProgress.onmessage({operation_id:args.operationId,stage:'hashing_model',bytes_read:50,bytes_total:100});
  await new Promise(res=>pending=res);
 }if(nextLoad==='oom')throw Error('Memoria insuficiente');recent=true;return activeModel={model:model.name,context:8192,profile:'CPU',sha256:'fixture',declared_license:'MIT',catalog_persisted:true};
 case 'catalog_models':return recent?[{id:'fixture-recent',model,folder:'C:/GGUF',sha256:'fixture',last_result:'ready'}]:[];
 case 'current_model':return activeModel;case 'unload':activeModel=null;if(nextUnload==='failed')throw Error('Fallo al cerrar');return;
 case 'save_chat':if(++saveCount===failSaveAt)throw Error('Disco no disponible');if(saveCount===holdSaveAt)await new Promise(res=>persistWait=res);db.set(args.chat.id,structuredClone(args.chat));if(saveCount===lostAckAt)throw Error('Confirmación IPC perdida');return;
 case 'get_chat':{
  if(!db.has(args.id))throw Error('No se encontró');
  const result=structuredClone(db.get(args.id));
  if(saveCount===lostAckAt&&readbackMode==='unavailable')throw Error('Lectura no disponible');
  if(saveCount===lostAckAt&&readbackMode==='different')result.messages.at(-1).content+=' alterado';
  if(saveCount===lostAckAt&&readbackMode==='wrong-id')result.id=randomUUID();
  if(saveCount===lostAckAt&&readbackMode==='prefix')result.messages.pop();
  if(saveCount===lostAckAt&&readbackMode==='wrong-title')result.title+=' alterado';
  return result;
 }
 case 'chat': {const ch=args.onEvent;ch.onmessage({kind:'budget',data:{prompt_tokens:12,output_limit:nextChat==='wrong_budget'?args.maxTokens+1:args.maxTokens}});ch.onmessage({kind:'token',data:nextChat==='cancel'?'Texto parcial':response});if(nextChat==='cancel')return new Promise((_,rej)=>pending=rej);if(nextChat==='cancel_late')await new Promise(res=>pending=res);ch.onmessage({kind:'metrics',data:{ttft_ms:12,completion_tokens:24,tokens_per_second:3.2,decode_tokens_per_second:null,elapsed_ms:7500}});ch.onmessage({kind:'done',data:{finish_reason:nextChat==='length'?'length':'stop'}});return {};}
 case 'cancel':if(nextChat==='cancel_late')return new Promise(res=>cancelAck=res);if(pending){pending(Error('Cancelado'));pending=null;return true}return false;
 case 'rename_chat':db.get(args.id).title=args.title;return;case 'delete_chat':db.delete(args.id);return;
 case 'export_chat_json':return JSON.stringify(db.get(args.id));case 'import_chat_json':{const d=JSON.parse(args.raw);d.id=randomUUID();db.set(d.id,d);return structuredClone(d)};
 case 'backup_history':return 'fixture-backup.json';case 'list_backups':return ['fixture-backup.json'];case 'import_backup':return 1;default:throw Error('unexpected '+command)
 }}};
 const mq={matches:narrow,addEventListener(){}};const globals={console,document:doc,matchMedia:()=>mq,window:{matchMedia:()=>mq,__TAURI__:{core:backend,webview:{getCurrentWebview:()=>({setZoom:async v=>{zoom=v}})}}},localStorage:{getItem:k=>storage.get(k)??null,setItem:(k,v)=>storage.set(k,v)},crypto:{randomUUID,subtle:require("node:crypto").webcrypto.subtle},structuredClone,TextEncoder,TextDecoder,confirm:()=>confirms.length?confirms.shift():true,prompt:()=>promptText,navigator:{clipboard:{writeText:async t=>clipboard=t}},setTimeout,clearTimeout,requestAnimationFrame:fn=>{const id=++fid;frames.set(id,fn);return id},cancelAnimationFrame:id=>frames.delete(id)};
 vm.createContext(globals);for(const file of ['conversation.js','renderer.js','stream.js','research.js','app.js'])vm.runInContext(fs.readFileSync(path.join(dir,file),'utf8'),globals,{filename:file});
 const tick=()=>new Promise(r=>setTimeout(r,0));const wait=async(f)=>{for(let i=0;i<100;i++){if(f())return;await tick()}throw Error('state timeout: '+$('status').textContent)};
 const click=async(id)=>{const e=typeof id==='string'?$(id):id;if(e.disabled||e.hidden)throw Error('disabled/hidden '+e.id);await e.dispatch('click');await tick()};const change=async(id,v,event='change')=>{$(id).value=v;await $(id).dispatch(event);await tick()};
 const env={$,root,doc,db,calls,tick,wait,click,change,response,get clipboard(){return clipboard},get zoom(){return zoom},setScan:v=>nextScan=v,setLoad:v=>nextLoad=v,setChat:v=>nextChat=v,setUnload:v=>nextUnload=v,failHistory:n=>failHistoryAt=historyCount+n,holdSave:n=>holdSaveAt=saveCount+n,releaseChat:()=>{pending();pending=null},releaseCancel:()=>{cancelAck(true);cancelAck=null},releaseSave:()=>{persistWait();persistWait=null},failSave:n=>failSaveAt=saveCount+n,clearFailure:()=>failSaveAt=null,loseSaveAck:(n,mode=null)=>{lostAckAt=saveCount+n;readbackMode=mode},confirm:v=>confirms.push(v),setPrompt:v=>promptText=v,failMemoryGet:v=>memoryGetFailure=v,runFrames:()=>{for(const [id,fn] of frames){frames.delete(id);fn()}},get state(){return vm.runInContext('({current,ready,busy,phase,pendingSave})',globals)},get saved(){return [...db.values()]}};
 env.prepare=async()=>{await tick();if($('settings').hidden)await click('toggle');await change('folder','C:/GGUF','input');await click('scan');await change('models',model.path);await click('load');await wait(()=>!!env.state.ready&&!env.state.busy)};
 env.send=async(text,terminal=true)=>{await change('prompt',text,'input');const p=$('form').dispatch('submit');if(terminal){await p;await wait(()=>!env.state.busy)}return p};return env;
}
const has=(e,s)=>assert.ok(e.$('status').textContent.includes(s),e.$('status').textContent);
const setup=async()=>{const e=environment();await e.prepare();return e};
test('first open / no model / no fake readiness',async()=>{const e=environment();await e.tick();assert.ok(e.$('send').disabled);assert.ok(e.$('settings').hidden);assert.equal(e.$('engineState').textContent,'Motor local');assert.ok(e.$('timeline').querySelector('.welcome-action'));assert.equal(e.doc.activeElement,e.doc.body)});
test('first-run model action and keyboard focus',async()=>{const e=environment();await e.tick();await e.click(e.$('timeline').querySelector('.welcome-action'));assert.equal(e.$('settings').hidden,false);assert.equal(e.doc.activeElement,e.$('folder'))});
test('empty and missing folder / recovery',async()=>{const e=environment();await e.tick();await e.click('toggle');await e.change('folder','C:/GGUF','input');e.setScan('empty');await e.click('scan');has(e,'No se encontraron');assert.ok(e.$('load').disabled);e.setScan('missing');await e.click('scan');has(e,'Revisa la ruta');e.setScan('normal');await e.click('scan');assert.equal(e.$('models').options.length,2)});
test('incompatible 4k rejected / metadata real fixture',async()=>{const e=environment();await e.tick();await e.click('toggle');await e.change('folder','C:/GGUF','input');await e.click('scan');assert.ok(e.$('models').options[1].disabled);assert.equal(e.$('factQuant').textContent,'Q4_K_M');assert.equal(e.$('factSize').textContent,'2.00 GiB');await e.change('context','16384');assert.ok(e.$('load').disabled);assert.ok(e.$('modelValidation').textContent.includes('supera'))});
test('OOM load recoverable and no simulated ready state',async()=>{const e=environment();await e.tick();await e.click('toggle');await e.change('folder','C:/GGUF','input');await e.click('scan');e.setLoad('oom');await e.click('load');assert.equal(e.state.ready,null);has(e,'Memoria insuficiente');assert.ok(e.$('send').disabled);e.setLoad('normal');await e.click('load');assert.ok(e.state.ready)});
test('ready suggestions preserve draft; no auto send',async()=>{const e=await setup();const s=e.$('timeline').querySelector('.suggestions').children[0];await e.click(s);assert.ok(e.$('prompt').value.startsWith('Ayúdame'));await e.change('prompt','Mi borrador','input');await e.click(s);assert.equal(e.$('prompt').value,'Mi borrador');assert.equal(e.saved.length,0)});
test('real front-end stream protocol / Markdown / save / budget',async()=>{const e=await setup();await e.send('Pregunta de prueba');has(e,'Respuesta guardada');assert.equal(e.saved[0].messages.length,2);assert.equal(e.saved[0].messages[1].content,e.response);assert.equal(e.$('timeline').querySelectorAll('table').length,1);assert.equal(e.$('timeline').querySelectorAll('.code-block').length,1);assert.ok(e.$('budget').textContent.includes('12 entrada'))});
test('multi-turn and title stable',async()=>{const e=await setup();await e.send('Primera');const id=e.saved[0].id;await e.send('Segunda');assert.equal(e.db.get(id).messages.length,4);assert.equal(e.$('conversationTitle').textContent,'Primera')});
test('actual cancel request / partial marked / retry',async()=>{const e=await setup();e.setChat('cancel');await e.change('prompt','Cancelar','input');e.$('form').dispatch('submit');await e.wait(()=>e.state.phase==='generating');assert.equal(e.$('stop').hidden,false);await e.click('stop');await e.wait(()=>!e.state.busy);assert.equal(e.saved[0].messages.length,1);assert.ok(e.$('timeline').textContent.includes('respuesta parcial'));e.setChat('normal');await e.click('retry');await e.wait(()=>!e.state.busy);assert.equal(e.saved[0].messages.length,2)});
test('terminal length reported without pretending completion',async()=>{const e=await setup();e.setChat('length');await e.send('Límite');has(e,'límite de salida alcanzado')});
test('branch non-destructive and edited turn',async()=>{const e=await setup();await e.send('Original');const original=structuredClone(e.saved[0]);e.setPrompt('Editada');await e.click('editTurn');assert.equal(e.saved.length,2);assert.deepEqual(e.db.get(original.id),original);assert.equal(e.state.current.messages.at(-1).content,'Editada');assert.ok(!e.$('retry').hidden)});
test('duplicate, rename and history search',async()=>{const e=await setup();await e.send('Original');await e.click('forkChat');assert.equal(e.saved.length,2);e.setPrompt('Renombrada');await e.click('renameChat');assert.equal(e.state.current.title,'Renombrada');await e.change('historySearch','Renombrada','input');await new Promise(r=>setTimeout(r,250));assert.equal(e.$('history').querySelectorAll('button[data-chat-id]').length,1)});
test('JSON export and import as separate copy',async()=>{const e=await setup();await e.send('Export');await e.click('exportJson');const original=JSON.parse(e.clipboard);await e.click('showImportJson');await e.change('jsonInput',JSON.stringify(original),'input');await e.click('importJson');assert.equal(e.saved.length,2);assert.notEqual(e.state.current.id,original.id)});
test('draft protected by declined conversation switch',async()=>{const e=await setup();await e.send('Original');await e.change('prompt','Borrador importante','input');e.confirm(false);await e.click('new');assert.equal(e.$('prompt').value,'Borrador importante');assert.equal(e.state.current.title,'Original')});
test('failed final save locks navigation; retry persists',async()=>{const e=await setup();e.failSave(2);await e.send('Guardar');assert.equal(e.state.pendingSave,true);assert.equal(e.$('new').disabled,true);assert.equal(e.saved[0].messages.length,1);e.clearFailure();await e.click('saveAgain');assert.equal(e.saved[0].messages.length,2);assert.equal(e.state.pendingSave,false)});
test('failed INITIAL user save must prevent unconfirmed data loss',async()=>{const e=await setup();e.failSave(1);await e.send('Datos no guardados');assert.equal(e.saved.length,0);assert.ok(e.state.pendingSave||e.$('new').disabled||e.$('prompt').value==='Datos no guardados','El turno no persistido queda en memoria sin bloqueo ni borrador: Nueva conversación permite descartarlo')});
test('initial save retry persists user only then explicitly retries inference',async()=>{const e=await setup();e.failSave(1);await e.send('Mensaje crítico');assert.equal(e.state.pendingSave,true);assert.equal(e.calls.filter(c=>c==='chat').length,0);e.clearFailure();await e.click('saveAgain');assert.equal(e.saved[0].messages.length,1);assert.equal(e.calls.filter(c=>c==='chat').length,0);has(e,'Pulsa Reintentar turno');await e.click('retry');await e.wait(()=>!e.state.busy);assert.equal(e.saved[0].messages.length,2)});
test('initial save recovery keeps existing draft and only starts new chat on consent',async()=>{const e=await setup();await e.send('Anterior guardada');const old=structuredClone(e.saved[0]);e.failSave(1);await e.send('Mensaje pendiente');await e.change('prompt','Otro borrador','input');await e.click('discardSave');assert.equal(e.$('prompt').value,'Otro borrador');assert.ok(e.state.pendingSave);await e.change('prompt','','input');e.confirm(false);await e.click('discardSave');assert.ok(e.state.pendingSave);await e.click('discardSave');assert.equal(e.$('prompt').value,'Mensaje pendiente');assert.equal(e.state.current.messages.length,0);assert.notEqual(e.state.current.id,old.id);assert.deepEqual(e.db.get(old.id),old);assert.equal(e.state.pendingSave,false)});
test('lost initial write acknowledgement: exact readback permits one generation',async()=>{
 const e=await setup();e.loseSaveAck(1);await e.send('Entrada con acuse perdido');
 assert.equal(e.state.pendingSave,false);assert.equal(e.saved.length,1);
 assert.equal(e.saved[0].messages.length,2);
 assert.equal(e.calls.filter(c=>c==='chat').length,1);
 assert.equal(e.calls.filter(c=>c==='save_chat').length,2);
 assert.equal(e.calls.filter(c=>c==='get_chat').length,1);
});
test('lost final acknowledgement: exact readback confirms complete response without another write',async()=>{
 const e=await setup();e.loseSaveAck(2);await e.send('Respuesta con acuse perdido');
 assert.equal(e.state.pendingSave,false);assert.equal(e.saved[0].messages.length,2);
 assert.equal(e.saved[0].messages[1].content,e.response);
 assert.equal(e.calls.filter(c=>c==='save_chat').length,2);
 assert.equal(e.calls.filter(c=>c==='chat').length,1);
 has(e,'Respuesta guardada');has(e,'lectura local');
});
for(const mode of ['unavailable','different','wrong-id','prefix','wrong-title']){
 test('lost initial acknowledgement: '+mode+' readback does not authorize generation',async()=>{
  const e=await setup();e.loseSaveAck(1,mode);await e.send('No confirmar sin evidencia');
  assert.equal(e.state.pendingSave,true);assert.equal(e.calls.filter(c=>c==='chat').length,0);
  assert.equal(e.calls.filter(c=>c==='get_chat').length,1);
  assert.equal(e.saved[0].messages.length,1);
 });
}
test('unavailable readback after complete write retains pending state, explicit retry is idempotent',async()=>{
 const e=await setup();e.loseSaveAck(2,'unavailable');await e.send('Conservar sin duplicar');
 assert.equal(e.state.pendingSave,true);assert.equal(e.saved[0].messages.length,2);
 await e.click('saveAgain');assert.equal(e.state.pendingSave,false);
 assert.equal(e.saved[0].messages.length,2);assert.equal(e.calls.filter(c=>c==='chat').length,1);
});
test('recovered final save formats Markdown',async()=>{const e=await setup();e.failSave(2);await e.send('Guardar');e.clearFailure();await e.click('saveAgain');assert.equal(e.$('timeline').querySelectorAll('table').length,1,'La respuesta persiste pero sigue sin render Markdown')});
test('zoom, theme and preference reload simulated API',async()=>{const e=await setup();await e.click('toggle');await e.change('zoom','2');assert.equal(e.zoom,2);await e.click('theme');assert.ok(e.doc.body.classList.contains('light'));await e.click('saveProfile');has(e,'Preferencias locales guardadas')});
test('unload removes ready state / composer disabled',async()=>{const e=await setup();await e.click('toggle');await e.click('unload');assert.equal(e.state.ready,null);assert.ok(e.$('send').disabled);has(e,'Motor descargado')});
test('restart preserves saved history (in-memory backend fixture)',async()=>{const e=await setup();await e.send('Persistida');const other=environment({db:e.db});await other.tick();assert.equal(other.$('history').querySelectorAll('button[data-chat-id]').length,1);await other.click(other.$('history').querySelector('button[data-chat-id]'));assert.equal(other.state.current.messages.length,2);assert.equal(other.state.ready,null)});
test('narrow navigation opens as inert workspace and Escape restores focus',async()=>{const e=environment({narrow:true});await e.tick();assert.ok(e.$('sidebar').hidden);await e.click('sidebarToggle');assert.equal(e.$('main').inert,true);assert.equal(e.doc.activeElement,e.$('new'));await e.$('sidebar').dispatch('keydown',{key:'Escape'});assert.equal(e.$('main').inert,false);assert.ok(e.$('sidebar').hidden);assert.equal(e.doc.activeElement,e.$('sidebarToggle'))});
test('copy assistant raw Markdown and individual code',async()=>{const e=await setup();await e.send('Copiar');const assistant=e.$('timeline').querySelector('.assistant');await e.click(assistant.querySelector('.message-actions').querySelector('button'));assert.equal(e.clipboard,e.response);await e.click(assistant.querySelector('.code-block').querySelector('button'));assert.equal(e.clipboard,'const foo = 1;')});
test('stream does not request scroll to end while reading previous content',async()=>{const e=await setup();e.setChat('cancel');await e.change('prompt','Lectura','input');e.$('form').dispatch('submit');await e.wait(()=>e.state.phase==='generating');const timeline=e.$('timeline');timeline.scrollHeight=1000;timeline.clientHeight=200;timeline.scrollTop=120;e.runFrames();assert.equal(timeline.scrollTop,120);assert.equal(e.$('jumpLatest').hidden,false);await e.click('stop');await e.wait(()=>!e.state.busy)});
test('model admission and conservative GPU layer request',async()=>{const e=environment();await e.tick();await e.click('toggle');await e.change('folder','C:/GGUF','input');await e.click('scan');await e.change('gpu','gpu');assert.equal(e.$('layers').value,'1');await e.change('layers','99','input');assert.ok(e.$('load').disabled);assert.ok(e.$('modelValidation').textContent.includes('capas'));await e.change('layers','4','input');assert.equal(e.$('load').disabled,false)});
test('backup controls preserve original and require confirmation for copies',async()=>{const e=await setup();await e.send('Original');const old=structuredClone(e.saved[0]);await e.click('backup');has(e,'Copia local verificada');await e.click('restoreHistory');assert.equal(e.$('restorePanel').hidden,false);e.confirm(false);await e.click('importBackup');assert.ok(!e.calls.includes('import_backup'));e.confirm(true);await e.click('importBackup');has(e,'recuperadas como copias');assert.deepEqual(e.db.get(old.id),old)});
test('native-like clear dispatches change and synchronizes send state',async()=>{const e=await setup();await e.click(e.$('timeline').querySelector('.suggestions').children[0]);assert.equal(e.$('send').disabled,false);await e.change('prompt','','change');assert.ok(e.$('send').disabled);await e.change('prompt','Otro mensaje','input');assert.equal(e.$('send').disabled,false);await e.change('prompt','','blur');assert.ok(e.$('send').disabled)});
test('recent ready reference auto-discovered without typing a directory or loading automatically',async()=>{const e=environment({recent:true});await e.tick();await e.click('toggle');await e.wait(()=>!e.$('recentRefresh').disabled);assert.equal(e.$('recentGroup').open,true);assert.equal(e.$('recentModels').value,'fixture-recent');assert.equal(e.$('folder').value,'');assert.equal(e.$('recentOpen').disabled,false);await e.click('recentOpen');assert.equal(e.$('folder').value,'C:/GGUF');assert.equal(e.$('load').disabled,false);assert.ok(!e.calls.includes('load_model'));assert.ok(e.$('unload').hidden)});
test('edit any earlier user message using contextual control without destroying later original turns',async()=>{const e=await setup();await e.send('Primera');await e.send('Segunda');const original=structuredClone(e.saved[0]);e.setPrompt('Primera editada');await e.click(e.$('timeline').querySelector('button[data-turn-action="edit"]'));assert.equal(e.state.current.messages.length,1);assert.equal(e.state.current.messages[0].content,'Primera editada');assert.deepEqual(e.db.get(original.id),original);assert.ok(!e.$('retry').hidden)});
test('direct contextual response variant generates on a separate branch and preserves original multiturn',async()=>{const e=await setup();await e.send('Primera');await e.send('Segunda');const original=structuredClone(e.saved[0]);await e.click(e.$('timeline').querySelector('button[data-turn-action="regenerate"]'));await e.wait(()=>!e.state.busy&&e.state.current.id!==original.id);assert.equal(e.state.current.messages.length,2);assert.equal(e.state.current.messages[0].content,'Primera');assert.equal(e.state.current.messages[1].role,'assistant');assert.deepEqual(e.db.get(original.id),original)});
test('composer reconciles committed and blurred draft edits without sending',async()=>{const e=await setup();await e.change('prompt','Borrador','input');assert.equal(e.$('send').disabled,false);await e.change('prompt','','change');assert.equal(e.$('send').disabled,true);await e.change('prompt','Otro borrador','input');assert.equal(e.$('send').disabled,false);await e.change('prompt','','blur');assert.equal(e.$('send').disabled,true);assert.equal(e.saved.length,0)});

test('a valid saved branch still generates when only the history list refresh fails',async()=>{
 const e=await setup();await e.send('Original');const original=structuredClone(e.saved[0]);e.failHistory(1);
 await e.click(e.$('timeline').querySelector('button[data-turn-action="regenerate"]'));
 await e.wait(()=>!e.state.busy);
 assert.equal(e.state.current.messages.length,2);assert.deepEqual(e.db.get(original.id),original);
});
test('final save is confirmed independently of a failed history refresh',async()=>{
 const e=await setup();e.failHistory(2);await e.send('Guardar');assert.equal(e.saved[0].messages.length,2);assert.equal(e.state.pendingSave,false);has(e,'Respuesta guardada');has(e,'no se actualizó la lista');
});
test('failed native unload reconciles actual model even when stop returns error',async()=>{
 const e=await setup();await e.click('toggle');e.setUnload('failed');await e.click('unload');assert.equal(e.state.ready,null);assert.ok(e.$('send').disabled);assert.ok(e.calls.includes('current_model'));
});
test('budget inconsistent with requested token limit never saves assistant reply',async()=>{
 const e=await setup();e.setChat('wrong_budget');await e.send('Presupuesto');assert.equal(e.saved[0].messages.length,1);has(e,'Turno incompleto');has(e,'Presupuesto incoherente');
});

test('discarding an unconfirmed answer restores the authoritative record even if history refresh fails',async()=>{
 const e=await setup();e.failSave(2);await e.send('Guardar');e.failHistory(1);
 await e.click('discardSave');assert.equal(e.state.current.messages.length,1);assert.equal(e.state.pendingSave,false);
 assert.equal(e.$('timeline').querySelectorAll('.assistant').length,0);has(e,'última versión guardada');has(e,'no se actualizó la lista');
});
test('a stale cancellation acknowledgment cannot overwrite final persistence; duplicate clicks are suppressed',async()=>{
 const e=await setup();e.setChat('cancel_late');e.holdSave(2);await e.change('prompt','Cancelar tarde','input');
 e.$('form').dispatch('submit');await e.wait(()=>e.state.phase==='generating');
 const click=e.$('stop').dispatch('click');await e.tick();assert.ok(e.$('stop').disabled);
 await e.$('stop').dispatch('click');assert.equal(e.calls.filter(c=>c==='cancel').length,1);
 e.releaseChat();await e.wait(()=>e.state.phase==='saving');e.releaseCancel();await click;
 has(e,'Guardando respuesta');e.releaseSave();await e.wait(()=>!e.state.busy);has(e,'Respuesta guardada');
});

test('GPU fit suggestion is informational, bounded to current profile and never loads automatically',async()=>{
 const e=environment();await e.tick();await e.click('toggle');
 await e.change('folder','C:/GGUF','input');await e.click('scan');await e.change('gpu','gpu');
 await e.click('estimateMemory');
 assert.ok(e.$('estimateResult').textContent.includes('19 capas'));
 assert.equal(e.$('layers').value,'1');
 assert.ok(!e.calls.includes('load_model'));
 assert.equal(e.$('applyGpuSuggestion').disabled,false);
 await e.change('layers','2','input');
 assert.ok(e.$('applyGpuSuggestion').disabled);
 assert.ok(!e.$('estimateResult').textContent.includes('19 capas'));
 await e.click('estimateMemory');
 await e.click('applyGpuSuggestion');
 assert.equal(e.$('layers').value,'19');
 assert.ok(e.$('applyGpuSuggestion').disabled);
 assert.ok(!e.calls.includes('load_model'));
 assert.ok(e.$('estimateResult').textContent.includes('la carga aún no se ha iniciado'));
 await e.change('context','16384');
 assert.ok(e.$('applyGpuSuggestion').disabled);
});

test('unadmitted split GGUF stays disabled despite declared 8K',async()=>{
 const e=environment();await e.tick();await e.click('toggle');await e.change('folder','C:/GGUF','input');
 e.setScan('split');await e.click('scan');const opt=e.$('models').options[1];assert.ok(opt.disabled);assert.match(opt.textContent,/GGUF dividido/);
 await e.change('models',opt.value);assert.ok(e.$('load').disabled);assert.ok(e.$('estimateMemory').disabled);
});
test('real load progress cannot enable send before successful IPC',async()=>{
 const e=environment();await e.tick();await e.click('toggle');await e.change('folder','C:/GGUF','input');
 await e.click('scan');e.setLoad('held');const running=e.$('load').dispatch('click');
 await e.wait(()=>e.$('status').textContent.includes('50% del archivo leído'));
 assert.equal(e.state.ready,null);assert.ok(e.$('send').disabled);assert.ok(e.$('load').disabled);
 e.releaseChat();await running;await e.wait(()=>!!e.state.ready&&!e.state.busy);
 assert.match(e.$('status').textContent,/Modelo disponible/);
});

test('quoted Windows folder, Unicode and Enter scan are preserved',async()=>{
 const e=environment();await e.tick();await e.click('toggle');
 await e.change('folder','  "C:/GGUF"  ','input');
 await e.$('folder').dispatch('keydown',{key:'Enter'});await e.wait(()=>!e.state.busy&&e.$('models').options.length===2);
 assert.equal(e.$('folder').value,'C:/GGUF');assert.ok(!e.$('load').disabled);
});
test('catalog filter preserves selection and admission, never loads implicitly',async()=>{
 const e=environment();await e.tick();await e.click('toggle');await e.change('folder','C:/GGUF','input');await e.click('scan');
 const selected=e.$('models').value;assert.ok(selected);assert.equal(e.$('modelSearchGroup').hidden,false);
 await e.change('modelSearch','4K','input');
 assert.equal(e.$('models').value,selected);assert.equal(e.$('modelCount').textContent,'1 de 2 archivo(s) · selección conservada');
 assert.ok(e.$('models').options[1].disabled);assert.equal(e.$('models').options[0].hidden,false);
 await e.change('modelSearch','notfound','input');assert.ok(e.$('models').options[1].hidden);assert.ok(!e.$('models').options[0].hidden);
 assert.equal(e.calls.filter(c=>c==='load_model').length,0);
 await e.change('modelSearch','','change');assert.ok(!e.$('models').options[1].hidden);
 await e.change('folder','C:/GGUF2','input');assert.ok(e.$('modelSearchGroup').hidden);assert.ok(e.$('load').disabled);
});
test('direct settings navigation and Escape restore the actual invoker',async()=>{
 const e=environment();await e.tick();await e.click('quickSettings');
 assert.equal(e.doc.activeElement,e.$('advancedHeading'));assert.equal(e.$('settings').hidden,false);assert.ok(e.$('advancedSettings').open);
 await e.click('goFiles');assert.equal(e.doc.activeElement,e.$('filesHeading'));
 await e.click('goExecution');assert.equal(e.doc.activeElement,e.$('executionHeading'));
 await e.$('settings').dispatch('keydown',{key:'Escape'});
 assert.ok(e.$('settings').hidden);assert.equal(e.doc.activeElement,e.$('quickSettings'));
});
test('context and performance evidence are reset on new conversation',async()=>{
 const e=await setup();assert.ok(e.$('contextMeter').hidden);await e.send('Primera');
 assert.equal(e.$('contextMeter').hidden,false);assert.match(e.$('metrics').textContent,/TTFT/);
 await e.click('new');assert.ok(e.$('contextMeter').hidden);assert.equal(e.$('metrics').textContent,'Métricas pendientes');
 assert.equal(e.$('finishReason').textContent,'');assert.match(e.$('budget').textContent,/Ventana confirmada/);assert.ok(e.state.ready);
});
test('native hashing progress only displayed during active load',async()=>{
 const e=environment();await e.tick();await e.click('toggle');await e.change('folder','C:/GGUF','input');await e.click('scan');
 e.setLoad('held');const p=e.$('load').dispatch('click');await e.wait(()=>e.state.phase==='loading'&&e.$('loadProgress').getAttribute('value')==='50');
 assert.equal(e.$('loadProgress').hidden,false);assert.equal(e.$('send').disabled,true);
 e.releaseChat();await p;await e.wait(()=>!e.state.busy);assert.ok(e.$('loadProgress').hidden);assert.ok(e.state.ready);
});
test('Enter cannot submit while no model or no valid draft; draft survives',async()=>{
 const e=environment();await e.tick();await e.change('prompt','Borrador','input');
 let prevented=false;await e.$('prompt').dispatch('keydown',{key:'Enter',preventDefault(){prevented=true}});
 assert.equal(prevented,false);assert.equal(e.$('prompt').value,'Borrador');assert.equal(e.calls.filter(c=>c==='chat').length,0);
});

test('sources: explicit local selection, preview, insertion, normal persistence and clearing',async()=>{
 const e=await setup(),f=e.$('researchFiles'),raw=new TextEncoder().encode('documento experimental con un identificador raro ZX42');
 f.files=[{name:'prueba.md',size:raw.length,arrayBuffer:async()=>raw.buffer}];
 await f.dispatch('change');
 assert.ok(e.$('researchCount').textContent.includes('1 archivo'));
 await e.change('researchQuery','ZX42','input');await e.click('researchSearch');
 assert.ok(e.$('researchPreview').textContent.includes('ZX42'));assert.ok(e.$('researchInsert').disabled);
 await e.change('prompt','Explica ZX42','input');
 assert.equal(e.$('researchInsert').disabled,false);await e.click('researchInsert');
 const draft=e.$('prompt').value;
 assert.ok(draft.startsWith('Explica ZX42'));assert.ok(draft.includes('prueba.md'));assert.match(draft,/\x22sha256\x22:\x22[a-f0-9]{64}\x22/);assert.equal(e.saved.length,0);
 await e.$('form').dispatch('submit');await e.wait(()=>!e.state.busy);
 assert.equal(e.saved[0].messages[0].content,draft.trim());assert.equal(e.$('researchCount').textContent,'');
 assert.equal(e.$('researchPreview').hidden,true);
});
test('sources: no cross-conversation data or stale async completion',async()=>{
 const e=await setup();await e.send('Primera');
 const f=e.$('researchFiles');let finish;const raw=new TextEncoder().encode('secreto de fixture');
 f.files=[{name:'x.txt',size:raw.length,arrayBuffer:()=>new Promise(resolve=>finish=resolve)}];
 const waiting=f.dispatch('change');await e.wait(()=>!!finish);
 await e.click('new');finish(raw.buffer);await waiting;
 assert.equal(e.$('researchCount').textContent,'');assert.ok(e.$('researchSearch').disabled);
});
test('sampler profile is opt-in and preserves model/context/seed/output',async()=>{
 const e=await setup();await e.click('toggle');await e.change('seed','123');await e.change('max','256');
 await e.change('samplerPreset','precision');assert.notEqual(e.$('temp').value,'0.2');
 const before=e.calls.length;await e.click('applySamplerPreset');
 assert.equal(e.$('temp').value,'0.2');assert.equal(e.$('topP').value,'0.9');
 assert.equal(e.$('seed').value,'123');assert.equal(e.$('max').value,'256');assert.equal(e.$('context').value,'8192');
 assert.equal(e.calls.length,before);
});


test('personal memory CRUD, pause, reopen and independent history',async()=>{
 const personal={enabled:true,notes:[]}, e=environment({personal});await e.tick();await e.click('memoryOpen');
 assert.equal(e.$('memoryView').hidden,false);assert.equal(e.$('timeline').hidden,true);
 await e.change('memoryText','Prefiero Rust y español.','input');await e.click('memorySave');
 assert.equal(personal.notes.length,1);assert.equal(e.$('memoryBadge').textContent,'1');
 assert.equal(e.saved.length,0);assert.ok(e.$('memoryList').textContent.includes('Prefiero Rust'));
 await e.click(e.$('memoryList').querySelectorAll('button')[0]);await e.change('memoryText','Prefiero Python.','input');await e.click('memorySave');
 assert.equal(personal.notes.length,1);assert.equal(personal.notes[0].text,'Prefiero Python.');
 await e.click('memoryToggle');assert.equal(personal.enabled,false);assert.equal(personal.notes.length,1);
 await e.click('memoryBack');assert.equal(e.$('timeline').hidden,false);
 await e.prepare();await e.send('Pregunta');assert.equal(e.saved[0].messages[0].content,'Pregunta');
 await e.click('new');await e.click('memoryOpen');assert.ok(e.$('memoryList').textContent.includes('Prefiero Python'));
 const restarted=environment({personal});await restarted.tick();await restarted.click('memoryOpen');
 assert.ok(restarted.$('memoryList').textContent.includes('Prefiero Python'));
 await restarted.click('memoryToggle');assert.equal(personal.enabled,true);
 restarted.confirm(false);await restarted.click(restarted.$('memoryList').querySelectorAll('button')[1]);assert.equal(personal.notes.length,1);
 await restarted.click(restarted.$('memoryList').querySelectorAll('button')[1]);assert.equal(personal.notes.length,0);
 await restarted.change('memoryText','Otra nota','input');await restarted.click('memorySave');await restarted.click('memoryClear');
 assert.equal(personal.notes.length,0);assert.equal(personal.enabled,false);assert.equal(restarted.$('memoryClear').disabled,true);
});
test('personal memory rejects UTF-8 exceeding note cap before IPC',async()=>{
 const e=environment();await e.tick();await e.click('memoryOpen');
 await e.change('memoryText','é'.repeat(513),'input');assert.ok(e.$('memorySave').disabled);
 assert.equal(e.calls.filter(c=>c==='memory_save').length,0);
});

test('personal memory searches without mutating notes, preserves edit and prevents aggregate overflow',async()=>{
 const personal={enabled:true,notes:[...Array.from({length:511},(_,i)=>({id:randomUUID(),text:String(i).padEnd(1024,'A')})),{id:randomUUID(),text:'Preferencia SQL '+ 'D'.repeat(1008)}]};
 const e=environment({personal});await e.tick();await e.click('memoryOpen');
 await e.change('memorySearch','sql','input');assert.equal(e.$('memoryList').querySelectorAll('article').length,1);
 await e.change('memoryText','1234567890','input');assert.ok(e.$('memorySave').disabled);assert.ok(e.$('memoryNoteHint').textContent.includes('524288'));
 await e.change('memoryText','','input');await e.click(e.$('memoryList').querySelectorAll('button')[0]);
 assert.equal(e.$('memorySave').disabled,false);assert.equal(personal.notes.length,512);
 await e.change('memoryText','SQL local','input');await e.click('memorySave');assert.equal(personal.notes[511].text,'SQL local');
 await e.change('memorySearch','inexistente','input');assert.ok(e.$('memoryList').textContent.includes('Sin coincidencias'));assert.equal(personal.notes.length,512);
});
test('remembering a chat message opens editable memory, never auto-saves or alters history',async()=>{
 const personal={enabled:true,notes:[]},e=environment({personal});await e.prepare();await e.send('Prefiero Python en español');
 const before=structuredClone(e.saved);const button=e.$('timeline').querySelector('button[data-memory-action]');assert.ok(button);await e.click(button);
 assert.equal(e.$('memoryView').hidden,false);assert.equal(e.$('memoryText').value,'Prefiero Python en español');assert.equal(personal.notes.length,0);
 await e.change('memoryScope','relevant');await e.click('memorySave');assert.equal(personal.notes.length,1);assert.equal(personal.notes[0].relevant_only,true);assert.deepEqual(e.saved,before);
});

test('reset generation restores engine defaults without changing model configuration',async()=>{
 const e=environment();await e.tick();await e.click('toggle');
 await e.change('context','16384');await e.change('folder','C:/GGUF','input');
 await e.change('temp','1.3');await e.change('max','256');await e.change('topK','60');await e.change('seed','99');
 await e.click('resetSampler');assert.equal(e.$('context').value,'16384');assert.equal(e.$('folder').value,'C:/GGUF');
 assert.equal(e.$('temp').value,'0.7');assert.equal(e.$('max').value,'1024');assert.equal(e.$('topK').value,'');assert.equal(e.$('seed').value,'');
});

test('memory suggestion is opt-in and approval-only; category and importance are persisted',async()=>{
 const personal={enabled:true,notes:[]},e=environment({personal});await e.tick();await e.click('memoryOpen');await e.click('memorySuggestToggle');assert.equal(personal.suggestions,true);await e.click('memoryBack');await e.prepare();await e.send('Prefiero respuestas en español.');
 assert.equal(personal.notes.length,0);assert.equal(e.$('memorySuggestion').hidden,false);await e.click('memorySuggestionReview');assert.equal(e.$('memoryCategory').value,'preferencia');await e.change('memoryImportance','5');await e.click('memorySave');
 assert.equal(personal.notes.length,1);assert.equal(personal.notes[0].source,'suggested');assert.equal(personal.notes[0].importance,5);assert.equal(personal.notes[0].relevant_only,true);
});

test('FTS ranked search and manual consolidation use actual selected IDs',async()=>{
 const a={id:randomUUID(),text:'Rust programación local',category:'proyecto',importance:4},b={id:randomUUID(),text:'Rust programación avanzada',category:'proyecto'};
 const personal={enabled:true,notes:[a,b]},e=environment({personal});await e.tick();await e.click('memoryOpen');
 await e.change('memorySearch','Rust','input');await e.click('memoryRankSearch');assert.equal(e.calls.at(-1),'memory_search');
 await e.click(e.$('memoryList').querySelectorAll('button')[0]);await e.change('memoryText','Rust programación local avanzada','input');await e.click('memorySimilar');
 assert.ok(e.$('memorySimilarResults').textContent.includes(b.text));await e.click(e.$('memorySimilarResults').querySelector('button'));
 assert.equal(personal.notes.length,1);assert.equal(personal.notes[0].id,a.id);assert.equal(personal.notes[0].text,'Rust programación local avanzada');
});

test('explicit attribute lookup displays only the IPC proof and treats unsupported/conflict as empty',async()=>{
 const city={id:randomUUID(),text:'Vivo en la ciudad de Puerto Claro.',category:'perfil'},neighborhood={id:randomUUID(),text:'Vivo en la colonia Río Claro.',category:'hecho'};
 const personal={enabled:true,notes:[city,neighborhood]},e=environment({personal});await e.tick();await e.click('memoryOpen');
 await e.change('memoryFilter','perfil');await e.change('memorySearch','¿En qué colonia vivo?','input');await e.click('memoryTypedSearch');
 assert.equal(e.calls.at(-1),'memory_lookup_typed');assert.equal(e.$('memoryFilter').value,'');
 assert.ok(e.$('memoryList').textContent.includes(neighborhood.text));assert.ok(!e.$('memoryList').textContent.includes(city.text));
 await e.change('memorySearch','¿Dónde nació mi hermano?','input');await e.click('memoryTypedSearch');
 assert.ok(!e.$('memoryList').textContent.includes(neighborhood.text));assert.equal(personal.notes.length,2);
 personal.notes.push({id:randomUUID(),text:'Vivo en la colonia Lago Azul.'});
 await e.change('memorySearch','¿En qué colonia vivo?','input');await e.click('memoryTypedSearch');
 assert.ok(!e.$('memoryList').textContent.includes(neighborhood.text));assert.equal(personal.notes.length,3);
});
 
test('intelligent extraction presents evidence after persisted answer without writing memory',async()=>{
 const personal={enabled:true,notes:[]},e=environment({personal});await e.prepare();await e.click('memoryOpen');await e.click('memoryIntelligentToggle');await e.click('memoryBack');
 await e.send('Prefiero usar Rust para programar.');assert.equal(personal.notes.length,0);assert.equal(e.saved[0].messages.length,2);
 assert.ok(e.calls.includes('memory_extract'));assert.equal(e.$('memorySuggestion').hidden,false);
 await e.click('memorySuggestionReview');assert.ok(e.$('memoryDraftEvidence').textContent.includes('Prefiero usar Rust'));assert.equal(personal.notes.length,0);
 await e.click('memorySave');assert.equal(personal.notes.length,1);assert.ok(e.calls.includes("memory_candidate_approve"));assert.equal(personal.candidates.length,1);await e.click('memoryBack');assert.equal(e.$('memorySuggestion').hidden,false);assert.ok(e.$('memorySuggestionText').textContent.includes('Otra propuesta'));await e.click('memorySuggestionDismiss');assert.equal(e.$('memorySuggestion').hidden,true);
});
// Candidate lifecycle: exercise the real UI with an explicitly simulated IPC store.
function pendingMemory(){
 const candidate={id:randomUUID(),text:'Mi editor predeterminado es Vim.',evidence:'Mi editor predeterminado es Vim.',category:'preferencia',importance:4,confidence:5,origin:'gguf'};
 return {enabled:true,notes:[],intelligent:true,candidates:[candidate]};
}
test('canceling a candidate review returns it to the pending queue without storing it',async()=>{
 const personal=pendingMemory(),e=environment({personal});await e.tick();await e.click('memoryOpen');
 await e.click('memoryPendingReview');
 assert.equal(e.$('memoryCancelEdit').hidden,false,'review needs an explicit cancel action');
 assert.equal(e.$('memoryPendingPanel').hidden,true,'draft must not also appear as pending');
 await e.change('memoryText','Borrador editado','input');await e.click('memoryCancelEdit');
 assert.equal(e.$('memoryText').value,'');assert.equal(e.$('memoryDraftEvidence').hidden,true);
 assert.equal(e.$('memoryPendingPanel').hidden,false);assert.equal(personal.candidates.length,1);assert.equal(personal.notes.length,0);
 assert.equal(e.calls.filter(c=>c==='memory_candidate_approve'||c==='memory_candidate_dismiss').length,0);
});
test('expired proposal is not displayed or copied when reopening review',async()=>{
 const personal=pendingMemory(),e=environment({personal});await e.tick();await e.click('memoryOpen');
 personal.candidates=[]; // SQLite TTL/authoritative snapshot removes the row.
 await e.click('memoryPendingReview');
 assert.equal(e.$('memoryText').value,'');assert.equal(e.$('memoryDraftEvidence').hidden,true);
 assert.equal(e.$('memorySave').disabled,true);assert.equal(e.$('memoryPendingPanel').hidden,true);
 assert.ok(e.$('memoryStatus').textContent.includes('ya no está disponible'));
});
test('failed memory refresh does not open an unconfirmed proposal or replace a manual draft',async()=>{
 const personal=pendingMemory(),e=environment({personal});await e.tick();await e.click('memoryOpen');
 await e.change('memoryText','Mi borrador manual','input');e.failMemoryGet(true);
 await e.click('memoryPendingReview');
 assert.equal(e.$('memoryText').value,'Mi borrador manual');assert.equal(e.$('memoryDraftEvidence').hidden,true);
 assert.ok(e.$('memoryStatus').textContent.includes('No se confirmó'));
 assert.equal(personal.notes.length,0);assert.equal(personal.candidates.length,1);
});
test('authoritative refresh of an expired open review clears candidate text and evidence',async()=>{
 const personal=pendingMemory(),e=environment({personal});await e.tick();await e.click('memoryOpen');await e.click('memoryPendingReview');
 assert.equal(e.$('memoryDraftEvidence').hidden,false);personal.candidates=[];
 await e.click('memoryRefresh');
 assert.equal(e.$('memoryText').value,'');assert.equal(e.$('memoryDraftEvidence').textContent,'');
 assert.equal(e.$('memoryDraftEvidence').hidden,true);assert.equal(e.$('memorySave').disabled,true);
 assert.ok(e.$('memoryStatus').textContent.includes('ya no está disponible'));
 assert.equal(e.calls.filter(c=>c==='memory_candidate_approve').length,0);
});
test('disabling rule suggestions cancels the unapproved rule draft but not a manual note',async()=>{
 const personal={enabled:true,notes:[],suggestions:true},e=environment({personal});
 await e.prepare();await e.send('Prefiero respuestas en español.');await e.click('memorySuggestionReview');
 assert.equal(e.$('memoryText').value,'Prefiero respuestas en español.');
 await e.click('memorySuggestToggle');
 assert.equal(e.$('memoryText').value,'');assert.equal(e.$('memorySave').disabled,true);
 assert.equal(personal.notes.length,0);assert.equal(e.calls.filter(c=>c==='memory_save').length,0);
 await e.change('memoryText','Nota manual','input');await e.click('memorySave');assert.equal(personal.notes[0].text,'Nota manual');
});
test('pausing memory cancels the unapproved rule draft without deleting approved notes',async()=>{
 const personal={enabled:true,notes:[{id:randomUUID(),text:'Nota aprobada'}],suggestions:true},e=environment({personal});
 await e.prepare();await e.send('Prefiero respuestas en español.');await e.click('memorySuggestionReview');
 await e.click('memoryToggle');assert.equal(e.$('memoryText').value,'');assert.equal(e.$('memorySave').disabled,true);
 assert.equal(personal.notes.length,1);assert.equal(personal.notes[0].text,'Nota aprobada');
});
test('review is a recommendation and explicit revision changes the stored note',async()=>{
 const personal={enabled:true,notes:[{id:'x',text:'Prefiero café',category:'preferencia'}]},e=environment({personal});await e.prepare();await e.click('memoryOpen');
 await e.click(e.$('memoryList').querySelectorAll('button')[0]);await e.change('memoryText','Prefiero té','input');await e.click('memoryReview');
 assert.equal(personal.notes[0].text,'Prefiero café');assert.ok(e.$('memoryReviewResult').textContent.includes('Posible contradicción'));
 await e.click('memoryRevise');assert.equal(personal.notes[0].text,'Prefiero té');
});
test('semantic gate failure leaves lexical memory and model intact',async()=>{
 const personal={enabled:true,notes:[{id:'x',text:'Prefiero café'}]},e=environment({personal});await e.prepare();await e.click('memoryOpen');
 await e.change('memoryEmbeddingPath','C:/GGUF/e5.gguf','input');await e.click('memorySemanticStart');
 assert.ok(e.$('memorySemanticStatus').textContent.includes('FTS5 sigue disponible'));assert.equal(personal.notes.length,1);assert.ok(e.state.ready);
});


test('memory backup restore requires explicit note selection before invoking mutation',async()=>{
 const personal={enabled:false,notes:[]},e=environment({personal});await e.tick();await e.click('memoryOpen');
 assert.ok(e.$('memoryBackupCreate'),'approved-note backup must be available in memory settings');
 await e.click('memoryBackupCreate');assert.ok(e.calls.includes('memory_backup_create'));
 await e.click('memoryBackupPreview');assert.equal(e.$('memoryBackupRestore').disabled,true);
 const check=e.$('memoryBackupNotes').querySelectorAll('input')[0];assert.ok(check);assert.equal(check.checked,false);
 assert.equal(e.calls.filter(c=>c==='memory_backup_restore').length,0);check.checked=true;await check.dispatch('change');
 assert.equal(e.$('memoryBackupRestore').disabled,false);check.checked=false;await check.dispatch('change');assert.equal(e.$('memoryBackupRestore').disabled,true);check.checked=true;await check.dispatch('change');await e.click('memoryBackupRestore');
 assert.equal(personal.notes.length,1);assert.equal(personal.enabled,false);assert.ok(e.calls.includes('memory_backup_restore'));
});
test('refreshing memory invalidates backup selection and removes its preview text',async()=>{
 const personal={enabled:true,notes:[]},e=environment({personal});await e.tick();await e.click('memoryOpen');
 await e.click('memoryBackupCreate');await e.click('memoryBackupPreview');
 const check=e.$('memoryBackupNotes').querySelectorAll('input')[0];check.checked=true;await check.dispatch('change');
 await e.click('memoryRefresh');assert.equal(e.$('memoryBackupRestore').disabled,true);assert.equal(e.$('memoryBackupNotes').textContent,'');
 assert.equal(e.calls.filter(c=>c==='memory_backup_restore').length,0);
});

test('formal verification renders bounded status without promotion and invalidates stale receipts',async()=>{
 const note={id:randomUUID(),text:'Mi laptop tiene 16 GB de RAM.'};
 const personal={enabled:true,notes:[note]},e=environment({personal});await e.tick();await e.click('memoryOpen');
 await e.change('memoryFormalInput',note.text,'input');await e.click('memoryFormalVerify');
 assert.equal(e.calls.at(-1),'memory_formal_assess');assert.match(e.$('memoryFormalResult').textContent,/Respaldada/);
 assert.equal(personal.notes.length,1);
 await e.change('memoryFormalInput','Mi laptop tiene 32 GB de RAM.','input');
 assert.equal(e.$('memoryFormalResult').textContent,'');
 await e.click('memoryFormalVerify');assert.match(e.$('memoryFormalResult').textContent,/insuficiente/);
 await e.click('memoryToggle');assert.equal(e.$('memoryFormalResult').textContent,'');
 await e.click('memoryFormalVerify');assert.match(e.$('memoryFormalResult').textContent,/pausada/);
});

for(const mode of ['rank','invalidRank'])test('sources: opt-in ranking preserves exact excerpts and rejects duplicate IDs '+mode,async()=>{
 const e=environment();await e.tick();e.setScan(mode);
 await e.change('folder','C:/GGUF','input');await e.click('scan');
 const f=e.$('researchFiles');
 f.files=['alfa muestra','beta muestra'].map((text,i)=>{
  const raw=new TextEncoder().encode(text);
  return {name:i+'.md',size:raw.length,arrayBuffer:async()=>raw.buffer};
 });
 await f.dispatch('change');await e.change('researchQuery','muestra','input');await e.click('researchSearch');
 const before=e.$('researchPreview').textContent;
 assert.ok(before.indexOf('alfa')<before.indexOf('beta'));assert.equal(e.$('sourceRank').disabled,false);
 await e.click('sourceRank');
 const after=e.$('researchPreview').textContent;
 if(mode==='rank'){assert.ok(after.indexOf('beta')<after.indexOf('alfa'));assert.match(e.$('researchNotice').textContent,/Qwen3/);}
 else {assert.equal(after,before);assert.match(e.$('researchNotice').textContent,/conserva/);}
 assert.equal(e.saved.length,0);assert.equal(e.state.busy,false);
});
