/* Velocidad v2 17 dic 2026: lo pesado sale de la ruta critica y nada
   precarga en idle compitiendo con la seccion que se esta abriendo.
   Portadas por canal (covers-<slug>.js, no los 670KB completos),
   detail-data solo al clic, Chart.js solo al acercarse un canvas,
   GSAP en idle (solo En vivo, decorativo). */
(function(){
'use strict';
var V='velocidad4-20261217',cache={};
function load(src){
  if(cache[src])return cache[src];
  cache[src]=new Promise(function(res,rej){
    var s=document.createElement('script');s.src=src;s.async=true;
    s.onload=function(){res();};s.onerror=function(){delete cache[src];rej(new Error(src));};
    document.head.appendChild(s);
  });
  return cache[src];
}
window.__loadScriptOnce=load;
/* Portadas por canal: una promesa cacheada por slug; si el archivo del
   canal falla, respaldo al covers-data.js completo. */
var coversLoaded={};
window.__loadCovers=function(slug){
  slug=slug||'comun';
  if(!coversLoaded[slug]){
    coversLoaded[slug]=load('covers-'+slug+'.js?v='+V).catch(function(){
      return load('covers-data.js?v='+V);
    });
  }
  return coversLoaded[slug];
};
window.__loadDetail=function(){return window.DETAIL?Promise.resolve():load('detail-data.js?v='+V);};
window.__loadChart=function(){return window.Chart?Promise.resolve():load('https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js');};
function idle(fn,timeout){
  if('requestIdleCallback' in window)requestIdleCallback(fn,{timeout:timeout||2500});
  else setTimeout(fn,timeout||1200);
}
/* Detalle de modales: Estadisticas/Analisis/Monetizacion (v4: monet
   faltaba y openChan/openVideo tronaban) y SOLO al clic (v2:
   ya no se precarga en idle, competia con la apertura de la seccion).
   El click captura y espera la carga. */
if(document.body.classList.contains('stats')||document.body.classList.contains('analisis')||document.body.classList.contains('monet')){
  document.addEventListener('click',function(e){
    if(window.DETAIL)return;
    var t=e.target.closest&&e.target.closest('[onclick*="open"]');
    if(!t)return;
    e.preventDefault();e.stopPropagation();
    window.__loadDetail().then(function(){t.click();}).catch(function(){});
  },true);
}
/* Chart.js: solo al acercarse un canvas visible (v2: sin carga en idle). */
var canvases=[].slice.call(document.querySelectorAll('canvas'));
if(canvases.length&&!window.Chart){
  var chartWanted=false;
  var wantChart=function(){if(chartWanted)return;chartWanted=true;
    window.__loadChart().then(function(){
      document.dispatchEvent(new Event('chart-ready'));
      var on=document.querySelector('.panel.on');
      if(on&&window.__buildChart)window.__buildChart(on.id.replace('panel-',''));
      if(window.__simRefresh)window.__simRefresh();
    }).catch(function(){
      /* Sin Chart.js (CDN caido): evolucion SVG de respaldo de responsive.js */
      var on=document.querySelector('.panel.on');
      if(on&&window.drawEvo)window.drawEvo(on.id.replace('panel-',''));
      if(window.__simRefresh)window.__simRefresh();
    });};
  window.__wantChart=wantChart;
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){
      if(es.some(function(x){return x.isIntersecting;})){io.disconnect();wantChart();}
    },{rootMargin:'0px'});
    canvases.forEach(function(c){io.observe(c);});
  }else wantChart();
}
/* GSAP (solo En vivo, animacion decorativa): en idle. */
if(document.body.classList.contains('envivo')){
  idle(function(){
    load('https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js').then(function(){
      if(window.radarBeltInit)window.radarBeltInit();
    }).catch(function(){});
  },2500);
}
/* Prefetch de respaldo (Safari/Firefox sin Speculation Rules):
   al pasar el cursor o tocar un enlace de la nav, como instant.page. */
var prefetched={};
function prefetch(href){
  if(!href||prefetched[href]||href===location.pathname.split('/').pop())return;
  prefetched[href]=1;
  var l=document.createElement('link');l.rel='prefetch';l.href=href;document.head.appendChild(l);
}
document.addEventListener('pointerover',function(e){
  var a=e.target.closest&&e.target.closest('.pagenav a[href$=".html"]');
  if(a)prefetch(a.getAttribute('href'));
},{passive:true});
document.addEventListener('touchstart',function(e){
  var a=e.target.closest&&e.target.closest('.pagenav a[href$=".html"]');
  if(a)prefetch(a.getAttribute('href'));
},{passive:true});
/* v2: sin precarga idle de las otras secciones (competia con la
   apertura); el cambio de seccion se calienta solo al hover/touch
   (arriba) y con Speculation Rules en Chrome. */
})();

;
/* Órbita de canales — solo presentación.
   Marca cuántos nodos hay (3 o 4 redes) para posicionarlos en la órbita
   y refleja el % real (redes listas / total) en la línea fina superior.
   No toca datos, textos, enlaces ni handlers existentes. */
(function () {
  'use strict';
  var NET_BY_NAME = {
    'facebook': 'facebook', 'instagram': 'instagram',
    'youtube': 'youtube', 'threads': 'threads'
  };

  function decorate() {
    var steps = document.querySelector('.radar-steps');
    var hairline = document.getElementById('radar-hairline');
    if (steps) {
      var items = steps.querySelectorAll('.radar-step');
      steps.classList.toggle('orb-3', items.length === 3);
      steps.classList.toggle('orb-4', items.length === 4);
      var done = 0;
      items.forEach(function (li) {
        var nameEl = li.querySelector('.r-step-name');
        var name = nameEl ? nameEl.textContent.trim().toLowerCase() : '';
        for (var key in NET_BY_NAME) {
          if (name.indexOf(key) === 0) { li.setAttribute('data-net', NET_BY_NAME[key]); break; }
        }
        if (li.classList.contains('done')) done += 1;
      });
      if (hairline && items.length) {
        var pct = Math.round((done / items.length) * 100);
        hairline.style.setProperty('--orb-pct', pct + '%');
        hairline.setAttribute('aria-valuenow', String(pct));
      }
    } else if (hairline) {
      hairline.style.setProperty('--orb-pct', '0%');
      hairline.setAttribute('aria-valuenow', '0');
    }
  }

  function init() {
    decorate();
    var current = document.getElementById('radar-current');
    if (current && 'MutationObserver' in window) {
      var pending = false;
      new MutationObserver(function () {
        if (pending) return;
        pending = true;
        requestAnimationFrame(function () { pending = false; decorate(); });
      }).observe(current, { childList: true, subtree: false });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();

;
/* Órbita fase 2 — solo presentación.
   1) Emojis puntuales: la mayoría se reemplaza por iconos SVG finos,
      puntos de color o etiquetas de texto (la información no cambia).
   2) Revelado suave de módulos al entrar en pantalla. */
(function () {
  'use strict';
  function svg(path) {
    return '<svg class="f2-ico" viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + path + '</svg>';
  }
  var ICONS = {
    '🏆': svg('<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4z"/><path d="M7 6H4a1 1 0 0 0-1 1c0 2.2 1.8 4 4 4M17 6h3a1 1 0 0 1 1 1c0 2.2-1.8 4-4 4"/>'),
    '📊': svg('<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>'),
    '📈': svg('<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>'),
    '🔻': svg('<path d="M12 5v14M6 13l6 6 6-6"/>'),
    '🚀': svg('<path d="M12 15c5-4 7-8 7-12-4 0-8 2-12 7l-3 7 7-3z"/><circle cx="14.5" cy="9.5" r="1.6"/><path d="M5 15c-1.5.5-2.5 2-3 5 3-.5 4.5-1.5 5-3"/>'),
    '🔥': svg('<path d="M12 3c1 3-2 4.5-2 7a4 4 0 0 0 8 0c0-1.5-.5-2.5-1.5-4C15.5 8 14 9 14 9c0-2.5-.8-4.5-2-6z"/><path d="M6.5 13.5A6 6 0 1 0 18 15"/>'),
    '✅': svg('<circle cx="12" cy="12" r="9"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>'),
    '🔧': svg('<path d="M14.5 6.5a4 4 0 0 1 5.6-3.6l-3 3 1.4 2.6 3.5-.5a4 4 0 0 1-5.3 4.5L7 22.2a2 2 0 0 1-2.8-2.8l9.7-9.7a4 4 0 0 1 .6-3.2z"/>'),
    '🕐': svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    '🎯': svg('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/>'),
    '💰': svg('<circle cx="12" cy="12" r="9"/><path d="M12 6v12M15 8.5c-.6-1-1.7-1.5-3-1.5-1.7 0-3 .9-3 2.2 0 3 6 1.6 6 4.1 0 1.3-1.3 2.2-3 2.2-1.3 0-2.4-.5-3-1.5"/>'),
    '📰': svg('<path d="M4 5h13v14H6a2 2 0 0 1-2-2V5z"/><path d="M17 9h3v8a2 2 0 0 1-2 2M7 9h7M7 13h7M7 17h4"/>'),
    '📺': svg('<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 3l4 4 4-4"/>'),
    '🏠': svg('<path d="M4 11l8-7 8 7"/><path d="M6 10v10h12V10"/>'),
    '🌙': svg('<path d="M20 14.5A8.5 8.5 0 1 1 9.5 4a7 7 0 0 0 10.5 10.5z"/>'),
    '🧪': svg('<path d="M10 3h4M11 3v6l-5 9a2 2 0 0 0 1.8 3h8.4A2 2 0 0 0 18 18l-5-9V3"/><path d="M8 15h8"/>'),
    '🖼': svg('<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="M21 16l-5-5-9 9"/>'),
    '🚫': svg('<circle cx="12" cy="12" r="9"/><path d="M6 6l12 12"/>'),
    '🔁': svg('<path d="M17 3l3 3-3 3"/><path d="M20 6H8a4 4 0 0 0-4 4v1M7 21l-3-3 3-3"/><path d="M4 18h12a4 4 0 0 0 4-4v-1"/>'),
    '📅': svg('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'),
    '🚪': svg('<path d="M5 21V4a1 1 0 0 1 1-1h9a1 1 0 0 1 1 1v17"/><path d="M3 21h18"/><circle cx="13" cy="12" r="1" fill="currentColor"/>'),
    '👇': svg('<path d="M12 4v13M6 11l6 6 6-6"/>'),
    '🎮': svg('<rect x="3" y="8" width="18" height="10" rx="5"/><path d="M8 12v3M6.5 13.5h3"/><circle cx="16" cy="12.5" r=".8" fill="currentColor"/><circle cx="18" cy="15" r=".8" fill="currentColor"/>'),
    '💥': svg('<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M18 6l-2.5 2.5M8.5 15.5L6 18"/>'),
    '🐑': '<span class="f2-dot" aria-hidden="true"></span>'
  };
  var LABELS = {
    '👁': '<span class="f2-lab">vistas</span>', '❤': '<span class="f2-lab">me gusta</span>',
    '👍': '<span class="f2-lab">me gusta</span>', '💬': '<span class="f2-lab">comentarios</span>',
    '🔖': '<span class="f2-lab">guardados</span>', '👥': '<span class="f2-lab">seguidores</span>',
    '🎬': ''
  };
  var EMOJI_RE = /🏆|📊|📈|🔻|🚀|🔥|✅|🔧|🕐|🎯|💰|📰|📺|🏠|🌙|🧪|🖼|🚫|🔁|📅|🚪|👇|🎮|💥|🐑|👁|❤|👍|💬|🔖|👥|🎬/g;
  function cleanText(node) {
    var v = node.nodeValue;
    if (!EMOJI_RE.test(v)) return;
    EMOJI_RE.lastIndex = 0;
    var span = document.createElement('span');
    span.innerHTML = v.replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(EMOJI_RE, function (m) { return ICONS[m] || LABELS[m] || ''; })
      .replace(/️/g, '');
    node.parentNode.replaceChild(span, node);
  }
  function cleanTree(root) {
    if (!root || root.nodeType !== 1) return;
    if (root.closest && root.closest('.f2-ico,.f2-lab,.f2-dot')) return;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentNode;
        if (!p || p.nodeName === 'SCRIPT' || p.nodeName === 'STYLE') return NodeFilter.FILTER_REJECT;
        if (p.closest && p.closest('.f2-ico,.f2-lab,.f2-dot')) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(cleanText);
  }
  function cleanPanel(panel) {
    if (!panel || panel.dataset.f2Clean) return;
    panel.dataset.f2Clean = '1';
    cleanTree(panel);
  }
  function init() {
    /* v4: NO limpiar todo el DOM al abrir (Estadisticas/Analisis tienen
       ~300 emojis en 8 paneles; reescribirlos disparaba la cascada de
       observadores y Julio veia «los emojis cambian»). Solo lo visible:
       header/nav, secciones fuera de panel y el panel activo. Cada
       panel se limpia una vez, al activarse su pestana. */
    var header = document.querySelector('header');
    if (header) cleanTree(header);
    var wrap = document.querySelector('.wrap');
    if (wrap) {
      [].slice.call(wrap.children).forEach(function (el) {
        if (el.classList && el.classList.contains('panel')) {
          if (el.classList.contains('on')) cleanPanel(el);
        } else cleanTree(el);
      });
    } else {
      var on = document.querySelector('.panel.on');
      if (on) cleanPanel(on);
    }
    document.addEventListener('click', function (e) {
      if (!(e.target.closest && e.target.closest('.tabs .tab'))) return;
      setTimeout(function () { cleanPanel(document.querySelector('.panel.on')); }, 60);
    });
    if ('MutationObserver' in window) {
      var pending = [], timer = null;
      var mo = new MutationObserver(function (muts) {
        muts.forEach(function (m) {
          m.addedNodes.forEach(function (n) {
            if (n.nodeType === 1) {
              if (n.closest && n.closest('.f2-ico,.f2-lab,.f2-dot')) return;
              if (n.classList && (n.classList.contains('f2-ico') ||
                  n.classList.contains('f2-lab') || n.classList.contains('f2-dot'))) return;
              pending.push(n);
            } else if (n.nodeType === 3) {
              var p = n.parentNode;
              if (p && p.closest && p.closest('.f2-ico,.f2-lab,.f2-dot')) return;
              pending.push(n);
            }
          });
        });
        if (!pending.length) return;
        clearTimeout(timer);
        timer = setTimeout(function () {
          var nodes = pending; pending = [];
          mo.disconnect(); /* no dispararse con lo que cleanTree inserta */
          nodes.forEach(function (n) {
            if (n.nodeType === 1) {
              var panel = n.closest && n.closest('.panel');
              if (panel && !panel.classList.contains('on')) return; /* oculto: al activarse */
              cleanTree(n);
            } else if (n.parentNode) cleanText(n);
          });
          mo.observe(document.body, { childList: true, subtree: true });
        }, 150);
      });
      mo.observe(document.body, { childList: true, subtree: true });
    }
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduced || !('IntersectionObserver' in window)) return;
    var items = document.querySelectorAll('.card,.bigcard,.goal-card,.radar-sec');
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('f2-in');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.04 });
    items.forEach(function (el, i) {
      el.classList.add('f2-reveal');
      el.style.transitionDelay = Math.min(i % 4, 3) * 45 + 'ms';
      io.observe(el);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
