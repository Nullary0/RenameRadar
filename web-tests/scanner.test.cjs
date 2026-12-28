'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const {scan,validate,allowed,limits}=require('../docs/scanner.js');
const fixture=(path,body,size)=>{const bytes=Buffer.from(body);return {name:path.split('/').at(-1),webkitRelativePath:'repo/'+path,size:size??bytes.length,arrayBuffer:async()=>bytes};};
const run=(...files)=>scan(files,'old-labs','new-labs');
test('validates distinct complete account handles',()=>{for(const n of ['-wrong','bad--name','a'.repeat(40),'a.b',''])assert.equal(validate(n,'valid'),false);assert.equal(validate('OLD','old'),false);assert.equal(validate('0','short-name'),true);});
test('policy rejects hidden, sensitive, control and vendor paths; keeps GitHub workflows',()=>{for(const n of ['.git/config','config/.env','.github/dependabot.yml','.github/workflows/.hidden.yml','id_ed25519.txt','token.json','cfg/private-key.json','vendor/lib.js','doc/secret.yaml','p/../a.md','/README.md','x.png','a\u202eb.md','credentials/config.json'])assert.equal(allowed(n),false,n);for(const n of ['README.md','.github/workflows/test.yml','.github/CODEOWNERS','docs/CODEOWNERS'])assert.equal(allowed(n),true,n);});
test('only nested composite action manifests pass the hidden-directory exception',async()=>{
 const good=['.github/actions/compile/action.yml','.github/actions/tools/lint/action.yaml','.github/workflows/test.yml','.github/CODEOWNERS'];
 const bad=['.github/actions/action.yml','.github/actions/.hidden/action.yml','.github/actions/compile/.hidden/action.yaml','.github/actions/compile/.github/action.yml','.github/actions/secrets/action.yml','.github/actions/private-key/action.yml','.github/actions/vendor/action.yml','.github/actions/build/action.yml','.github/actions/compile/node_modules/action.yaml','.github/actions/compile/../action.yml','.github/actions/compile/./action.yml','.github/actions/compile//action.yml','.github/actions/compile/action.yml.bak','.github/actions/compile/backup.yml','.github/actions/compile/README.md','.github/other/compile/action.yml','.github/dependabot.yml','.github/workflows/sub/test.yml','.github/workflows/.hidden.yml','.github/actions/a\\action.yml','.github/actions/a:b/action.yml','.github/actions/a\u202eb/action.yml',`.github/actions/${'a'.repeat(1024)}/action.yml`];
 for(const path of good)assert.equal(allowed(path),true,path);
 for(const path of bad)assert.equal(allowed(path),false,path);
 const content='runs:\n  using: composite\n  steps:\n    - uses: old-labs/job@v1';
 let excludedReads=0;
 const excluded=bad.map(path=>({...fixture(path,content),arrayBuffer:async()=>{excludedReads++;return Buffer.from(content);}}));
 const oversized={...fixture('.github/actions/large/action.yml',content,limits.file+1),arrayBuffer:async()=>{throw Error('must not read oversized manifest');}};
 const r=await run(...good.slice(0,2).map(path=>fixture(path,content)),...excluded,oversized);
 assert.equal(excludedReads,0);assert.equal(r.scanned,2);assert.equal(r.skipped.excluded,bad.length);assert.equal(r.skipped.oversize,1);
 assert.deepEqual(r.findings.map(f=>[f.path,f.line,f.rule,f.risk]),good.slice(0,2).map(path=>[path,4,'workflow','broken']));
 assert(!JSON.stringify(r).includes('old-labs/job@v1'));
});
test('URLs use exact host and owner segments; masked URL components are not text mentions',async()=>{
 const body=['https://github.com.evil.example/old-labs/repo https://notgithub.com/old-labs/repo','https://github.com/old-labs-extra/project https://example.com/@old-labs','https://old-labs.github.io.evil.example/ https://github.com@outside.example/old-labs/repo','https://github.com/OLD-labs/widget?secret=SPECIMEN_CREDENTIAL','https://github.com/old-labs','git@github.com:old-labs/example.git','https://raw.githubusercontent.com/old-labs/example/main/doc.txt','https://api.github.com/repos/old-labs/widgets','https://old-labs.github.io/about','https://gist.github.com/old-labs/1234'];
 const r=await run(fixture('README.md',body.join('\n')));assert.deepEqual(r.findings.map(x=>[x.rule,x.line]),[['profile',5],['gist',10],['repository',4],['repository',6],['raw',7],['api',8],['pages',9]]);assert(!JSON.stringify(r).includes('SPECIMEN_CREDENTIAL'));assert(!JSON.stringify(r).includes('example.git'));});
test('detects GitHub documented SSH-over-HTTPS-port and backlink-suppressing reference hosts',async()=>{
 const good=['ssh://git@ssh.github.com:443/OLD-labs/widget.git','https://redirect.github.com/old-labs/widget/issues/1?private=SECRET_FIXTURE'];
 const bad=['ssh://git@ssh.github.com.evil.example:443/old-labs/widget.git','ssh://git@ssh.github.com:22/old-labs/widget.git','ssh://git@ssh.github.com:oops/old-labs/widget.git','ssh://other@ssh.github.com:443/old-labs/widget.git','https://ssh.github.com:443/old-labs/widget.git','ssh://git@ssh.github.com:443/old-labs-other/widget.git','ssh://git@ssh.github.com:443/old-labs','https://redirect.github.com.evil.example/old-labs/widget/issues/1','https://redirect.github.com/other/widget?url=https://github.com/old-labs/widget','https://redirect.github.com/old-labs-other/widget/issues/1','ssh://git@redirect.github.com/old-labs/widget.git'];
 const r=await run(fixture('README.md',good.concat(bad).join('\n')));
 assert.deepEqual(r.findings.map(f=>[f.rule,f.risk,f.line]),[['repository','redirect',1],['repository','redirect',2]]);
 for(const source of ['ssh.github.com','redirect.github.com','SECRET_FIXTURE','widget.git'])assert(!JSON.stringify(r).includes(source));
});
test('context-aware rules detect action, codeowners and mentions; ignore lookalikes',async()=>{const r=await run(fixture('.github/workflows/build.yml','- uses: old-labs/run@v1\n- uses: old-labs-extra/run@v1'),fixture('docs/CODEOWNERS','* @old-labs\n# @old-labs\n* @old-labs/team'),fixture('guide.md','author@example.org @old-labsX user@old-labs.com\n@old-labs'),fixture('random.txt','uses: old-labs/run@v1'));assert.deepEqual(r.findings.map(f=>[f.rule,f.line]),[['workflow',1],['codeowners',1],['mention',2]]);});
test('binary, UTF-8 errors, large and unreadable files, sensitive roots, lines skipped',async()=>{const big=fixture('big.txt','',limits.file+1);big.arrayBuffer=()=>{throw Error('must not read');};const bad=fixture('unknown.md','');bad.arrayBuffer=async()=>{throw Error('private source');};const hidden=fixture('seen.md','@old-labs');hidden.webkitRelativePath='.git/seen.md';const r=await run(big,bad,hidden,fixture('bad.txt',Buffer.from([255])),fixture('bin.txt','\0@old-labs'),fixture('long.md','x'.repeat(limits.line+1)));assert.deepEqual(r.skipped,{excluded:1,oversize:1,budget:0,binaryOrEncoding:2,unreadable:1,longLines:1});});
test('aggregate budget enforced before reading 65th file',async()=>{let reads=0;const f={...fixture('r.md','',limits.file),arrayBuffer:async()=>{reads++;return Buffer.from('hi');}};const r=await run(...Array(65).fill(f));assert.equal(reads,64);assert.equal(r.skipped.budget,1);assert.equal(r.bytesRead,limits.total);});
test('findings count bounded, exclusion count capped',async()=>{const r=await run(fixture('demo.md','@old-labs\n'.repeat(2001)));assert.equal(r.findings.length,2000);assert(r.capped);const e=await run(...Array(10001).fill(fixture('bad.png','')));assert.equal(e.examined,10000);assert(e.capped);});

test('changing input abandons the current scan and never reads the next file',async()=>{
 let cancelled=false,reads=0,release;
 const first=fixture('one.md','@old-labs');
 first.arrayBuffer=()=>{reads++;return new Promise(resolve=>{release=resolve;});};
 const second=fixture('two.md','@old-labs');
 second.arrayBuffer=async()=>{reads++;return Buffer.from('@old-labs');};
 const pending=scan([first,second],'old-labs','new-labs',()=>cancelled);
 assert.equal(reads,1);cancelled=true;release(Buffer.from('@old-labs'));
 assert.equal(await pending,null);assert.equal(reads,1);
});
test('UI serializes scans and abandons stale work after an input change',async()=>{
 const fs=require('node:fs'),vm=require('node:vm');
 const ids=new Map(),get=id=>{
   if(!ids.has(id))ids.set(id,{addEventListener(kind,fn){this[kind]=fn;},replaceChildren(){},value:'',files:[]});
   return ids.get(id);
 };
 let reads=[],release;
 const chosen=['one.md','two.md'].map(name=>({...fixture(name,'@old-labs'),arrayBuffer:()=>{
   reads.push(name);return new Promise(resolve=>{release=resolve;});
 }}));
 const ctx=vm.createContext({document:{getElementById:get,querySelector:get},RenameRadar:require('../docs/scanner.js'),chosen});
 vm.runInContext(fs.readFileSync(require.resolve('../docs/app.js'),'utf8'),ctx);
 const first=vm.runInContext(`selected=chosen; byId('old').value='old-labs'; byId('new').value='new-labs'; run()`,ctx);
 assert.equal(get('.primary').disabled,true);assert.equal(get('sample').disabled,true);
 await vm.runInContext('run()',ctx);assert.deepEqual(reads,['one.md']);
 get('clear').click();assert.equal(get('status').textContent,'Stopping previous scan…');
 assert.equal(vm.runInContext('selected.length',ctx),0);
 release(Buffer.from('@old-labs'));await first;
 assert.deepEqual(reads,['one.md']);assert.equal(get('.primary').disabled,false);assert.equal(get('sample').disabled,false);
 assert.equal(get('status').textContent,'Ready when you are.');assert.equal(get('report').hidden,true);
});

test('show more moves focus to the first newly revealed finding',async()=>{
 const fs=require('node:fs'),vm=require('node:vm');
 const ids=new Map();let active=null;
 function element(tag){return {tag,children:[],attributes:{},textContent:'',value:'',files:[],
   addEventListener(kind,fn){this[kind]=fn;},append(...nodes){this.children.push(...nodes);},
   replaceChildren(){if(this.children.includes(active))active=null;this.children=[];},
   setAttribute(key,value){this.attributes[key]=value;},getAttribute(key){return this.attributes[key];},
   focus(){active=this;}
 };}
 const get=id=>{if(!ids.has(id))ids.set(id,element(id));return ids.get(id);};
 const ctx=vm.createContext({document:{getElementById:get,querySelector:get,createElement:element},RenameRadar:require('../docs/scanner.js'),chosen:[fixture('many.md','@old-labs\n'.repeat(85))]});
 vm.runInContext(fs.readFileSync(require.resolve('../docs/app.js'),'utf8'),ctx);
 await vm.runInContext(`selected=chosen; byId('old').value='old-labs'; byId('new').value='new-labs'; run()`,ctx);
 const rows=get('findings');
 for(const [previous,total] of [[40,80],[80,85]]){
   const more=rows.children.at(-1);assert.equal(more.textContent,'Show more findings');
   more.focus();more.onclick();
   assert.equal(rows.children.filter(x=>x.tag==='article').length,total);
   assert.equal(active,rows.children[previous]);
   assert.equal(active.tabIndex,-1);
 }
 assert.equal(rows.children.at(-1).tag,'article');
});

test('clear releases selected entries, resets usernames and removes old finding DOM',async()=>{
 const fs=require('node:fs'),vm=require('node:vm');
 const ids=new Map();
 function element(tag){return {tag,children:[],attributes:{},textContent:'',value:'',files:[],
   addEventListener(kind,fn){this[kind]=fn;},append(...nodes){this.children.push(...nodes);},
   replaceChildren(){this.children=[];},setAttribute(key,value){this.attributes[key]=value;},
   getAttribute(key){return this.attributes[key];},focus(){}};
 }
 const get=id=>{if(!ids.has(id))ids.set(id,element(id));return ids.get(id);};
 const ctx=vm.createContext({document:{getElementById:get,querySelector:get,createElement:element},RenameRadar:require('../docs/scanner.js'),chosen:[fixture('private-name.md','@old-labs')]});
 vm.runInContext(fs.readFileSync(require.resolve('../docs/app.js'),'utf8'),ctx);
 await vm.runInContext(`selected=chosen; byId('old').value='old-labs'; byId('new').value='new-labs'; run()`,ctx);
 assert.equal(get('findings').children.length,1);
 get('clear').click();
 assert.equal(vm.runInContext('selected.length',ctx),0);
 assert.equal(vm.runInContext('report',ctx),null);
 assert.equal(get('findings').children.length,0);
 assert.equal(get('categories').children.length,0);
 for(const id of ['old','new','files','folder'])assert.equal(get(id).value,'');
 assert.equal(get('selection').textContent,'Nothing selected.');
 assert.equal(get('report').hidden,true);
 await vm.runInContext('run()',ctx);
 assert.match(get('status').textContent,/Choose a folder or files first/);
});

test('mixed cached assets: new app tolerates old markup and old app leaves new Clear hidden',()=>{
 const fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto');
 const app=fs.readFileSync(require.resolve('../docs/app.js'),'utf8');
 const html=fs.readFileSync(require.resolve('../docs/index.html'),'utf8');
 const ids=new Map();
 const get=id=>{
   if(id==='clear')return null;
   if(!ids.has(id))ids.set(id,{addEventListener(kind,fn){this[kind]=fn;},replaceChildren(){},value:'',files:[]});
   return ids.get(id);
 };
 const ctx=vm.createContext({document:{getElementById:get,querySelector:get},RenameRadar:require('../docs/scanner.js')});
 vm.runInContext(app,ctx);
 assert.equal(typeof get('sample').click,'function');
 assert.equal(typeof get('form').submit,'function');
 assert.equal(typeof get('files').change,'function');
 assert.match(html,/<button id="clear"[^>]* hidden>/);
 const hash=crypto.createHash('sha256').update(app).digest('hex').slice(0,12);
 assert(html.includes('src="app.js?v='+hash+'"'));
});
