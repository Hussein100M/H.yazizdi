// Overlap check: node qc_overlap.js URL  -> lists any two on-screen elements whose boxes touch (glass card behind the title excepted)
const {chromium}=require('playwright');
(async()=>{
  const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p=await br.newPage({viewport:{width:1080,height:1920}}); await p.goto(process.argv[2]);
  await p.waitForFunction(()=>document.body.dataset.ready==='1');
  let bad=0;
  for(const f of [10,30,50,80,96,128,140,156,170,178,215,242]){
    await p.evaluate(f=>window.renderFrame(f),f);
    const R=await p.evaluate(()=>window.qcRects());
    const inter=(a,b)=>{ if(a.round||b.round){ const c=a.round?a:b, r=a.round?b:a, cx=c.x+c.w/2, cy=c.y+c.h/2, rad=c.w/2;
        const nx=Math.max(r.x,Math.min(cx,r.x+r.w)), ny=Math.max(r.y,Math.min(cy,r.y+r.h)); return Math.hypot(nx-cx,ny-cy)<rad-1; }
      return a.x<b.x+b.w-1 && b.x<a.x+a.w-1 && a.y<b.y+b.h-1 && b.y<a.y+a.h-1; };
    for(let i=0;i<R.length;i++) for(let j=i+1;j<R.length;j++){ const a=R[i],b=R[j];
      if(a.id==="card"||b.id==="card") continue;                 // the tall glass card sits behind on purpose
      if(a.parent===b.parent && a.id.startsWith("w:")) continue;
      if(a.id==="ccard"||b.id==="ccard") continue;               // the counter card holds its own text
      if(a.parent===b.id||b.parent===a.id) continue;
      if(inter(a,b)){ bad++; console.log(`f${f}: ${a.id} <> ${b.id}`); } }
  }
  console.log(bad? `${bad} overlaps`:'no overlaps'); await br.close();
})();
