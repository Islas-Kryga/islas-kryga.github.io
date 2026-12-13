#!/usr/bin/env node
import { spawn } from 'node:child_process';
import { mkdir, writeFile, rm } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const outDir = path.join(here, 'screenshots-suave-final');
const chrome = process.env.CHROME || `${process.env.HOME}/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome`;
const port = 9241;
const profile = '/tmp/monitor-suave-final-profile';
await mkdir(outDir, { recursive: true });
await rm(profile, { recursive: true, force: true });
const proxy = process.env.HTTPS_PROXY || process.env.https_proxy || process.env.ALL_PROXY || process.env.all_proxy;
const args = ['--headless=new','--disable-gpu','--no-sandbox','--hide-scrollbars',`--remote-debugging-port=${port}`,`--user-data-dir=${profile}`];
if (proxy) args.push(`--proxy-server=${proxy}`, '--proxy-bypass-list=<-loopback>');
args.push('about:blank');
const proc = spawn(chrome, args, { stdio: ['ignore','pipe','pipe'] });
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function waitJson(){ for(let i=0;i<80;i++){ try{ const res=await fetch(`http://127.0.0.1:${port}/json/list`); if(res.ok){ const t=await res.json(); const p=t.find(x=>x.type==='page'); if(p?.webSocketDebuggerUrl) return p.webSocketDebuggerUrl; } }catch{} await sleep(125);} throw new Error('sin puerto de depuración'); }
const ws = new WebSocket(await waitJson());
await new Promise((res,rej)=>{ ws.addEventListener('open',res,{once:true}); ws.addEventListener('error',rej,{once:true}); });
let nextId=1; const pending=new Map();
ws.addEventListener('message',e=>{ const m=JSON.parse(e.data); if(!m.id||!pending.has(m.id))return; const p=pending.get(m.id); pending.delete(m.id); m.error?p.reject(new Error(JSON.stringify(m.error))):p.resolve(m.result||{}); });
const send=(method,params={})=>{ const id=nextId++; ws.send(JSON.stringify({id,method,params})); return new Promise((resolve,reject)=>pending.set(id,{resolve,reject})); };
async function evaluate(expression){ const r=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true}); if(r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails)); return r.result?.value; }

// payload real de En vivo para que el escenario no salga vacío desde file://
let livePayload = null;
try { const r = await fetch('https://drive.sirioglobal.com/live'); if (r.ok) livePayload = await r.text(); } catch {}

const pages = [['index','portada'],['estadisticas','estadisticas'],['analisis','analisis'],['monetizacion','monetizacion'],['envivo','envivo']];
const views = [['desktop',1280,900,false],['mobile',390,844,true]];
const results = [];
await send('Page.enable'); await send('Runtime.enable');
for (const [file,name] of pages) {
  for (const [view,w,h,mobile] of views) {
    for (const theme of ['light','dark']) {
      await send('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:1,mobile});
      await send('Page.navigate',{url:`file://${path.join(here,file+'.html')}`});
      await sleep(900);
      await evaluate(`localStorage.setItem('theme','${theme}');document.documentElement.setAttribute('data-theme','${theme}');window.scrollTo(0,0);true`);
      if (file==='envivo' && livePayload) {
        await evaluate(`(() => { try { const data=${livePayload}; if (typeof radarRender==='function') radarRender(data); } catch(e){} return true; })()`);
      }
      await sleep(650);
      if (file==='envivo') {
        await evaluate(`(() => { const b=document.querySelector('[data-day="2026-12-08"]'); if(b){b.click();} const m=document.getElementById('mision-host'); if(m) m.scrollIntoView(); return !!b; })()`);
        await sleep(1600);
      }
      const overflow = await evaluate('document.documentElement.scrollWidth - window.innerWidth');
      const shot = await send('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
      const out = path.join(outDir,`${name}-${view}-${theme}.png`);
      await writeFile(out, Buffer.from(shot.data,'base64'));
      results.push({page:name,view,theme,overflow,file:out});
      console.log(name,view,theme,'overflow',overflow);
    }
  }
}
await writeFile(path.join(outDir,'overflow.json'), JSON.stringify(results,null,2));
ws.close(); proc.kill();
const bad = results.filter(r=>r.overflow>0);
console.log(bad.length?`DESBORDAMIENTO en ${bad.length}`:'Sin desbordamiento horizontal');
process.exit(bad.length?1:0);
