/* Mejora 13 (13 dic 2026): hora ideal/mapa solo del canal elegido, frases
   En vivo según fase real, nota clara en Estadísticas, selector en
   Monetización. Solo presentación; datos reales del DOM. Sin sondeo:
   En vivo sigue solo por push WebSocket del Worker. */
(function(){
"use strict";
function $(s,r){return (r||document).querySelector(s);}
function $$(s,r){return [].slice.call((r||document).querySelectorAll(s));}
function selectedChannelName(){
  var t=$('.tabs .tab.on span');return t?t.textContent.trim():null;
}
/* --- Análisis: hora ideal + mapa de calor solo del canal seleccionado --- */
function filterByChannel(){
  var name=selectedChannelName();if(!name)return;
  $$('.sec-horas .hours-table tr').forEach(function(tr,i){
    if(i===0)return;
    tr.classList.toggle('m13-hide',tr.textContent.indexOf(name)<0);
  });
  var h=$('.sec-horas h2');
  if(h)h.textContent='🕐 Hora ideal — '+name;
  $$('.heat table').forEach(function(tbl,ti){
    if(ti>0)return; /* canal × red: solo su fila; hora×día es general */
    $$('tr',tbl).forEach(function(tr,i){
      if(i===0)return;
      tr.classList.toggle('m13-hide',tr.textContent.indexOf(name)<0);
    });
  });
  var hh=$('.heat h2');if(hh)hh.textContent='Mapa de calor — '+name;
}
/* --- Estadísticas: fuera el mapa duplicado (vive en Análisis) --- */
function statsHeat(){
  if(!document.body.classList.contains('stats'))return;
  $$('.heat').forEach(function(el){el.remove();});
}
/* --- Estadísticas: nota clara bajo seguidores/vistas por red --- */
function statsNotes(){
  if(!document.body.classList.contains('stats'))return;
  $$('.panel').forEach(function(p){
    if(p.querySelector('.m13-netnote'))return;
    var card=p.querySelector('.card');if(!card)return;
    var best=null;
    $$('.net',p).forEach(function(n){
      var top=n.querySelector('.top');if(!top)return;
      var m=top.textContent.match(/([\d,]+)\s*$/);
      var v=m?parseInt(m[1].replace(/,/g,''),10):0;
      var net=(n.querySelector('h3')||{}).textContent||'';
      if(!best||v>best.v)best={v:v,net:net.replace('↗','').trim(),top:top.textContent.replace('🏆','').trim()};
    });
    if(!best||!best.v)return;
    var d=document.createElement('div');d.className='m13-netnote';
    d.textContent='Actualizado el 12 dic 2026. El video con más vistas de este canal está en '+best.net+': '+best.top+'. Las cifras con + son lo que subió desde la lectura anterior.';
    card.appendChild(d);
  });
}
/* --- En vivo: frases bonitas según la fase real del radar --- */
var PHRASES={
  idle:['En reposo, todo al día ✨','Cloudflare vigilando la cola ☁️','Listo para el próximo video 🎬'],
  connecting:['Checando con la API… 🔌','Cloudflare automatizando ☁️'],
  uploading:['La API subiendo, poco a poco 🚀','Subiendo con calma, sin saturar la cuenta 🌿','Cloudflare automatizando ☁️','Cada red en su órbita 🪐'],
  done:['¡Ya quedó en esa red! ✅','Una órbita menos, sigue la siguiente 🪐']
};
function livePhrase(){
  if(!document.body.classList.contains('envivo'))return;
  var host=$('#panel-live')||$('.wrap');if(!host)return;
  var el=$('.m13-phrase');
  if(!el){
    el=document.createElement('div');el.className='m13-phrase';el.setAttribute('aria-live','polite');
    var anchor=$('.radar-head')||host.firstElementChild;
    if(anchor&&anchor.parentNode)anchor.parentNode.insertBefore(el,anchor.nextSibling);
    else host.insertBefore(el,host.firstChild);
  }
  var txt=(host.textContent||'');
  var phase='idle';
  if(/conectando|checando|reintentando/i.test(txt))phase='connecting';
  else if(/subiendo ahora|automatizando|publicando/i.test(txt))phase='uploading';
  var list=PHRASES[phase];
  var idx=Math.floor(Date.now()/4200)%list.length;
  var next=list[idx];
  if(el.textContent!==next){
    el.classList.add('fade');
    setTimeout(function(){el.textContent=next;el.classList.remove('fade');},220);
  }
}
/* --- Monetización: selector de canal que actualiza resumen/metas/horas --- */
function monetSelector(){
  if(!document.body.classList.contains('monet'))return;
  if($('.m13-chanbar'))return;
  var goals=$$('.goal-card[data-chan]');if(!goals.length)return;
  var bar=document.createElement('div');bar.className='m13-chanbar';
  goals.forEach(function(g,i){
    var name=(g.querySelector('.ghead b')||{}).textContent||g.getAttribute('data-chan');
    var b=document.createElement('button');b.type='button';b.textContent=name;
    b.style.setProperty('--c',getComputedStyle(g).getPropertyValue('--c')||'#888');
    if(i===0)b.classList.add('on');
    b.addEventListener('click',function(){
      $$('button',bar).forEach(function(x){x.classList.remove('on');});
      b.classList.add('on');
      goals.forEach(function(x){x.classList.toggle('m13-sel',x===g);});
      $$('table.monet tr').forEach(function(tr){
        tr.classList.toggle('m13-sel',tr.textContent.indexOf(name)>=0);
      });
      var tile=$('#m2-monet .m2-monet-tile');
      if(tile){
        var hours=g.textContent.match(/horas 28d[^0-9]*([\d,]+)/i);
        tile.innerHTML='<b>'+name+'</b><span>canal elegido: revisa sus metas y horas abajo'+(hours?' · '+hours[1]+' h de YouTube en 28 días':'')+'</span>';
      }
      g.scrollIntoView({behavior:'smooth',block:'center'});
    });
    bar.appendChild(b);
  });
  var summary=$('#m2-monet');
  if(summary)summary.appendChild(bar);
  else{var w=$('.wrap');if(w)w.insertBefore(bar,w.children[2]||null);}
  goals[0].classList.add('m13-sel');
}
function init(){
  statsHeat();statsNotes();filterByChannel();livePhrase();monetSelector();
}
document.addEventListener('DOMContentLoaded',function(){setTimeout(init,80);});
document.addEventListener('click',function(e){
  if(e.target.closest&&e.target.closest('.tabs .tab'))setTimeout(filterByChannel,60);
});
new MutationObserver(function(){statsHeat();filterByChannel();livePhrase();monetSelector();})
  .observe(document.body,{childList:true,subtree:true});
setInterval(livePhrase,4200);
})();
