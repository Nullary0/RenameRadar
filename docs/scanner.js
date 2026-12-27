/* RenameRadar browser preview. No I/O beyond the File objects explicitly passed in. */
'use strict';
const RenameRadar = (() => {
  const limits = Object.freeze({file: 1024 ** 2, total: 64 * 1024 ** 2, files: 10000, findings: 2000, line: 32768});
  const groups = ['broken', 'identity', 'redirect', 'review'];
  const rules = {
    workflow: ['broken','Action reference','Check that the action exists under the new owner before updating uses:.'],
    profile: ['broken','Profile link','Point the profile link at the new account.'],
    gist: ['broken','Gist link','Open the gist under the new owner and verify its URL.'],
    codeowners: ['identity','Code owner','Check repository access, then update the owning handle.'],
    mention: ['identity','Documentation mention','Confirm the intended person, then update the mention.'],
    repository: ['redirect','Repository link','Check the destination, then replace the old owner in the link.'],
    raw: ['review','Raw file or archive','Verify the asset URL under the new owner.'],
    api: ['review','API reference','Check the new account or repository endpoint.'],
    pages: ['review','Pages site','Verify the published Pages address before changing the link.']
  };
  const names = /^[a-z\d](?:[a-z\d-]{0,37}[a-z\d])?$/i;
  const text = new Set('adoc bash bat c cfg cjs cmake conf cpp cs css csv go gradle h hpp html ini java js json jsx kt lua md mdx mjs mod nix php ps1 py rb rs rst sh sql toml ts tsx txt xml yaml yml'.split(' '));
  const special = new Set(['readme','license','codeowners','makefile','dockerfile','justfile','jenkinsfile','gemfile']);
  const skipDir = /^(?:node_modules|vendor|dist|build|target|venv|coverage|__pycache__|out|generated|bower_components)$/i;
  const secret = /(?:^|[_.-])(?:secrets?|credentials?|private[-_]?key|tokens?|passwords?|kubeconfig|id_(?:rsa|dsa|ecdsa|ed25519)|service[-_]?accounts?|keystores?|auth)(?:[_.-]|$)/i;
  const allowed = path => {
    if (!path || path.length > 1024 || /[\x00-\x1f\x7f\\:\u202a-\u202e\u2066-\u2069]/.test(path)) return false;
    const parts = path.split('/'), n = parts.at(-1).toLowerCase();
    if (parts.some(p => !p || p === '..' || p === '.' || secret.test(p) || skipDir.test(p))) return false;
    if (parts.some(p=>p.startsWith('.'))) {
      // Only .github itself may be hidden, and only for these exact manifests.
      if (parts.slice(1).some(p=>p.startsWith('.'))) return false;
      if (!/^\.github\/(?:CODEOWNERS|workflows\/[^/]+\.ya?ml|actions\/(?:[^/]+\/)+action\.ya?ml)$/.test(path)) return false;
    }
    return special.has(n) || text.has(n.split('.').length > 1 ? n.split('.').at(-1) : '');
  };
  const validate = (a,b) => names.test(a) && names.test(b) && !a.includes('--') && !b.includes('--') && a.toLowerCase() !== b.toLowerCase();
  function urlRule(value,owner) {
    value = value.replace(/[.,;:!)]+$/,'').replace(/^git@github\.com:/i,'ssh://git@github.com/');
    try {
      const u = new URL(value), h=u.hostname.toLowerCase(), p=u.pathname.replace(/^\/+|\/+$/g,'').toLowerCase().split('/');
      if (!['http:','https:','ssh:','git:','git+https:','git+ssh:'].includes(u.protocol)) return;
      if (h === owner+'.github.io') return 'pages';
      if (h === 'api.github.com' && ((p[0]==='repos' && p[1]===owner && p[2]) || (p[0]==='users' && p[1]===owner))) return 'api';
      if(p[0]!==owner) return;
      if(['github.com','www.github.com'].includes(h)) return p.length===1 ? 'profile':'repository';
      if(h==='ssh.github.com' && u.protocol==='ssh:' && u.username==='git' && !u.password && u.port==='443' && p.length===2 && p[1]) return 'repository';
      if(h==='redirect.github.com' && ['http:','https:'].includes(u.protocol) && p.length>=2 && p[1]) return 'repository';
      if(['gist.github.com','gist.githubusercontent.com'].includes(h)) return 'gist';
      if(['raw.githubusercontent.com','codeload.github.com'].includes(h) && p.length>1) return 'raw';
    } catch { /* malformed URL: not a finding */ }
  }
  function detect(path,line,owner) {
    const found=new Set();
    const rest=line.replace(/(?<![a-z\d._/@:-])(?:[a-z][a-z\d+.-]*:\/\/|git@github\.com:)[^\s<>"'\x60\[\]{}]+/gi, token=>{
      const r=urlRule(token,owner); if(r) found.add(r); return ' ';
    });
    if (/^(?:\.github\/workflows\/[^/]+\.ya?ml|(?:.*\/)?action\.ya?ml)$/i.test(path)) {
      const m = rest.match(/^\s*(?:-\s*)?uses\s*:\s*['"]?([a-z\d-]+)\/[\w.-]+(?:\/[\w./-]+)?@[^\s'"]+/i);
      if (m && m[1].toLowerCase()===owner) found.add('workflow');
    }
    if (['CODEOWNERS','.github/CODEOWNERS','docs/CODEOWNERS'].includes(path)) {
      if(rest.split('#')[0].trim().split(/\s+/).slice(1).some(x=>x.toLowerCase()==='@'+owner)) found.add('codeowners');
    } else if (/\.(?:mdx?|txt|rst|adoc)$/i.test(path) && new RegExp('(?<![\\w.%+/@-])@'+owner+'(?![\\w/-])','i').test(rest)) found.add('mention');
    return found;
  }
  function inputPath(f) {
    const p=f.webkitRelativePath;
    if (p && p.includes('/')) {
      const root = p.split('/')[0];
      if (!root || root.startsWith('.') || skipDir.test(root) || secret.test(root)) return '';
      return p.slice(p.indexOf('/')+1);
    }
    return f.name;
  }
  async function scan(files,oldName,newName,cancelled=()=>false) {
    if (!validate(oldName,newName)) throw new Error('Enter two different valid GitHub usernames (1–39 letters, digits or single hyphens).');
    const findings=[], skipped={excluded:0,oversize:0,budget:0,binaryOrEncoding:0,unreadable:0,longLines:0};
    let read=0, scanned=0, examined=0, capped=false;
    for (const f of files) {
      if(cancelled()) return null;
      if (examined>=limits.files || findings.length>=limits.findings) {capped=true;break;}
      examined++;
      const path=inputPath(f);
      if(!allowed(path)){skipped.excluded++;continue;}
      if(f.size>limits.file){skipped.oversize++;continue;}
      if(read+f.size>limits.total){skipped.budget++;continue;}
      read+=f.size;
      let buf; try{buf=await f.arrayBuffer();}catch{skipped.unreadable++;continue;}
      if(cancelled()) return null;
      let str; try{str=new TextDecoder('utf-8',{fatal:true}).decode(buf);}catch{skipped.binaryOrEncoding++;continue;}
      if(/[\x00-\x08\x0b\x0e-\x1f\x7f]/.test(str)){skipped.binaryOrEncoding++;continue;}
      scanned++;
      let number=0;
      for(const line of str.split(/\r\n|\n|\r/)) {
        number++; if(line.length>limits.line){skipped.longLines++;continue;}
        for(const rule of detect(path,line,oldName.toLowerCase())){
          if(findings.length>=limits.findings){capped=true;break;}
          const [risk,label,suggestion]=rules[rule];
          findings.push({risk,rule,label,path,line:number,suggestion});
        }
        if(findings.length>=limits.findings){capped=true;break;}
      }
      if(capped) break;
    }
    if(cancelled()) return null;
    findings.sort((x,y)=>groups.indexOf(x.risk)-groups.indexOf(y.risk)||x.path.localeCompare(y.path)||x.line-y.line||x.rule.localeCompare(y.rule));
    return {format:'renameradar-browser/1',oldOwner:oldName,newOwner:newName,scope:'Selected files only; no Git history, remotes or network checks.',examined,scanned,bytesRead:read,skipped,capped,findings};
  }
  return {scan,validate,allowed,groups,limits};
})();
if (typeof module!=='undefined' && module.exports) module.exports=RenameRadar;
