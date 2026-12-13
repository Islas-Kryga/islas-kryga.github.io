/* Capa suave: arreglos de auditoría sin tocar datos.
   - Monetización: KPI de meta salían «—» (selector .hpct dentro de tabla);
     se rellena con el % real de cada goal-card.
   - Simulador: barras con color inline duro -> se suavizan por red. */
(function(){
'use strict';
function init(){
  var page=(location.pathname.split('/').pop()||'index.html');
  if(page==='monetizacion.html'){
    var kpis=document.querySelectorAll('.ux-summary .ux-kpi b');
    var goals=document.querySelectorAll('.goal-card');
    kpis.forEach(function(b,i){
      if(b.textContent.trim()!=='—'||!goals[i])return;
      var m=(goals[i].textContent||'').match(/([\d,]+\s*\/\s*[\d,]+)/);
      if(m)b.textContent=m[1];
    });
    var soft={'rgb(255, 0, 0)':'#d96a5f','rgb(192, 57, 43)':'#d98a7e','rgb(24, 119, 242)':'#7d9fd1','rgb(225, 48, 108)':'#d98bb0'};
    document.querySelectorAll('.sim-rows [style*="background"],.sim-chart-wrap [style*="background"]').forEach(function(el){
      var bg=getComputedStyle(el).backgroundColor;
      if(soft[bg])el.style.background=soft[bg];
    });
  }
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(init,420);});
else setTimeout(init,420);
})();
