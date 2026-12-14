"use strict";
const test=require("node:test"),assert=require("node:assert/strict"),r=require("../frontend/renderer.js");
test("headings and lists",()=>{assert.deepEqual(r.blocks("# H\n\n- a\n- b"),[{type:"heading",level:1,text:"H"},{type:"list",ordered:false,items:["a","b"]}]);});
test("fences and Unicode",()=>{assert.deepEqual(r.blocks("~~~python\r\nprint('á')\r\n~~~"),[{type:"code",text:"print('á')",language:"python"}]);});
test("unterminated code preserved",()=>assert.equal(r.blocks("~~~\nabc")[0].text,"abc"));
test("HTML and remote references stay literal",()=>{const input="<img src=https://example.invalid/a onerror=alert(1)>";assert.equal(r.blocks(input)[0].text,input);});
test("renderer only uses allowlisted tags and textContent",()=>{
 const doc={createElement(tag){assert.ok(["p","h3","ul","li","section","span","button","pre","blockquote"].includes(tag));return {tag,children:[],append(...x){this.children.push(...x)}}}};
 const target={children:[],replaceChildren(){this.children=[]},append(x){this.children.push(x)}};
 r.render(doc,target,"# H\n<img onerror=bad>\n~~~js\nhello\n~~~",()=>{});
 assert.equal(target.children[1].textContent,"<img onerror=bad>");assert.equal(target.children[2].children[2].textContent,"hello");
});
test("export preserves original message",()=>assert.equal(r.exportMarkdown({title:"x",messages:[{role:"user",content:"á"},{role:"assistant",content:"a"}]}),"# x\n\n## Usuario\n\ná\n\n## Asistente\n\na\n"));

test("bounded Markdown tables with literal cells",()=>{
 assert.deepEqual(r.blocks("| A | B |\n| --- | :---: |\n| <b>x</b> | 2 |\nend"),[
  {type:"table",header:["A","B"],rows:[["<b>x</b>","2"]]},
  {type:"paragraph",text:"end"}
 ]);
});
test("invalid table delimiters and ragged rows are not silently dropped",()=>{
 assert.equal(r.blocks("| A | B |\n| --- | x |")[0].type,"paragraph");
 assert.deepEqual(r.blocks("| A | B |\n| --- | --- |\n| one |")[1],{type:"paragraph",text:"| one |"});
});
test("table renderer uses text nodes and semantic headers",()=>{
 const doc={createElement(tag){assert.ok(["table","thead","tbody","tr","th","td"].includes(tag));return {tag,children:[],append(...x){this.children.push(...x)}}}};
 const target={children:[],replaceChildren(){this.children=[]},append(x){this.children.push(x)}};
 r.render(doc,target,"| A | B |\n| --- | --- |\n| <script>x</script> | y |",()=>{});
 const [head,body]=target.children[0].children;
 assert.equal(head.children[0].children[0].scope,"col");
 assert.equal(body.children[0].children[0].textContent,"<script>x</script>");
});
test("table parser preserves rows beyond per-table bound",()=>{
 const input=["| A | B |","| --- | --- |",...Array(257).fill("| x | y |")].join("\n");
 const out=r.blocks(input);assert.equal(out[0].rows.length,256);
 assert.deepEqual(out[1],{type:"paragraph",text:"| x | y |"});
});


test("Obsidian Premium semantic color pairs meet minimum contrast",()=>{
 const css=require("node:fs").readFileSync(require("node:path").join(__dirname,"../frontend/style.css"),"utf8");
 const parse=block=>Object.fromEntries([...block.matchAll(/--([a-z-]+):(#(?:[a-f0-9]{6}|[a-f0-9]{3}))(?=;|$)/gi)].map(m=>[m[1],m[2]]));
 const dark=parse(css.match(/:root\{([^}]+)/)[1]);
 const light={...dark,...parse(css.match(/body\.light\{([^}]+)/)[1])};
 const luminance=hex=>{
  let raw=hex.slice(1);if(raw.length===3)raw=[...raw].map(c=>c+c).join("");
  const [r,g,b]=raw.match(/../g).map(c=>parseInt(c,16)/255).map(c=>c<=.04045?c/12.92:((c+.055)/1.055)**2.4);
  return .2126*r+.7152*g+.0722*b;
 };
 const contrast=(a,b)=>{const x=luminance(a),y=luminance(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05);};
 for(const [name,theme] of Object.entries({dark,light})){
  for(const surface of ["bg","panel","card"]){
   for(const text of ["text","muted","accent","warning","error"]){
    const ratio=contrast(theme[text],theme[surface]);assert.ok(ratio>=4.5,name+" "+text+"/"+surface+" "+ratio.toFixed(2));
   }
   assert.ok(contrast(theme["control-line"],theme[surface])>=3,name+" control border "+surface);
  }
  assert.ok(contrast(theme.accent,theme.ink)>=4.5,name+" primary button");
 }
});
test("frontend HTML retains existing IPC control identifiers without duplicates",()=>{
 const fs=require("node:fs"),path=require("node:path"),dir=path.join(__dirname,"../frontend");
 const html=fs.readFileSync(path.join(dir,"index.html"),"utf8"),app=fs.readFileSync(path.join(dir,"app.js"),"utf8");
 const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]);
 assert.equal(ids.length,new Set(ids).size);
 for(const id of [...app.matchAll(/\$\("([^"]+)"\)/g)].map(m=>m[1]))assert.ok(ids.includes(id),"Missing "+id);
 assert.doesNotMatch(html,/(?:src|href)="https?:\/\//);
});

test("inline Markdown creates only inert allowlisted elements",()=>{
 const doc={createTextNode(text){return {text}},createElement(tag){assert.ok(["p","code","strong","em"].includes(tag));return {tag,children:[],append(...x){this.children.push(...x)}}}};
 const target={children:[],replaceChildren(){this.children=[]},append(x){this.children.push(x)}};
 r.render(doc,target,"A **<b>literal</b>** *énfasis* y \x60<img>\x60.",()=>{});
 const parts=target.children[0].children;
 assert.deepEqual(parts.filter(x=>x.tag).map(x=>[x.tag,x.textContent]),[["strong","<b>literal</b>"],["em","énfasis"],["code","<img>"]]);
 assert.equal(parts[0].text,"A ");assert.equal(parts.at(-1).text,".");
});

test("labels and ARIA references resolve, and zoom privilege is scoped to the main window",()=>{
 const fs=require("node:fs"),path=require("node:path"),root=path.join(__dirname,"..");
 const html=fs.readFileSync(path.join(root,"frontend/index.html"),"utf8");
 const ids=new Set([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]));
 for(const match of html.matchAll(/\b(?:for|aria-labelledby|aria-describedby|aria-controls)="([^"]+)"/g))
  for(const id of match[1].split(/\s+/))assert.ok(ids.has(id),"Missing semantic target "+id);
 assert.match(html,/<select id="zoom"[^>]*>/);
 for(const level of ["1","1.25","1.5","2"])assert.ok(html.includes('value="'+level+'"'),"missing zoom "+level);
 const capability=JSON.parse(fs.readFileSync(path.join(root,"src-tauri/capabilities/default.json"),"utf8"));
 assert.deepEqual(capability.windows,["main"]);
 assert.deepEqual(capability.permissions,["core:default","core:webview:allow-set-webview-zoom"]);
});
