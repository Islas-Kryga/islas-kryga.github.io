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
