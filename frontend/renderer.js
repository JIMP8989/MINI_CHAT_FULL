/* Small inert Markdown subset. No HTML parsing, URLs, resources or execution. */
(function(root){
"use strict";
function blocks(text){
 const lines=String(text).replace(/\r\n?/g,"\n").split("\n"),out=[];
 for(let i=0;i<lines.length;){
  const line=lines[i++];
  if(line.startsWith("~~~")||line.startsWith("\x60\x60\x60")){
   const fence=line.slice(0,3),language=line.slice(3).trim().slice(0,40),body=[];
   while(i<lines.length&&!lines[i].startsWith(fence))body.push(lines[i++]);
   if(i<lines.length)i++;
   out.push({type:"code",text:body.join("\n"),language});continue;
  }
  if(!line.trim())continue;
  const heading=/^(#{1,6})\s+(.+)$/.exec(line);
  if(heading){out.push({type:"heading",level:heading[1].length,text:heading[2]});continue;}
  const list=/^\s*([-*]|\d+\.)\s+(.+)$/.exec(line);
  if(list){
   const ordered=/^\d/.test(list[1]),items=[list[2]];
   while(i<lines.length){const m=/^\s*([-*]|\d+\.)\s+(.+)$/.exec(lines[i]);if(!m||/^\d/.test(m[1])!==ordered)break;items.push(m[2]);i++;}
   out.push({type:"list",ordered,items});continue;
  }
  if(line.startsWith("> ")){out.push({type:"quote",text:line.slice(2)});continue;}
  out.push({type:"paragraph",text:line});
 }
 return out;
}
function render(doc,target,text,copy){
 target.replaceChildren();
 for(const block of blocks(text)){
  let node;
  if(block.type==="code"){
   node=doc.createElement("section");node.className="code-block";
   const label=doc.createElement("span");label.textContent=block.language||"Código";
   const button=doc.createElement("button");button.type="button";button.textContent="Copiar código";button.onclick=()=>copy(block.text);
   const pre=doc.createElement("pre");pre.textContent=block.text;node.append(label,button,pre);
  }else if(block.type==="list"){
   node=doc.createElement(block.ordered?"ol":"ul");
   for(const item of block.items){const li=doc.createElement("li");li.textContent=item;node.append(li);}
  }else{
   node=doc.createElement(block.type==="heading"?"h"+Math.min(6,block.level+2):block.type==="quote"?"blockquote":"p");
   node.textContent=block.text;
  }
  target.append(node);
 }
}
function exportMarkdown(chat){
 return "# "+chat.title+"\n\n"+chat.messages.map(m=>"## "+({user:"Usuario",assistant:"Asistente",system:"Sistema"}[m.role]||"Mensaje")+"\n\n"+m.content).join("\n\n")+"\n";
}
const api={blocks,render,exportMarkdown};
if(typeof module!=="undefined"&&module.exports)module.exports=api;else root.MiniRenderer=api;
})(globalThis);
