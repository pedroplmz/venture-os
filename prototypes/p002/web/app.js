'use strict';
const $ = id => document.getElementById(id);
function el(tag, text) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  return node;
}
const kinds = ['expected','observed'], inputs = {}, versions = {expected:0,observed:0};
let findings = null, generation = 0;
const fields = kind => ['scope','workflow','key','value','unit','time',kind==='expected'?'deadline':'component'];
async function api(path,data) {
  const res = await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  const json = await res.json();
  if (!res.ok) throw Error(json.error || 'Local request failed.');
  return json;
}
function visible() { return (findings || []).filter(f=>!$('filter').value || f.status===$('filter').value); }
function render() {
  const rows=visible(), dest=$('results');
  dest.replaceChildren();
  $('csv').disabled=$('json').disabled=!rows.length;
  $('count').textContent=findings===null?'Import both files and run an investigation.':rows.length+' of '+findings.length+' findings';
  if (findings && !rows.length) dest.textContent='No matching records at this cutoff and status.';
  for (const f of rows) {
    const d=el('details'), s=el('summary'), badge=el('span',f.status);
    badge.className=f.status;
    s.append(badge,document.createTextNode(f.key+' · '+f.scope+' / '+f.workflow));
    d.append(s,el('p',f.owner+' — '+f.action));
    if(f.allocated!==null) d.append(el('strong','Allocated '+f.allocated+' · Residual '+f.residual+' '+f.evidence[0].unit));
    for (const e of f.evidence) d.append(el('pre',e.source+' · '+e.kind+(e.error?' · '+e.error:'')+'\n'+JSON.stringify(e.original,null,2)));
    dest.append(d);
  }
}
function reset() {
  generation++; findings=null;
  $('message').textContent='';
  $('filter').replaceChildren(new Option('All statuses','')); render();
}
async function load(kind,name,read) {
  const version=++versions[kind];
  delete inputs[kind]; reset();
  const dest=$(kind+'-preview'); dest.replaceChildren(el('p','Reading '+name+'…'));
  try {
    const raw=await read(), data=await api('/preview',{csv:raw});
    if (version!==versions[kind]) return;
    const grid=el('div'), d=el('details'), table=el('table'), scroll=el('div');
    grid.className='maps'; scroll.className='scroll';
    const head=el('tr');
    data.headers.forEach(h=>head.append(el('th',h))); table.append(head);
    for (const row of data.rows) {
      const tr=el('tr'); data.headers.forEach(h=>tr.append(el('td',row[h]))); table.append(tr);
    }
    scroll.append(table);
    for (const field of fields(kind)) {
      const label=el('label',field==='component'?'component (allocation)':field);
      const select=el('select'); select.id=kind+'-'+field;
      select.add(new Option('Choose column',''));
      data.headers.forEach(h=>select.add(new Option(h,h)));
      select.value=data.headers.includes(field)?field:'';
      select.onchange=reset; label.append(select); grid.append(label);
    }
    d.append(el('summary','Column mapping'),grid);
    d.open=fields(kind).some(f=>f!=='component' && !data.headers.includes(f));
    dest.replaceChildren(el('p',name+' · '+data.count+' rows · first '+data.rows.length+' shown'),scroll,d);
    inputs[kind]=raw;
  } catch(e) { if(version===versions[kind]) dest.replaceChildren(el('p',e.message)); }
}
for(const k of kinds) {
  const box=el('div'), input=el('input'), dest=el('div'), label=el('label',k==='expected'?'Expectations CSV':'Observations CSV');
  box.className='source'; input.id=k; input.type='file'; input.accept='.csv,text/csv'; label.htmlFor=k;
  dest.id=k+'-preview'; dest.append(el('p','No file selected.'));
  input.onchange=()=>load(k,input.files[0]?.name || 'CSV',async()=>{
    const file=input.files[0]; if(!file || file.size>524288) throw Error('Choose a CSV under 512 KiB.');
    return new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());
  });
  box.append(label,input,dest); $('sources').append(box);
}
$('sample').onclick=()=>{
  for(const k of kinds) { $(k).value=''; load(k,'Sample '+k+'.csv',async()=> (await fetch('/samples/'+k+'.csv')).text()); }
  $('cutoff').value='2026-11-01T00:00Z';
};
$('cutoff').value=new Date().toISOString();
$('rule').onchange=$('cutoff').oninput=reset;
$('go').onclick=async()=>{
  reset(); const current=generation;
  try {
    if(!kinds.every(k=>k in inputs)) throw Error('Choose both CSVs or load the sample first.');
    const mapping={};
    for(const k of kinds) mapping[k]=Object.fromEntries(fields(k).map(f=>[f,$(k+'-'+f).value]));
    const result=await api('/investigate',{inputs,mapping,allocate:$('rule').value==='allocate',cutoff:$('cutoff').value});
    if(current!==generation) return;
    findings=result;
    [...new Set(findings.map(f=>f.status))].sort().forEach(s=>$('filter').add(new Option(s,s)));
    render();
  } catch(e) { if(current===generation) $('message').textContent=e.message; }
};
$('filter').onchange=render;
function cell(value) {
  let s=value===null?'':typeof value==='object'?JSON.stringify(value):String(value);
  if (/^\s*[=+@-]|^[\t\r\n]/.test(s)) s="'"+s;
  return '"'+s.replaceAll('"','""')+'"';
}
for(const fmt of ['csv','json']) $(fmt).onclick=()=>{
  const rows=visible(), cols=Object.keys(rows[0]);
  const body=fmt==='json'?JSON.stringify(rows,null,2):[cols.join(','),...rows.map(r=>cols.map(c=>cell(r[c])).join(','))].join('\r\n');
  const url=URL.createObjectURL(new Blob([body],{type:fmt==='json'?'application/json':'text/csv;charset=utf-8'}));
  const link=el('a'); link.href=url; link.download='findings.'+fmt; link.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
};
render();
