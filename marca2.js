/* Marca 2 (13 dic 2026): i18n completo ES/EN (todos los textos visibles),
   órbita de redes alrededor del video en En vivo y resumen de monetización.
   Solo presentación: no toca datos ni handlers existentes. */
(function(){
"use strict";
/* ---------- i18n completo ---------- */
var PHRASES=[
["Qué pegó","What worked"],["Qué no pegó","What didn't work"],["más vistas","more views"],
["Cómo se mejora","How to improve it"],["Mapa de calor","Heat map"],["Mapas de calor","Heat maps"],
["Canal × red","Channel × network"],["Hora × día","Hour × day"],["Fórmula del video perfecto","Perfect video formula"],
["Por red: qué pegó y qué no","By network: what worked and what didn't"],
["El que menos pega","Lowest performer"],["Se replica","Repeat it"],["Qué le faltó","What it lacked"],
["En reposo, todo al día","Resting, all up to date"],["Cloudflare vigilando la cola","Cloudflare watching the queue"],
["Listo para el próximo video","Ready for the next video"],["Checando con la API","Checking with the API"],
["Cloudflare automatizando","Cloudflare automating"],["La API subiendo, poco a poco","The API uploading, little by little"],
["Subiendo con calma, sin saturar la cuenta","Uploading calmly, without saturating the account"],
["Cada red en su órbita","Each network in its orbit"],["¡Ya quedó en esa red!","Done on that network!"],
["Una órbita menos, sigue la siguiente","One orbit down, next one coming"],
["canal elegido: revisa sus metas y horas abajo","selected channel: check its goals and hours below"],
["canal más cerca de cobrar","channel closest to getting paid"],
["horas de YouTube sumando los","YouTube hours across the"],["Resumen rápido","Quick summary"],
["Top videos por red","Top videos by network"],["Por red: más visto, menos visto y promedio","By network: most viewed, least viewed and average"],
["Los que más están creciendo ahorita","Fastest growing right now"],
["Evolución del canal — vistas totales por lectura","Channel evolution — total views per reading"],
["Actualizado el","Updated on"],["El video con más vistas de este canal está en","This channel's most-viewed video is on"],
["Las cifras con + son lo que subió desde la lectura anterior","Figures with + are the gain since the previous reading"],
["Horas de","Hours on"],["en 28 días","in 28 days"],["Metas — cuánto falta para cobrar","Goals — how far from getting paid"],
["Monitor de Canales","Channel Monitor"],["Última lectura","Last reading"],["última lectura","last reading"],
["relectura pendiente","re-read pending"],["YouTube al día","YouTube up to date"],
["En vivo, al instante","Live, in real time"],["Publicando ahora","Publishing now"],["En vivo","Live"],
["Videos subidos hoy","Videos uploaded today"],["Videos por subir","Videos to upload"],
["Listos para publicar","Ready to publish"],["Esperando tu decisión","Waiting for your decision"],
["Historias y Repost","Stories & Reposts"],["Sin videos listos","No videos ready"],
["Nada automatizando ahora mismo","Nothing automating right now"],["Cola vacía por hoy","Queue empty for today"],
["Sin actividad todavía hoy","No activity yet today"],["Conectando","Connecting"],["Actualizado","Updated"],
["solo hoy","today only"],["Solo hoy","Today only"],["hora de Ciudad de México","Mexico City time"],
["Estadísticas","Statistics"],["Análisis de canales","Channel analysis"],["Análisis","Analysis"],
["Monetización","Monetization"],["Portada","Home"],["Resumen","Summary"],["Oscuro","Dark"],["Claro","Light"],
["sin dato","no data"],["Sin dato","No data"],["pendiente","pending"],["Pendiente","Pending"],["pendientes","pending"],
["Listo","Done"],["listo","done"],["Subiendo ahora","Uploading now"],["Subiendo","Uploading"],["subiendo","uploading"],
["En espera","Waiting"],["en cola","in queue"],["en total","in total"],["seguidores","followers"],["Seguidores","Followers"],
["vistas","views"],["Vistas","Views"],["me gusta","likes"],["comentarios","comments"],["guardados","saves"],
["compartidos","shares"],["reacciones","reactions"],["respuestas","replies"],["impresiones","impressions"],
["canales","channels"],["canal","channel"],["Canal","Channel"],["videos","videos"],["video","video"],
["lectura de la mañana","morning reading"],["lectura de la tarde","afternoon reading"],["lectura","reading"],
["mañana","morning"],["tarde","afternoon"],["noche","night"],["hoy","today"],["ayer","yesterday"],
["semana","week"],["días","days"],["día","day"],["horas","hours"],["hora","hour"],["minutos","minutes"],
["en los últimos","in the last"],["últimos","last"],["último","last"],["Último","Last"],["próximo","next"],["Próximo","Next"],
["Siguiente","Next"],["Anterior","Previous"],["ver","show"],["ocultar","hide"],["más","more"],["menos","less"],
["de mayor a menor","from highest to lowest"],["Ordenados","Sorted"],["por vistas totales","by total views"],
["El que más pegó","Top performer"],["El que menos pegó","Lowest performer"],["Por qué pegó","Why it worked"],
["Por qué no pegó","Why it didn't work"],["Tu próximo video","Your next video"],["Hora ideal","Best time"],
["Novedades","What's new"],["Evolución del canal","Channel evolution"],["creciendo","growing"],
["Metas","Goals"],["cuánto falta para cobrar","how far from getting paid"],["faltan","to go"],
["Esta red paga por esto","What each network pays for"],["Simulador","Simulator"],
["¿cuánto pagaría con X vistas?","how much would X views pay?"],["Bloqueos de monetización","Monetization blocks"],
["Tips","Tips"],["Lo que conviene hacer","What to do"],["Toca un tip para leerlo completo","Tap a tip to read it in full"],
["Todo en dólares","All in US dollars"],["el dinero está en llegar a","the money is in reaching"],
["y en los largos de 8+ minutos","and in 8+ minute long videos"],
["Horas vistas en los últimos 28 días","Watch hours in the last 28 days"],
["Es el ritmo actual, no el acumulado de 12 meses que pide YouTube para cobrar (4,000 h)","This is the current pace, not the 12-month total YouTube requires to pay (4,000 h)"],
["Los 5 videos con más vistas en YouTube y lo que pagarían si fueran Shorts","The 5 most-viewed YouTube videos and what they would pay as Shorts"],
["Estimado","Estimate"],["estimado","estimate"],["Video","Video"],["Hecho","Done"],["A mano","Manual"],
["Hazlo desde la app de Instagram","Do it from the Instagram app"],["Sin portada","No cover"],["Portada de","Cover of"],
["empezó hace","started"],["hace menos de 1 min","less than 1 min ago"],["desde","since"],
["Paso","Step"],["de","of"],["en","in"],["y","and"],["con","with"],["sin","without"],["para","for"],["por","per"],
["ene","Jan"],["feb","Feb"],["mar","Mar"],["abr","Apr"],["may","May"],["jun","Jun"],["jul","Jul"],["ago","Aug"],
["sep","Sep"],["oct","Oct"],["nov","Nov"],["dic","Dec"]
];
/* Frases largas primero; las cortas (de/en/y) solo como palabra completa */
PHRASES.sort(function(a,b){return b[0].length-a[0].length;});
function escRe(s){return s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");}
var RULES=PHRASES.map(function(p){return [new RegExp("(^|[^\\p{L}])("+escRe(p[0])+")(?=$|[^\\p{L}])","gu"),p[1]];});
function translate(s){
  s=s.replace(/(\d{1,2}) (ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic) (\d{4})/g,function(m,d,mo,y){
    var M={ene:"Jan",feb:"Feb",mar:"Mar",abr:"Apr",may:"May",jun:"Jun",jul:"Jul",ago:"Aug",sep:"Sep",oct:"Oct",nov:"Nov",dic:"Dec"};
    return M[mo]+" "+d+", "+y;});
  RULES.forEach(function(r){s=s.replace(r[0],function(m,pre){return pre+r[1];});});
  return s;
}
var ORIG=new WeakMap(), applying=false;
function lang(){try{return localStorage.getItem("siteLang")||"es";}catch(e){return "es";}}
function walk(root){
  var tw=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:function(n){
    if(!n.nodeValue||!n.nodeValue.trim())return NodeFilter.FILTER_REJECT;
    var p=n.parentElement;if(!p)return NodeFilter.FILTER_REJECT;
    if(p.closest("script,style,svg,.lang-toggle"))return NodeFilter.FILTER_REJECT;
    return NodeFilter.FILTER_ACCEPT;}});
  var nodes=[],n;while(n=tw.nextNode())nodes.push(n);
  return nodes;
}
var langApplied=false;
function applyLang(){
  var en=lang()==="en";
  if(!en&&!langApplied)return; /* ES por defecto: no recorrer todo el DOM */
  langApplied=true;
  applying=true;
  walk(document.body).forEach(function(n){
    if(!ORIG.has(n))ORIG.set(n,n.nodeValue);
    var orig=ORIG.get(n);
    /* si el nodo cambió por render dinámico, el original guardado ya no aplica */
    if(!en){if(n.nodeValue!==orig)n.nodeValue=orig;}
    else{var t=translate(orig);if(n.nodeValue!==t)n.nodeValue=t;}
  });
  if(!ORIG.has(document.title)){}
  document.title=en?translate(document.title.replace("Channel Monitor","Monitor de Canales")):document.title;
  applying=false;
}
var debounce=null;
new MutationObserver(function(){
  if(applying||lang()!=="en")return;
  clearTimeout(debounce);debounce=setTimeout(applyLang,120);
}).observe(document.body,{childList:true,subtree:true,characterData:true});
/* Enganchar al toggle existente sin romperlo */
var prevSet=window.siteSetLang;
window.siteSetLang=function(l){if(prevSet)prevSet(l);setTimeout(applyLang,30);};
document.addEventListener("DOMContentLoaded",function(){setTimeout(applyLang,60);});
setTimeout(applyLang,300);

/* ---------- Portadas diferidas (covers-data.js compartido) ---------- */
(function(){
  var imgs=[].slice.call(document.querySelectorAll("img[data-cover]"));
  if(!imgs.length||!window.COVERS)return;
  function load(img){var u=window.COVERS[img.getAttribute("data-cover")];if(u)img.src=u;}
  if("IntersectionObserver" in window){
    var io=new IntersectionObserver(function(es){es.forEach(function(e){
      if(e.isIntersecting){load(e.target);io.unobserve(e.target);}});},
      {rootMargin:"600px"});
    imgs.forEach(function(i){io.observe(i);});
  }else imgs.forEach(load);
})();

/* ---------- Órbita de redes alrededor del video ---------- */
var orbitSig="";
function buildOrbit(){
  var cur=document.getElementById("radar-current");if(!cur)return;
  var cover=cur.querySelector(".radar-cover-wrap,.radar-cover,.radar-thumb");
  var steps=cur.querySelectorAll(".radar-step");
  if(!cover||!steps.length)return;
  var sig=[].map.call(steps,function(s){return s.className;}).join("|")+"#"+(cover.querySelector("img")?"img":"no");
  if(sig===orbitSig&&cur.querySelector(".m2-node"))return;
  orbitSig=sig;
  var host=cover.parentElement;
  if(!host.classList.contains("m2-orbit"))host.classList.add("m2-orbit");
  host.querySelectorAll(".m2-node,.m2-orbit-ring").forEach(function(e){e.remove();});
  ["","r2"].forEach(function(c){var r=document.createElement("div");r.className="m2-orbit-ring "+c;host.appendChild(r);});
  var pos=[[50,-4],[104,50],[50,104],[-4,50]];
  steps.forEach(function(step,i){
    var logo=step.querySelector(".r-logo svg,.r-logo");if(!logo||i>3)return;
    var node=document.createElement("div");
    var st=step.classList.contains("done")?"done":(step.classList.contains("up")?"up":"pend");
    node.className="m2-node "+st;
    node.style.left=pos[i][0]+"%";node.style.top=pos[i][1]+"%";
    node.style.setProperty("--nc",step.style.getPropertyValue("--nc")||"#f59e0b");
    node.innerHTML=logo.outerHTML+'<span class="m2-badge">✓</span>';
    host.appendChild(node);
  });
}
var _orbitHost=document.getElementById("radar-current");
if(_orbitHost)new MutationObserver(function(){buildOrbit();}).observe(_orbitHost,{childList:true,subtree:true});

/* ---------- Resumen de monetización (datos reales del DOM) ---------- */
function monetSummary(){
  if(!document.body.classList.contains("monet"))return;
  if(document.getElementById("m2-monet"))return;
  var rows=[].slice.call(document.querySelectorAll("table.monet tr"));
  var data=[];
  rows.forEach(function(r){
    var cells=r.querySelectorAll("td");if(cells.length<2)return;
    var m=(cells[1].textContent||"").match(/([\d,.]+)\s*h/);
    if(m)data.push({name:cells[0].textContent.trim(),hours:parseFloat(m[1].replace(",",""))});
  });
  if(!data.length)return;
  data.sort(function(a,b){return b.hours-a.hours;});
  var total=data.reduce(function(s,d){return s+d.hours;},0);
  var lead=data[0];
  var card=document.createElement("div");card.className="card";card.id="m2-monet";
  card.innerHTML="<h2>🧭 Resumen rápido</h2>"+
   '<div class="m2-monet-grid">'+
   '<div class="m2-monet-tile"><b>'+lead.name+"</b><span>canal más cerca de cobrar: "+lead.hours.toFixed(1)+" h de YouTube en 28 días</span></div>"+
   '<div class="m2-monet-tile"><b>'+total.toFixed(1)+' h</b><span>horas de YouTube sumando los '+data.length+" canales (28 días)</span></div>"+
   '<div class="m2-monet-tile"><b>4,000 h</b><span>meta de YouTube (12 meses) o 10 M de vistas de Shorts en 90 días, + 1,000 suscriptores</span></div>'+
   "</div>"+
   '<ul class="m2-req">'+
   "<li><b>YouTube:</b> paga al entrar a YPP (1,000 suscriptores + 4,000 h en 12 meses, o 10 M de vistas de Shorts en 90 días).</li>"+
   "<li><b>Facebook:</b> Content Monetization es por invitación; los Reels pagan por vistas una vez dentro.</li>"+
   "<li><b>Instagram y Threads:</b> no pagan por vistas; ahí el valor son seguidores, ventas y guías.</li>"+
   "</ul>";
  var wrap=document.querySelector(".wrap");
  var nav=wrap?wrap.querySelector(".pagenav"):null;
  if(nav&&nav.nextSibling)wrap.insertBefore(card,nav.nextSibling);
  else if(wrap)wrap.appendChild(card);
  if(lang()==="en")setTimeout(applyLang,30);
}
document.addEventListener("DOMContentLoaded",monetSummary);
setTimeout(monetSummary,400);
})();
