// Render a page frame by frame in headless Chrome: node render.js URL OUTDIR FIRST LAST [W H]
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{
  const [url,out,a,b,W='1080',H='1920']=process.argv.slice(2); fs.mkdirSync(out,{recursive:true});
  const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
  const p=await br.newPage({viewport:{width:+W,height:+H},deviceScaleFactor:1});
  const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto(url); try{await p.waitForFunction(()=>document.body.dataset.ready==='1',null,{timeout:60000});}catch(e){console.log('not ready',errs);process.exit(1);}
  const t0=Date.now();
  for(let f=+a;f<=+b;f++){
    await p.evaluate(f=>window.renderFrame(f),f);
    await p.screenshot({path:`${out}/${String(f).padStart(3,'0')}.png`,clip:{x:0,y:0,width:+W,height:+H}});
  }
  console.log('frames',+b-+a+1,'in',((Date.now()-t0)/1000).toFixed(1),'s; errors:',JSON.stringify(errs));
  await br.close();
})();
