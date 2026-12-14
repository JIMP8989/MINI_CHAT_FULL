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
