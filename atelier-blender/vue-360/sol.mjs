// le sol d'un coin de côte, tel que le jeu le peint, plus ce qui y pousse
import { createRequire } from 'node:module'; import { spawn } from 'node:child_process'; import fs from 'node:fs';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright'); const dir=new URL('../../jeu',import.meta.url).pathname, out=process.argv[2], port='8261';
const srv = spawn('python3', ['-m','http.server',port,'-d',dir],{stdio:'ignore'}); await new Promise(r=>setTimeout(r,700)); const b=await chromium.launch({args:['--enable-unsafe-swiftshader']});
try { const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2,serviceWorkers:'block'});
 await p.addInitScript(()=>{let s=7;Math.random=()=>{s=(s*16807)%2147483647;return s/2147483647;};}); await p.route('**/js/main.js',async r=>{const t=fs.readFileSync(dir+'/js/main.js','utf8').replaceAll('Math.floor(Math.random() * 1e9)','(11)');await r.fulfill({body:t,contentType:'text/javascript'});});
 await p.goto(`http://127.0.0.1:${port}/index.html`); await p.waitForSelector('#btn-play'); await p.waitForTimeout(500); await p.evaluate(()=>[...document.querySelectorAll('#relief-options button')][1].click()); await p.click('#btn-play'); await p.waitForFunction(()=>window.__jeu); await p.waitForTimeout(3000);
 const r=await p.evaluate(()=>{const g=window.__jeu,w=g.world,m=w.map,R=g.renderer; w.updateFog=()=>{w.fog.visible.fill(1);w.fog.explored.fill(1);w.fog.dirty=true;}; w.updateFog(); g.paused=true; const tc=w.buildings.find(x=>x.type==='towncenter'&&x.playerIndex===w.humanIndex);
  const cx0=0, cy0=Math.max(0,Math.min(Math.floor(tc.ty/8)-3,m.h/8-5)); const N=5; const c=document.createElement('canvas'); c.width=c.height=2560; const x=c.getContext('2d'); R.eauVive=false; const nap=R.nappesPour(1); const r0=1; const manque=[];
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){R.cuissons=0; let t=null; for(let k=0;k<3&&!t;k++){R.cuissons=0;t=R.troncon(cx0+i,cy0+j,0,nap);} if(!t){manque.push([i,j]);continue;} const q=(t.width/2-256)/2; x.drawImage(t,i*512-q*2,j*512-q*2);}
  const T0=[cx0*8,cy0*8], res=[]; for(const s of m.resources.values()) if(s.tx>=T0[0]&&s.ty>=T0[1]&&s.tx<T0[0]+40&&s.ty<T0[1]+40) res.push([s.tx-T0[0],s.ty-T0[1],s.type]); for(const s of m.mer.resources.values()) if(s.tx>=T0[0]&&s.ty>=T0[1]&&s.tx<T0[0]+40&&s.ty<T0[1]+40) res.push([s.tx-T0[0],s.ty-T0[1],'poisson']);
  let eau=''; for(let y=0;y<40;y++)for(let x_=0;x_<40;x_++){const X=T0[0]+x_,Y=T0[1]+y; eau+=(X<m.w&&Y<m.h&&m.terrain[Y*m.w+X]===4)?'1':'0';}
  const bat=w.buildings.filter(b=>b.playerIndex===w.humanIndex).map(b=>[b.type,b.tx-T0[0],b.ty-T0[1],b.size]);
  return {url:c.toDataURL('image/png'),T0,res,eau,bat,manque,carte:[m.w,m.h]};});
 fs.writeFileSync(out+'/sol.png',Buffer.from(r.url.split(',')[1],'base64')); delete r.url; fs.writeFileSync(out+'/sol.json',JSON.stringify(r)); console.log(r.T0,r.bat,r.res.length,r.manque.length,r.carte);
} finally { await b.close(); srv.kill(); }
