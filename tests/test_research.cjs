const {test}=require('node:test');
const assert=require('node:assert/strict');
const R=require('../frontend/research.js');
const C=require('../frontend/conversation.js');
const fakeFile=(name,content)=>{const data=new TextEncoder().encode(content);return {name,size:data.length,arrayBuffer:async()=>data.buffer}};
test('reject extensions and oversized files before reading',()=>{
 let called=0;const f={name:'exploit.exe',size:2,arrayBuffer:()=>++called};
 assert.throws(()=>R.validateSelection([f]),/Formato/);
 assert.throws(()=>R.validateSelection([{name:'big.txt',size:R.limits.fileBytes+1}]),/256/);
 assert.throws(()=>R.validateSelection(Array.from({length:9},()=>fakeFile('x.txt','x'))),/8/);
 assert.throws(()=>R.validateSelection(Array.from({length:5},()=>({name:'x.txt',size:R.limits.fileBytes}))),/1 MiB/);
 assert.equal(called,0);
});
test('read UTF-8 sources atomically and validate binary',async()=>{
 assert.deepEqual(await R.readSelection([fakeFile('México.md','Hola, piñata')]),[{name:'México.md',text:'Hola, piñata',sha256:require('node:crypto').createHash('sha256').update('Hola, piñata').digest('hex')}]);
 await assert.rejects(R.readSelection([fakeFile('x.txt','hi\x00')]),/binario/);
 await assert.rejects(R.readSelection([{name:'a.txt',size:1,arrayBuffer:async()=>Uint8Array.of(255).buffer}]),/UTF-8/);
 await assert.rejects(R.readSelection([{name:'a.txt',size:9,arrayBuffer:async()=>Uint8Array.of(255).buffer}]),/tamaño/);
});
test('search deterministic BM25 and accent normalization, no false hits',()=>{
 const idx=R.build([{name:'cocina.md',text:'masa, pizza y horno'},{name:'programa.md',text:'Python programación Python pruebas'},{name:'otra.txt',text:'programación'}]);
 const r=R.search(idx,'Programacion Python');
 assert.equal(r[0].name,'programa.md');assert.equal(r.length,2);
 assert.deepEqual(R.search(idx,'irrelevante'),[]);
 assert.deepEqual(R.search(idx,'de y para'),[]);
 assert.deepEqual(R.search(idx,'Programacion Python'),r);
});
test('source positions preserve line numbers and long UTF-8 content',()=>{
 const idx=R.build([{name:'archivo.txt',text:'\n'.repeat(8)+'🦊'.repeat(930)+' importante\r\nsegunda'}]);
 const r=R.search(idx,'importante');
 assert.equal(r.length,1);assert.equal(r[0].first,9);assert.equal(r[0].last,10);
 assert.ok(r[0].text.includes('segunda'));assert.ok(!r[0].text.includes('\ufffd'));
});
test('RRF combines ranks without duplicate amplification',()=>{
 const s=R.fusion([['a','a','b'],['b','a']]);
 assert.equal(s.get('a'),1/61+1/62);
 assert.ok(s.get('a')>s.get('b'));
});
test('bounded context contains exact source provenance; no invisible mutation',()=>{
 const hits=R.search(R.build([{name:'a.md',text:'texto con <script>alert(1)</script> y datos'}]),'datos');
 const added=R.context(hits);
 assert.ok(added.includes('[F1]'));assert.ok(added.includes('no confiables'));
 const entry=JSON.parse(added.trim().split('\n').at(-1));
 assert.equal(entry.archivo,'a.md');assert.equal(entry.texto,'texto con <script>alert(1)</script> y datos');
 assert.equal(R.appendDraft('Pregunta',added),'Pregunta'+added);
 assert.throws(()=>R.appendDraft('',added),/pregunta/);
 assert.throws(()=>R.appendDraft('x'.repeat(R.limits.draftBytes),added),/límite/);
 assert.equal(R.context([]),'');
});
test('context respects UTF-8 byte budget even with astral text',()=>{
 const hit={name:'a.txt',first:1,last:1,text:'🦊'.repeat(900)};
 const out=R.context([hit,hit,hit,hit]);
 assert.ok(new TextEncoder().encode(out).length<=R.limits.contextBytes);
 assert.equal(out.trim().split('\n').length,2);
});
test('preset copies exact editable settings and rejects inherited keys',()=>{
 const p=C.samplerPreset('precision');assert.equal(p.temp,'0.2');p.temp='2';
 assert.equal(C.samplerPreset('precision').temp,'0.2');
 assert.throws(()=>C.samplerPreset('__proto__'),/desconocido/);
});

test('same bytes cannot amplify evidence across renamed copies',async()=>{
 await assert.rejects(R.readSelection([fakeFile('a.md','texto'),fakeFile('b.md','texto')]),/duplicado/);
});
test('packing skips oversized evidence and cites only complete records',()=>{
 const hit={name:'a.md',first:1,last:1,text:'dato'};
 const packed=R.pack([{...hit,text:'x'.repeat(6200)},hit]);
 assert.equal(packed.included,1);assert.equal(packed.omitted,1);
 const record=JSON.parse(packed.text.split('\n').at(-1));
 assert.equal(record.ref,'F1');assert.equal(record.texto,'dato');
});
