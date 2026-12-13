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
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentNode && n.parentNode.nodeName;
        return (p === 'SCRIPT' || p === 'STYLE') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT;
      }
    });
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(cleanText);
  }
  function init() {
    cleanTree(document.body);
    if ('MutationObserver' in window) {
      var mo = new MutationObserver(function (muts) {
        muts.forEach(function (m) {
          m.addedNodes.forEach(function (n) {
            if (n.nodeType === 1) cleanTree(n);
            else if (n.nodeType === 3) cleanText(n);
          });
        });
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
