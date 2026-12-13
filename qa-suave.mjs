import { spawn } from 'node:child_process'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here=path.dirname(fileURLToPath(import.meta.url));
const chrome=`${process.env.HOME}/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome`;
const proxy=process.env.HTTPS_PROXY||process.env.https_proxy;
const args=['--headless=new','--disable-gpu','--no-sandbox','--remote-debugging-port=9243','--user-data-dir=/tmp/monitor-suave-final-qa'];
if(proxy)args.push(`--proxy-server=${proxy}`,'--proxy-bypass-list=<-loopback>');
args.push('about:blank');
const proc=spawn(chrome,args,{stdio:'ignore'}); const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let wsUrl; for(let i=0;i<80;i++){try{const r=await fetch('http://127.0.0.1:9243/json/list');const t=await r.json();const p=t.find(x=>x.type==='page');if(p){wsUrl=p.webSocketDebuggerUrl;break}}catch{} await sleep(125)}
const ws=new WebSocket(wsUrl); await new Promise(r=>ws.addEventListener('open',r,{once:true}));
let id=1;const pend=new Map(); ws.addEventListener('message',e=>{const m=JSON.parse(e.data);if(pend.has(m.id)){pend.get(m.id)(m.result||{});pend.delete(m.id)}});
const send=(method,params={})=>{const i=id++;ws.send(JSON.stringify({id:i,method,params}));return new Promise(r=>pend.set(i,r))};
const ev=async x=>{const r=await send('Runtime.evaluate',{expression:x,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails));return r.result?.value};
await send('Page.enable');await send('Runtime.enable');
const out={};
for(const page of ['index','estadisticas','analisis','monetizacion','envivo']){
 await send('Page.navigate',{url:`file://${path.join(here,page+'.html')}`}); await sleep(1500);
 out[page]=await ev(`({overflow:document.documentElement.scrollWidth-innerWidth,tabs:document.querySelectorAll('.tab').length,panels:document.querySelectorAll('.panel').length,folds:document.querySelectorAll('details.ux-fold').length,suave:!!document.querySelector('link[href="suave.css"]')})`);
 if(page==='estadisticas'||page==='analisis'){
   out[page].tabClick=await ev(`(()=>{const t=document.querySelectorAll('.tab')[1];t.click();return document.querySelector('.panel.on')?.id||document.querySelector('.tab.on')?.textContent.trim()})()`);
   out[page].chipWarnBg=await ev(`(()=>{document.documentElement.setAttribute('data-theme','dark');const c=document.querySelector('.ux-chip.warn');return c?getComputedStyle(c).backgroundColor:'sin chip'})()`);
 }
 if(page==='envivo'){
   out.envivo.cal=await ev(`(()=>{document.querySelector('[data-day="2026-12-08"]').click();return new Promise(res=>setTimeout(()=>{const cards=document.querySelectorAll('.cal-card');const links=[...document.querySelectorAll('a.net-btn')];const off=document.querySelectorAll('.net-btn.off');const imgs=[...document.querySelectorAll('img.cal-thumb')];res({cards:cards.length,links:links.length,off:off.length,imgs:imgs.length,imgsOk:imgs.filter(i=>i.naturalWidth>0).length,hrefs:links.slice(0,4).map(a=>a.href),nets:[...new Set(links.map(a=>a.className))]} )},900))})()`);
 }
 if(page==='estadisticas'){ out.estadisticas.wide=await ev(`(()=>{let r=[];document.querySelectorAll('*').forEach(e=>{const b=e.getBoundingClientRect();if(b.right>innerWidth+1)r.push(e.tagName+'.'+e.className+' '+Math.round(b.right))});return {w:innerWidth,els:r.slice(0,8)}})()`); }
 if(page==='monetizacion'){ out.monetizacion.kpis=await ev(`[...document.querySelectorAll('.ux-kpi b')].map(b=>b.textContent)`); }
}
console.log(JSON.stringify(out,null,2)); ws.close(); proc.kill();
