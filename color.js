/* Color vivo + Análisis reordenado (prototipo).
   - Mapa de calor: nunca primero; va como apoyo, antes del glosario.
   - Barritas proporcionales bajo cada video de Análisis (vistas reales del texto).
   - Módulo comparador con datos reales ya presentes en la página. */
(function(){
'use strict';
function num(t){var m=(t||'').replace(/\./g,'').match(/([\d,]{3,})/);return m?parseInt(m[1].replace(/,/g,''),10):0;}
function init(){
  // 1) Mapa de calor abajo (mision.js lo inserta en el primer .wrap = encabezado)
  var heat=document.querySelector('.heat');
  if(heat){
    var glos=document.querySelector('.sec-glosario');
    var wraps=document.querySelectorAll('.wrap');
    var content=wraps[wraps.length-1];
    if(glos&&glos.parentNode) glos.parentNode.insertBefore(heat,glos);
    else if(content){var f=content.querySelector('footer'); if(f)content.insertBefore(heat,f); else content.appendChild(heat);}
  }
  if(!document.body.classList.contains('analisis')) return;
  // 2) Barritas por video, proporcionales dentro de cada tarjeta de red
  document.querySelectorAll('.v4card.netcard').forEach(function(card){
    var secs=card.querySelectorAll('.nsec'); var vals=[];
    secs.forEach(function(s){vals.push(num(s.textContent));});
    var max=Math.max.apply(null,vals.concat([1]));
    secs.forEach(function(s,i){
      if(s.querySelector('.cmp-bar'))return;
      var bar=document.createElement('div');bar.className='cmp-bar';bar.setAttribute('aria-hidden','true');
      var fill=document.createElement('i');fill.style.width=Math.max(4,Math.round(vals[i]/max*100))+'%';
      bar.appendChild(fill);s.appendChild(bar);
    });
  });
  // 3) Comparador pegó vs no pegó + gancho ganador (datos reales de la página)
  var tops=[],bots=[];
  document.querySelectorAll('.panel .nsec').forEach(function(s){
    var title=(s.querySelector('.vv')||{}).textContent||'';
    var item={t:title.trim().slice(0,90),v:num(s.textContent)};
    if(s.classList.contains('top'))tops.push(item); else if(item.v)bots.push(item);
  });
  tops.sort(function(a,b){return b.v-a.v;}); bots.sort(function(a,b){return a.v-b.v;});
  var prox=document.querySelector('.sec-proximo'); if(!prox||!tops.length)return;
  var fmt=function(n){return n.toLocaleString('es-MX');};
  var sec=document.createElement('section');sec.className='cmp-mod';
  sec.innerHTML='<h2>Comparador: pegó vs no pegó</h2>'
    +'<p class="m-sub">Lectura rápida con los videos ya analizados arriba. El mapa de calor queda abajo, como apoyo.</p>'
    +'<div class="cmp-grid">'
    +'<div class="cmp-item"><h3>Gancho ganador</h3><p><b>'+fmt(tops[0].v)+'</b> vistas — '+tops[0].t+'</p></div>'
    +(bots.length?'<div class="cmp-item"><h3>El que menos pegó</h3><p><b>'+fmt(bots[0].v)+'</b> vistas — '+bots[0].t+'</p></div>':'')
    +'<div class="cmp-item"><h3>Repite</h3><p>El patrón del que más pegó por red: gancho concreto en la portada y promesa clara en el título.</p></div>'
    +'<div class="cmp-item"><h3>Evita</h3><p>Portada genérica y título sin tensión: es lo que comparten los de abajo en cada red.</p></div>'
    +'<div class="cmp-item"><h3>Hora ideal</h3><p>Está con evidencia por canal en «Hora ideal por canal», más abajo; úsala para programar el próximo.</p></div>'
    +'</div>';
  prox.parentNode.insertBefore(sec,prox);
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(init,60);});
else setTimeout(init,60);
})();
