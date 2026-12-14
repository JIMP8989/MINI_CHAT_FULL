/* Small inert Markdown subset. No HTML parsing, URLs, resources or execution. */
(function(root){
"use strict";
// Deliberately bounded table subset: no inline HTML, links, or escaped pipe grammar.
function cells(line){
 const s=line.trim();
 if(!s.startsWith("|")||!s.endsWith("|")||s.length>16384)return null;
 const items=s.slice(1,-1).split("|").map(x=>x.trim());
 return items.length>=2&&items.length<=32?items:null;
}
function table(lines,i){
 const header=cells(lines[i]),rule=i+1<lines.length?cells(lines[i+1]):null;
 if(!header||!rule||header.length!==rule.length||!rule.every(x=>/^:?-{3,}:?$/.test(x)))return null;
 const rows=[];let next=i+2;
 while(next<lines.length&&rows.length<256){
  const row=cells(lines[next]);
  if(!row||row.length!==header.length)break;
  rows.push(row);next++;
 }
 return {block:{type:"table",header,rows},next};
}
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
  const grid=table(lines,i-1);
  if(grid){out.push(grid.block);i=grid.next;continue;}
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
// Deliberately small inline subset, never HTML, URLs, or recursive parsing.
function inline(doc,target,text){
 const matches=[...String(text).matchAll(/`([^`\n]{1,1024})`|\*\*([^*\n]{1,1024})\*\*|\*([^*\n]{1,1024})\*/g)];
 if(!matches.length){target.textContent=text;return;}
 let offset=0;
 for(const match of matches){
  if(match.index>offset)target.append(doc.createTextNode(text.slice(offset,match.index)));
  const node=doc.createElement(match[1]!==undefined?"code":match[2]!==undefined?"strong":"em");
  node.textContent=match[1]??match[2]??match[3];target.append(node);offset=match.index+match[0].length;
 }
 if(offset<text.length)target.append(doc.createTextNode(text.slice(offset)));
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
  }else if(block.type==="table"){
   node=doc.createElement("table");
   const head=doc.createElement("thead"),body=doc.createElement("tbody"),row=doc.createElement("tr");
   for(const item of block.header){const cell=doc.createElement("th");cell.scope="col";cell.textContent=item;row.append(cell);}
   head.append(row);
   for(const values of block.rows){const tr=doc.createElement("tr");for(const item of values){const cell=doc.createElement("td");cell.textContent=item;tr.append(cell);}body.append(tr);}
   node.append(head,body);
  }else if(block.type==="list"){
   node=doc.createElement(block.ordered?"ol":"ul");
   for(const item of block.items){const li=doc.createElement("li");inline(doc,li,item);node.append(li);}
  }else{
   node=doc.createElement(block.type==="heading"?"h"+Math.min(6,block.level+2):block.type==="quote"?"blockquote":"p");
   inline(doc,node,block.text);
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

