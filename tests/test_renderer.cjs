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
