'use strict';
const byId=id=>document.getElementById(id);
const make=(tag,txt,className)=>{const el=document.createElement(tag);el.textContent=txt;if(className)el.className=className;return el;};
let selected=[],report=null,filter='all',pageSize=40,pass=0,running=false;
function resetOutput(){++pass;report=null;byId('report').hidden=true;byId('empty').hidden=false;
  byId('categories').replaceChildren();byId('findings').replaceChildren();byId('count').textContent='Findings';
  byId('status').textContent=running?'Stopping previous scan…':'Ready when you are.';
}
const clear=byId('clear');
if(clear){
  clear.addEventListener('click',()=>{
    selected=[];
    for(const id of ['old','new','files','folder'])byId(id).value='';
    byId('selection').textContent='Nothing selected.';
    resetOutput();
  });
  clear.hidden=false;
}
for(const id of ['files','folder']) byId(id).addEventListener('change',()=>{
  const input=byId(id);if(!input.files.length)return;
  selected=input.files;byId(id==='files'?'folder':'files').value='';resetOutput();
  byId('selection').textContent=selected.length+' selected '+(selected.length===1?'entry.':'entries.');
});
for(const id of ['old','new']) byId(id).addEventListener('input',resetOutput);
function sampleFile(path,body){const f=new File([body],path.split('/').at(-1));Object.defineProperty(f,'webkitRelativePath',{value:'demo/'+path});return f;}
byId('sample').addEventListener('click',()=>{
  byId('files').value='';byId('folder').value='';byId('old').value='example-old-username';byId('new').value='example-new-username';
  selected=[sampleFile('README.md','# Demo repository\nhttps://github.com/example-old-username/widgets\nMaintainer: @example-old-username'),
    sampleFile('.github/workflows/build.yml','steps:\n  - uses: example-old-username/build@v2'),sampleFile('docs/guide.md','https://raw.githubusercontent.com/example-old-username/widgets/main/tutorial.md')];
  byId('selection').textContent='3 fictional sample files.';run();
});
byId('form').addEventListener('submit',e=>{e.preventDefault();run();});
async function run(){
  if(running)return;
  resetOutput();const current=pass;
  if(!selected.length){byId('status').textContent='Choose a folder or files first, or try the fictional sample.';return;}
  running=true;
  const buttons=[document.querySelector('.primary'),byId('sample')];
  buttons.forEach(b=>b.disabled=true);
  byId('status').textContent='Scanning selected files in this tab…';
  try {
    const r=await RenameRadar.scan(selected,byId('old').value.trim(),byId('new').value.trim(),()=>pass!==current);
    if(!r||pass!==current)return;report=r;filter='all';pageSize=40;
    const skip=Object.entries(r.skipped).filter(([,n])=>n).map(([k,n])=>n+' '+({excluded:'excluded',oversize:'over file limit',budget:'over total budget',binaryOrEncoding:'binary or unsupported encoding',unreadable:'unreadable',longLines:'overlong lines'}[k]));
    byId('status').textContent=r.scanned+' of '+selected.length+' selected entries scanned. '+(skip.length?'Skipped: '+skip.join('; ')+'. ':'')+(r.capped?'Scan limit reached; results are partial.':'');
    byId('report').hidden=false;byId('empty').hidden=true;render();
  } catch(e){if(pass===current)byId('status').textContent=e.message;}
  finally {
    running=false;buttons.forEach(b=>b.disabled=false);
    if(pass!==current)byId('status').textContent='Ready when you are.';
  }
}
function render(){
  const target=byId('categories'),findings=report.findings;target.replaceChildren();
  for(const g of ['all',...RenameRadar.groups]) {
    const count=g==='all'?findings.length:findings.filter(f=>f.risk===g).length;
    const b=make('button',g[0].toUpperCase()+g.slice(1)+' '+count);b.setAttribute('aria-pressed',String(filter===g));
    b.onclick=()=>{filter=g;pageSize=40;render();[...target.children].find(x=>x.getAttribute('aria-pressed')==='true')?.focus();};target.append(b);
  }
  const visible=findings.filter(f=>filter==='all'||f.risk===filter),rows=byId('findings');rows.replaceChildren();
  byId('count').textContent=visible.length+' finding'+(visible.length===1?'':'s');
  if(!visible.length)rows.append(make('p',filter==='all'?'No matching references in the files scanned. See coverage below.':'No findings in this category.'));
  for(const f of visible.slice(0,pageSize)){
    const row=make('article','','hit'),title=make('div','');title.append(make('span',f.risk,'flag '+f.risk),make('strong',f.label));
    row.append(title,make('code',f.path+':'+f.line),make('p',f.suggestion));rows.append(row);
  }
  if(pageSize<visible.length){const b=make('button','Show more findings');b.onclick=()=>{
    const firstNew=pageSize;pageSize+=40;render();
    const next=rows.children[firstNew];next.tabIndex=-1;next.focus();
  };rows.append(b);}
}
byId('export').onclick=()=>{if(!report)return;const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='renameradar-report.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);};
