// Word check: node qc_words.js URL LINES.txt [selector-scope]
// Walks every frame, collects all visible on-screen text and checks each word against lines.txt,
// then reports any line from lines.txt that never appears on screen.
const {chromium}=require('playwright'); const fs=require('fs');
const [url,linesPath,scope="#stage"]=process.argv.slice(2);
const L=fs.readFileSync(linesPath,'utf8').split('\n').filter(l=>l&&!l.startsWith('#')).map(l=>({key:l.split(':')[0],txt:l.slice(l.indexOf(':')+1).trim()}));
const norm=s=>s.replace(/[«»:،.,|→]/g,' ').replace(/\s+/g,' ').trim();
const allowed=new Set(L.flatMap(l=>norm(l.txt).split(' ')));
(async()=>{
  const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p=await br.newPage({viewport:{width:1080,height:1920}}); await p.goto(url);
  await p.waitForFunction(()=>document.body.dataset.ready==='1');
  const seen=new Set();
  for(let f=0;f<243;f+=1){
    await p.evaluate(f=>window.renderFrame(f),f);
    const t=await p.evaluate(sc=>{ const out=[]; const root=document.querySelector(sc)||document.body;
      const vis=el=>{ for(let e=el;e&&e!==document.documentElement;e=e.parentElement){ const cs=getComputedStyle(e);
          if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity<0.05) return false;} return true; };
      const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
      while(w.nextNode()){ const n=w.currentNode, s=n.textContent.trim(); if(s&&vis(n.parentElement)) out.push(s); }
      return out; },scope);
    t.forEach(s=>seen.add(s));
  }
  const text=[...seen].join(' '); let bad=0;
  for(const s of seen) for(const word of norm(s).split(' ')){ if(!word) continue;
    if(/^\d+$/.test(word)&&+word<=24&&s===word) continue;            // counter steps 24..0
    if(!allowed.has(word)){ bad++; console.log('not in lines.txt:',word,' <- "'+s+'"'); } }
  const screen=norm(text);
  const missing=L.filter(l=>!norm(l.txt).split(' ').every(x=>screen.split(' ').includes(x)));
  console.log(`${seen.size} on-screen strings, ${bad} words not in lines.txt`);
  console.log('lines never shown: '+(missing.map(m=>m.key).join(', ')||'none'));
  await br.close();
})();
