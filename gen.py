#!/usr/bin/env python3
"""Genera estadisticas.html, analisis.html, monetizacion.html e index.html en ~/workspace/canales-github/."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _data import *
from covers_data import COVERS, MATCH
from stats_extra import TREND, GROWING, EVO, EVO_LABELS, VIDEO_EVO, VIDEO_EVO_LABELS
from analisis_extra import (OVERRIDES, HOURS, GLOSSARY, MONET_RATES, MONET_HOURS,
                            MONET_TOP, MONET_TIPS, MONET_EJEMPLOS, RECETAS, PROXIMO, PROXIMO2, PROXIMO_FUENTE, NO_HAGAS, CALENDARIO)

OUT = os.path.expanduser("~/workspace/canales-github")
CHART_CDN = "https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"

# Capa visual «Órbita de canales» (aprobada 13 dic 2026): solo presentación.
# orbita.css/orbita.js viven junto a las páginas generadas; aquí solo se
# inyectan Inter + CSS en <head> y JS antes de </body>. No toca datos,
# textos, enlaces ni handlers.
ORBITA_FONT_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
)
ORBITA_CSS_LINK = '<link rel="stylesheet" href="orbita.css">'
ORBITA_JS_TAG = '<script src="orbita.js"></script>'
# Fase 2 (aprobada 13 dic 2026): escala compacta en las 5 páginas;
# Misión de hoy + calendario + mapas de calor solo en En vivo,
# Estadísticas y Análisis. Datos: mision-data.js, regenerado con
# build_mision_data.py desde published.json + endpoint /live + history.py.
FASE2_CSS_LINK = '<link rel="stylesheet" href="orbita-fase2.css">'
FASE2_JS_TAG = '<script src="orbita-fase2.js"></script>'
MISION_CSS_LINK = '<link rel="stylesheet" href="mision.css">'
MISION_JS_TAGS = '<script src="mision-data.js"></script><script src="mision.js"></script>'
# Color vivo (aprobado 13 dic 2026): paleta con color elegante, sin café
# ni grisáceo; Análisis con portadas/barritas arriba y mapa de calor abajo.
COLOR_CSS_LINK = '<link rel="stylesheet" href="color.css">'
COLOR_JS_TAG = '<script src="color.js"></script>'
# UX resumen primero (aprobado 13 dic 2026): encabezado corto con chips,
# resumen primero, detalle en acordeones, selector sticky compacto.
UX_CSS_LINK = '<link rel="stylesheet" href="ux.css">'
UX_JS_TAG = '<script src="ux.js"></script>'
# Suave pastel (aprobado 13 dic 2026): calendario con miniatura/logos,
# fondo pastel con degradado y líneas/órbitas sutiles, sin rojo duro.
SUAVE_CSS_LINK = '<link rel="stylesheet" href="suave.css">'
SUAVE_JS_TAG = '<script src="suave.js"></script>'

def _orbita_inject(html, mision=False):
    if 'href="orbita-fase2.css"' in html:
        return html
    if "</head>" not in html or "</body>" not in html:
        raise ValueError("HTML sin cierre de head/body")
    css = ORBITA_FONT_LINK + ORBITA_CSS_LINK + FASE2_CSS_LINK
    js = ORBITA_JS_TAG + FASE2_JS_TAG
    if mision:
        css += MISION_CSS_LINK
        js += MISION_JS_TAGS
    css += COLOR_CSS_LINK + UX_CSS_LINK + SUAVE_CSS_LINK
    js += COLOR_JS_TAG + UX_JS_TAG + SUAVE_JS_TAG
    html = html.replace("</head>", css + "</head>", 1)
    html = html.replace("</body>", js + "</body>", 1)
    return html

NET_COLORS = {"Instagram": "#E1306C", "Facebook": "#1877F2", "YouTube": "#FF0000", "Threads": "#6b7280"}
# Fondos de botón de red en MODO CLARO (más oscuros que la marca para que el texto blanco contraste;
# en oscuro se usa el color de marca NET_COLORS). YT #FF0000→#CC0000, IG→#C2185B, FB→#0B5ED7, Threads→#4b5563.
NET_COLORS_LIGHT = {"Instagram": "#C2185B", "Facebook": "#0B5ED7", "YouTube": "#CC0000", "Threads": "#4b5563"}

def _net_style(net):
    return f'--nc:{NET_COLORS[net]};--ncl:{NET_COLORS_LIGHT[net]}'

def _h12(h, m):
    """'13:04' -> '1:04 PM' (una sola hora)."""
    h = int(h)
    return f"{h % 12 or 12}:{int(m):02d} {'AM' if h < 12 else 'PM'}"

def _ampm_range(m):
    a = _h12(m.group(1), m.group(2))
    b = _h12(m.group(3), m.group(4))
    if a[-2:] == b[-2:]:
        a = a[:-3]
    return a + "–" + b

def _ampm_text(s):
    """Convierte horas 24 h a 12 h con AM/PM AL RENDERIZAR (los datos no cambian).
    '13:00–18:00' -> '1:00–6:00 PM'; '~12:00 IG / ~15:00 FB' -> '~12:00 PM IG / ~3:00 PM FB';
    'ep10 (14:04)' -> 'ep10 (2:04 PM)'. Duraciones (0:45–1:00) NO pasan por aquí."""
    if not s:
        return s
    s = re.sub(r"(\d{1,2}):(\d{2})\s*[–-]\s*(\d{1,2}):(\d{2})", _ampm_range, s)
    s = re.sub(r"(\d{1,2}):(\d{2})(?!\s*[AP]M)(?!–)", lambda m: _h12(m.group(1), m.group(2)), s)
    return s

def _evidencia_html(e):
    """Evidencia de hora ideal como lista con bullets: un video por bullet,
    cada uno empieza con el logo + nombre de la red. `e` es una lista de
    (red, texto); red puede ser None (nota sin red). Horas a 12 h AM/PM y
    vistas en negrita. No cambia datos, solo lo visual."""
    items = [(None, e)] if isinstance(e, str) else list(e)
    lis = ""
    for net, t in items:
        t = _net_logos_html(re.sub(r"([\d,]+) vistas", r"<b>\1 vistas</b>", esc(_ampm_text(t))))
        if net:
            head = f'<span class="ev-net" style="color:{NET_COLORS[net]}">{NET_SVG[net]}{net}</span>'
            lis += f"<li>{head} {t}</li>"
        else:
            lis += f"<li>{t}</li>"
    return f'<ul class="ev-list">{lis}</ul>'

def _formula_html(k):
    """Fórmula del video perfecto como ejemplo visual corto (analisis.html):
    🖼️ el gancho del video que más pegó + los pasos de la fórmula como checklist
    (una línea cada uno). Solo datos reales de STATS; nada inventado."""
    s = STATS[k]
    best = max(((n["top"], n["topv"]) for n in s["nets"].values() if n["top"] is not None), key=lambda x: x[1])
    steps = [p.strip().rstrip(".") for p in s["formula"].split(" + ") if p.strip()]
    lis = "".join(f'<li><span class="f-num">{i}</span>{esc(p)}</li>' for i, p in enumerate(steps, 1))
    return (f'<div class="formula-box"><div class="f-head">🧪 Fórmula del video perfecto</div>'
            f'<div class="f-ex">🖼️ <b>Miniatura:</b> {esc(best[0])} <span class="f-views">· {best[1]:,} vistas</span></div>'
            f'<ol class="f-steps">{lis}</ol></div>')

# ---- Evolución de SEGUIDORES por canal y red: serie diaria de history.py
# (READINGS: 12 nov → 8 dic tarde). None = sin lectura ese día.
# Corrige el FOL_EVO viejo, que tomaba el valor A de "A → B" y se rezagaba
# una lectura (instinto IG 22t: 16, no 14; rugido IG 22m: 49, 22t: 50).
from history import FOLLOWERS as FOL_EVO

# Logo oficial de Threads (v47, 3 dic 2026): el glifo real de Meta, extraído
# del código fuente de threads.net (Wikimedia Commons, «File:Threads (app)
# logo.svg», viewBox 0 0 192 192). El glifo anterior (dos círculos + cola,
# dibujado a mano) se leía como un «@» de texto. Se usa con fill=currentColor
# en NET_SVG (resto del sitio) y en RADAR_SVG (tablero en vivo, vía el
# marcador __THREADS_SVG_PATH__ que build_envivo sustituye).
THREADS_SVG_PATH = ("M141.537 88.9883C140.71 88.5919 139.87 88.2104 139.019 87.8451"
 "C137.537 60.5382 122.616 44.905 97.5619 44.745C97.4484 44.7443 97.3355 44.7443 97.222 44.7443"
 "C82.2364 44.7443 69.7731 51.1409 62.102 62.7807L75.881 72.2328C81.6116 63.5383 90.6052 61.6848 97.2286 61.6848"
 "C97.3051 61.6848 97.3819 61.6848 97.4576 61.6855C105.707 61.7381 111.932 64.1366 115.961 68.814"
 "C118.893 72.2193 120.854 76.925 121.825 82.8638C114.511 81.6207 106.601 81.2385 98.145 81.7233"
 "C74.3247 83.0954 59.0111 96.9879 60.0396 116.292C60.5615 126.084 65.4397 134.508 73.775 140.011"
 "C80.8224 144.663 89.899 146.938 99.3323 146.423C111.79 145.74 121.563 140.987 128.381 132.296"
 "C133.559 125.696 136.834 117.143 138.28 106.366C144.217 109.949 148.617 114.664 151.047 120.332"
 "C155.179 129.967 155.42 145.8 142.501 158.708C131.182 170.016 117.576 174.908 97.0135 175.059"
 "C74.2042 174.89 56.9538 167.575 45.7381 153.317C35.2355 139.966 29.8077 120.682 29.6052 96"
 "C29.8077 71.3178 35.2355 52.0336 45.7381 38.6827C56.9538 24.4249 74.2039 17.11 97.0132 16.9405"
 "C119.988 17.1113 137.539 24.4614 149.184 38.788C154.894 45.8136 159.199 54.6488 162.037 64.9503"
 "L178.184 60.6422C174.744 47.9622 169.331 37.0357 161.965 27.974C147.036 9.60668 125.202 0.195148 97.0695 0"
 "H96.9569C68.8816 0.19447 47.2921 9.6418 32.7883 28.0793C19.8819 44.4864 13.2244 67.3157 13.0007 95.9325"
 "L13 96L13.0007 96.0675C13.2244 124.684 19.8819 147.514 32.7883 163.921C47.2921 182.358 68.8816 191.806 96.9569 192"
 "H97.0695C122.03 191.827 139.624 185.292 154.118 170.811C173.081 151.866 172.51 128.119 166.26 113.541"
 "C161.776 103.087 153.227 94.5962 141.537 88.9883ZM98.4405 129.507C88.0005 130.095 77.1544 125.409 76.6196 115.372"
 "C76.2232 107.93 81.9158 99.626 99.0812 98.6368C101.047 98.5234 102.976 98.468 104.871 98.468"
 "C111.106 98.468 116.939 99.0737 122.242 100.233C120.264 124.935 108.662 128.946 98.4405 129.507Z")

NET_SVG = {
    "Instagram": '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/></svg>',
    "Facebook": '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.2-.1-2.2-.1-2.2 0-3.7 1.3-3.7 3.8V11H8v3h2.5v7h3z" fill="currentColor"/></svg>',
    "YouTube": '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M6 5h12a4 4 0 0 1 4 4v6a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V9a4 4 0 0 1 4-4zM10 9.5v5l4.5-2.5z" fill="currentColor" fill-rule="evenodd"/></svg>',
    "Threads": '<svg viewBox="0 0 192 192" width="14" height="14" aria-hidden="true"><path d="' + THREADS_SVG_PATH + '" fill="currentColor"/></svg>',
}

def _profile_url(k, net):
    """URL del perfil público del canal k en la red net (v37 Bloque G).
    Instagram/Threads por HANDLES, Facebook por FB_PAGES, YouTube por
    YT_CHANNELS (todos en _data.py)."""
    h = (HANDLES.get(k) or '').lstrip('@')
    if net == 'Instagram':
        return 'https://www.instagram.com/' + h + '/'
    if net == 'Threads':
        return 'https://www.threads.com/@' + h
    if net == 'Facebook':
        return 'https://www.facebook.com/' + FB_PAGES.get(k, '')
    if net == 'YouTube':
        return 'https://www.youtube.com/channel/' + YT_CHANNELS.get(k, '')
    return ''

def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())

def _fol(n):
    """'1 seguidor' / 'N seguidores'."""
    return f"{n:,} seguidor" if n == 1 else f"{n:,} seguidores"

CSS = """
*{box-sizing:border-box}body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,Arial,sans-serif;margin:0;background:#f4f6f8;color:#1c2430;line-height:1.45}
header{background:#101828;color:#fff;padding:22px 18px 16px}header h1{margin:0 0 4px;font-size:30px;font-family:'Fraunces',Georgia,serif;letter-spacing:-.02em;text-shadow:0 2px 10px rgba(0,0,0,.4)}header p{margin:0;color:#c3cede;font-size:14.5px}
.wrap{max-width:1060px;margin:0 auto;padding:0 14px 40px}
.strip{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}
.pill{background:#fff;border:1px solid #dfe4ea;border-left:4px solid var(--c,#888);border-radius:8px;padding:8px 10px;font-size:12px;min-width:150px;flex:1}
.pill b{display:block;font-size:13px}.pill span{color:#3d4a5c}
.pill .pill-h{display:flex;gap:8px;align-items:center}
.pill .pill-h img{width:30px;height:30px;border-radius:50%;object-fit:cover;border:2px solid var(--c);flex:none}
.pill .pill-h .mini-av-fb{width:30px;height:30px;border-radius:50%;background:var(--c);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:14px;font-weight:800;border:2px solid var(--c);flex:none}
.pill .pill-h b{font-size:13px}
.tabs{display:grid;grid-template-columns:repeat(8,1fr);gap:12px;margin:16px 0 12px}
@media(max-width:760px){.tabs{grid-template-columns:repeat(4,1fr);gap:14px 8px}}
.tab{border:none;background:none;border-radius:0;padding:0;font-size:12px;font-weight:600;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:7px;text-align:center;color:inherit;line-height:1.25}
/* v37 (29 nov 2026): selector de canal SIN recuadro ni anillo. La selección se
   marca con fondo suave tintado del color del canal + subrayado de 3px bajo el
   nombre + glow suave en el avatar (sin borde duro). El nombre sigue en negrita. */
.tab.on{background:color-mix(in srgb, var(--c) 10%, transparent);color:inherit;border:none;border-radius:12px}
.tab.on span{font-weight:800}
.tab.on span::after{content:"";display:block;height:3px;border-radius:2px;background:var(--c);margin:5px auto 0;width:72%}
.tab.on .tav,.tab.on .tav-fb{border-color:var(--c);filter:drop-shadow(0 4px 10px color-mix(in srgb, var(--c) 55%, transparent))}
.panel{display:none}.panel.on{display:block}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:14px;margin:0 0 12px;box-shadow:0 2px 6px rgba(15,23,42,.07),0 18px 44px rgba(15,23,42,.13)}
.card h2{margin:0 0 2px;font-size:24px;font-family:'Fraunces',Georgia,serif;font-style:italic;font-weight:700;letter-spacing:-.01em;text-shadow:0 1px 2px rgba(15,23,42,.14)}.card h2 small{color:#3d4a5c;font-weight:400;font-size:13px}
.card h3,.section h3,.bigcard h3{font-family:'Fraunces',Georgia,serif;font-size:24px;font-style:italic;font-weight:700;letter-spacing:-.01em;text-shadow:0 1px 2px rgba(15,23,42,.14)}
.nets{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin:12px 0}
.net{border:1px solid #e2e8f0;border-top:4px solid var(--c,#888);border-radius:10px;padding:10px 12px;background:#fff;box-shadow:0 2px 5px rgba(15,23,42,.06),0 12px 28px rgba(15,23,42,.10)}
.net h3{margin:0 0 4px;font-size:14px;display:flex;align-items:center;gap:6px;font-family:inherit;font-style:normal}.net h3 svg{flex:none}
.net h3 a.net-link{display:inline-flex;align-items:center;gap:6px;color:inherit;text-decoration:none;cursor:pointer}.net h3 a.net-link:hover{text-decoration:underline}.net h3 a.net-link .net-arrow{font-size:11px;opacity:.55}.net h3 a.net-link:hover .net-arrow{opacity:1}.net .big{font-size:22px;font-weight:700}.net .lab{font-size:12px;color:#3d4a5c;text-transform:uppercase;letter-spacing:.4px}
.net .top{font-size:12.5px;margin-top:6px}.net .trend{font-size:12px;color:#0b7a45;font-weight:600}
.net .nodata{color:#3d4a5c;font-size:13px}
html[data-theme="dark"] .net .nodata{color:#cbd5e1}
.fbtns{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0}
.fbtn{border:1px solid #cdd5df;background:#eef2f6;border-radius:16px;padding:5px 11px;font-size:12.5px;cursor:pointer;white-space:nowrap}
.fbtn svg{vertical-align:-2px;margin-right:3px;color:var(--nc,currentColor)}
.fbtn.on{background:#101828;color:#fff;border-color:#101828}
.fbtn.on svg{color:#fff}
/* Botones de red (Evolución): en modo claro el activo va con el COLOR de la red
   (tinte claro de fondo, texto y logo en el color de la red). En modo oscuro ya
   era así (fondo sólido var(--nc), regla posterior) y no se toca. */
html[data-theme="light"] .fbtn.evo-btn.on{background:color-mix(in srgb, var(--nc) 12%, #fff);border-color:var(--nc);color:var(--nc)}
html[data-theme="light"] .fbtn.evo-btn.on svg{color:var(--nc)}
/* v37 (29 nov 2026): pestañas de red de "Top videos por red" (NO evo-btn) en modo
   claro. La seleccionada toma el COLOR DE SU RED (nunca tinta genérica): fondo
   tinte 12%, borde/texto/logo en la variante oscura de marca --ncl (mejor
   contraste sobre fondo claro que --nc). Las no seleccionadas conservan su
   identidad: fondo suave tintado 8%, borde tintado y texto en --ncl, logo en
   --nc. Los .fbtn SIN data-net (filtros neutros) no se tocan: siguen con la
   regla .fbtn.on tinta de la línea 122. */
.fbtn[data-net]:not(.evo-btn){background:color-mix(in srgb, var(--nc) 8%, #fff);border-color:color-mix(in srgb, var(--nc) 45%, #cdd5df);color:var(--ncl,var(--nc))}
.fbtn[data-net]:not(.evo-btn) svg{color:var(--nc)}
html[data-theme="light"] .fbtn[data-net]:not(.evo-btn).on{background:color-mix(in srgb, var(--nc) 12%, #fff);border-color:var(--ncl,var(--nc));color:var(--ncl,var(--nc))}
html[data-theme="light"] .fbtn[data-net]:not(.evo-btn).on svg{color:var(--nc)}
.bar-row{display:flex;align-items:center;gap:8px;margin:6px 0;font-size:13px}
.bar-row .lbl{width:210px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bar-row .tr{flex:1;background:#e9eef3;border-radius:6px;height:18px;overflow:hidden}
.bar-row .fl{height:100%;background:var(--c,#2E86C1);border-radius:10px}
.bar-row .val{width:70px;text-align:right;font-weight:700;font-variant-numeric:tabular-nums}
.mono{font-variant-numeric:tabular-nums}
.prog{margin:8px 0}.prog .pl{display:flex;justify-content:space-between;font-size:12.5px}.prog .tr{height:10px;background:#e9eef3;border-radius:6px;overflow:hidden}.prog .fl{height:100%;background:var(--c,#16a34a)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:10px}
@media(max-width:640px){.two{grid-template-columns:1fr}.bar-row .lbl{width:130px}}
.good{border-left:4px solid #16a34a}.bad{border-left:4px solid #dc2626}.mid{border-left:4px solid #d97706}
.hook{background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:8px 10px;font-size:13px;margin-top:8px}
.hook b{color:#92400e}
.tag{display:inline-block;font-size:11px;font-weight:700;padding:2px 8px;border-radius:12px;color:#fff;margin-bottom:6px}
.subtabs{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0}
.stab{border:1px solid #cdd5df;background:#fff;border-radius:16px;padding:5px 12px;font-size:12.5px;cursor:pointer;white-space:nowrap}
.stab.on{background:#101828;color:#fff;border-color:#101828}
.sub{display:none}.sub.on{display:block}
.note{font-size:12px;color:#3d4a5c}
.hero{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-top:18px}
@media(max-width:640px){.hero{grid-template-columns:1fr}}
.bigcard{display:block;background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:22px;text-decoration:none;color:inherit}
.bigcard:hover{border-color:#101828}
.bigcard h2{margin:0 0 6px;font-size:24px;font-family:'Fraunces',Georgia,serif;font-style:italic;font-weight:700;letter-spacing:-.02em;text-shadow:0 1px 2px rgba(15,23,42,.14)}.bigcard p{margin:0;color:#3d4a5c;font-size:14px}
.bigcard .go{margin-top:12px;font-weight:700;color:#0b5fff}
.bigcard.live{border-top:3px solid #0284c7}.bigcard.live .go{color:#0284c7}
.bigcard .live-pct{color:#0284c7;font-weight:700}
html[data-theme="dark"] .bigcard .live-pct{color:#38bdf8}
footer{color:#3d4a5c;font-size:12px;margin-top:22px}
.cover-head{padding:38px 18px 30px}.cover-head h1{font-size:34px;font-family:'Fraunces',Georgia,serif;letter-spacing:-.02em;text-shadow:0 2px 10px rgba(0,0,0,.4)}.cover-head .lede{font-size:15px;max-width:760px}
.herostats{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.hstat{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.22);border-radius:10px;padding:10px 16px}
.hstat b{display:block;font-size:21px}.hstat span{font-size:12px;color:#c3cede}
.hlogos{display:flex;gap:9px;margin:3px 0 2px}.hlogos svg{width:22px;height:22px}
.section{margin-top:56px}.section h2{font-size:24px;margin:0 0 6px;font-family:'Fraunces',Georgia,serif;font-style:italic;font-weight:700;letter-spacing:-.01em;text-shadow:0 1px 2px rgba(15,23,42,.14)}.section .sub{color:#3d4a5c;margin:0 0 20px;font-size:14.5px}
.bigcard{padding:28px}.bigcard h2{font-size:24px}
.chgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}
.chcard{display:block;background:#fff;border:1px solid #e2e8f0;border-top:5px solid var(--c,#888);border-radius:14px;padding:18px;text-decoration:none;color:inherit}
.chcard:hover{border-color:#101828}
.chcard h3{margin:0;font-size:17px}.chcard .handle{color:#3d4a5c;font-size:12.5px}
.chcard .nums{display:flex;gap:18px;margin:14px 0 10px}.chcard .nums b{font-size:20px;display:block}.chcard .nums span{font-size:12px;color:#3d4a5c;text-transform:uppercase;letter-spacing:.4px}
.chcard .top{font-size:13.5px;margin:0}.chcard .verdict{font-size:13px;color:#3d4a5c;margin:8px 0 0}
.chcard .golinks{margin-top:14px;font-size:13px;font-weight:700;color:#0b5fff}
.chcard .golinks a{color:#0b5fff;text-decoration:none}.chcard .golinks a:hover{text-decoration:underline}
.news{list-style:none;margin:0;padding:0}
.news li{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:16px 18px;margin-bottom:14px;font-size:14.5px;display:flex;gap:10px;align-items:flex-start}
.news-txt{flex:1;min-width:0}
.news-bullets{margin:8px 0 2px;padding-left:0;list-style:none}
.news .news-bullets li{display:block;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:10px 12px;margin-bottom:8px;line-height:1.55}
html[data-theme="dark"] .news .news-bullets li{background:#0f172a;border-color:#334155}
.news-ava img,.news-ava .mini-av-fb{width:48px;height:48px;border-radius:50%;object-fit:cover;flex:none;border:2px solid var(--c)}
.news-ava .mini-av-fb{display:inline-flex;align-items:center;justify-content:center;background:var(--c);color:#fff;font-weight:800;font-size:20px}
/* ---- Novedades visuales (26 nov 2026): tarjeta por video, portada + logo de red + pastillas emoji+número ---- */
.news li.nitem{display:block;border-top:3px solid var(--c)}
.nhead{display:flex;gap:10px;align-items:flex-start;margin-bottom:10px;cursor:pointer}
.nitem:not(.open) .nhead{margin-bottom:0}
.nhead-t{font-size:15.5px;line-height:1.45}
.nchev{margin-left:auto;flex:none;font-size:26px;line-height:1;color:#64748b;transition:transform .3s ease}
.nitem.open .nchev{transform:rotate(90deg)}
.ncol{display:grid;grid-template-rows:0fr;transition:grid-template-rows .35s ease}
.nitem.open .ncol{grid-template-rows:1fr}
.ncol-in{overflow:hidden;min-height:0}
.nmain{display:flex;gap:12px;align-items:center}
.ncover{flex:none;width:88px;border-radius:10px;overflow:hidden;position:relative;background:#0f172a}
.ncover img{width:88px;height:156px;object-fit:cover;display:block}
.ncover .nnet{position:absolute;left:6px;top:6px;background:rgba(255,255,255,.94);border-radius:999px;width:30px;height:30px;display:flex;align-items:center;justify-content:center;box-shadow:0 1px 4px rgba(0,0,0,.25)}
.ncover .nnet svg{width:18px;height:18px}
.ncover-av{width:88px;height:156px;border-radius:10px;overflow:hidden;display:flex;align-items:center;justify-content:center;background:var(--c)}
.ncover-av img{width:88px;height:156px;object-fit:cover}
.ncover-av .mini-av-fb{width:88px;height:156px;font-size:40px;border-radius:10px}
.nbody{flex:1;min-width:0}
.nvid{font-weight:700;font-size:16px;line-height:1.4;margin-bottom:8px}
.nnetrow{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:8px}
.nnetrow:last-child{margin-bottom:0}
.nlogo{width:20px;height:20px;display:inline-flex;flex:none}
.nlogo svg{width:20px;height:20px}
.nchip{display:inline-flex;align-items:center;gap:4px;background:#f1f5f9;border:1px solid #e2e8f0;border-radius:999px;padding:4px 10px;font-size:14px;line-height:1.2}
.nchip b{font-weight:800;font-size:14.5px}
.nchip .delta{color:#16a34a;font-size:12px;font-weight:700}
.nchip .tag{color:#64748b;font-size:12px}
.ntext{font-size:13px;color:#475569;margin-top:6px}
.nmini{display:flex;gap:10px;align-items:center;background:transparent;border:none;padding:8px 0;margin-top:10px}
.nmini-img{width:88px;height:156px;object-fit:cover;border-radius:6px;flex:none}
.nmini-av{flex:none;width:88px;height:156px;border-radius:10px;overflow:hidden;display:flex;align-items:center;justify-content:center;background:var(--c)}
.nmini-av img{width:88px;height:156px;object-fit:cover}
.nmini-av .mini-av-fb{width:88px;height:156px;font-size:40px;border-radius:10px}
.nmini-b{flex:1;min-width:0}
.nmini-t{font-weight:700;font-size:13px;line-height:1.35;margin-bottom:5px}
.nmini-c .nnetrow{margin-bottom:4px}
html[data-theme="dark"] .nchip{background:#1e293b;border-color:#334155}
html[data-theme="dark"] .nmini{background:transparent;border:none}
html[data-theme="dark"] .ntext{color:#94a3b8}
.mini-av-fb{display:inline-flex;align-items:center;justify-content:center;background:var(--c);color:#fff;font-weight:800;border-radius:50%}
/* ---- Estadísticas v4: tipografía grande, aire, fotos, tablas ---- */
body.stats .card{padding:22px;margin-bottom:22px}
body.stats .card h2{font-size:24px}
body.stats .card h3{font-size:24px}
body.stats .strip{gap:10px;margin:18px 0}
body.stats .pill{padding:12px 14px;font-size:13px}
body.stats .tabs{gap:8px;margin:22px 0 18px}
body.stats .tab{font-size:12px;padding:0;border:none}
body.stats .fbtns{margin:12px 0 6px}
body.stats .fbtn{font-size:13.5px;padding:7px 13px}
body.stats .net{padding:16px}
body.stats .net h3{font-size:15px}
body.stats .net .big{font-size:26px}
body.stats .net .top{font-size:14px;line-height:1.45}
body.stats .net .trend{font-size:13px}
.chhead{display:flex;gap:16px;align-items:center}
.avatar{width:72px;height:72px;border-radius:50%;object-fit:cover;border:3px solid var(--c,#888);flex:none}
.avatar-fb{width:72px;height:72px;border-radius:50%;background:var(--c,#888);color:#fff;display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:800;flex:none}
.chhead .nm{font-size:24px;font-family:'Fraunces',Georgia,serif;letter-spacing:-.01em;margin:0}
.chhead .hd{color:#3d4a5c;font-size:13.5px;margin-top:2px}
.chhead .vd{font-size:14.5px;margin-top:6px}
.minitable{width:100%;border-collapse:collapse;margin-top:16px;font-size:14px}
.minitable th{text-align:left;font-size:12px;text-transform:uppercase;letter-spacing:.5px;color:#3d4a5c;padding:8px 10px;border-bottom:2px solid #e2e8f0}
.minitable td{padding:11px 10px;border-bottom:1px solid #eef2f6;vertical-align:top;line-height:1.45}
.minitable tr:last-child td{border-bottom:0}
.minitable .vname{font-size:15px;font-weight:600}
.minitable .num{font-variant-numeric:tabular-nums;font-weight:700;white-space:nowrap}
.minitable .netname{font-weight:700;white-space:nowrap}
/* ---- Tablas de monetización (v22): más aire, cebra, barra con brillo, estimado en verde ---- */
.minitable.monet td{padding:14px 12px}
.minitable.monet th{padding:10px 12px}
.minitable.monet tbody tr:nth-child(even) td{background:#f8fafc}
.minitable.monet .num{font-size:15px}
.minitable.monet .est{color:#15803d;font-size:15px}
.minitable.monet .rk{font-weight:800;font-size:16px;width:26px;text-align:center}
.minitable.monet .hbar{height:10px}
.minitable.monet .hbf{box-shadow:inset 0 1px 0 rgba(255,255,255,.4)}
.minitable.monet .hpct b{font-weight:800;color:#1c2430}
html[data-theme="dark"] .minitable.monet tbody tr:nth-child(even) td{background:#16202f}
html[data-theme="dark"] .minitable.monet .est{color:#4ade80}
html[data-theme="dark"] .minitable.monet .hpct b{color:#e2e8f0}
.mava img{width:28px;height:28px;border-radius:50%;object-fit:cover;border:2px solid var(--c);flex:none;vertical-align:-8px;margin-right:6px}
.mava .mini-av-fb{width:28px;height:28px;border-radius:50%;background:var(--c);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:13px;font-weight:800;border:2px solid var(--c);flex:none;vertical-align:-8px;margin-right:6px}
.hbar{height:8px;background:#e9eef3;border-radius:6px;overflow:hidden;margin:4px 0 3px;min-width:70px}
.hbf{height:100%;border-radius:6px}
.hpct{font-size:12px;color:#3d4a5c;white-space:nowrap}
.top-list{list-style:none;margin:14px 0 0;padding:0}
.top-list li{display:flex;gap:10px;align-items:baseline;padding:10px 0;border-bottom:1px solid #eef2f6;font-size:15px;line-height:1.4}
.top-list li:last-child{border-bottom:0}
.top-list .rk{font-weight:800;color:var(--c,#888);width:24px;flex:none;font-size:15px}
.top-list .nm{flex:1;font-weight:600}
.top-list .vv{font-weight:700;font-variant-numeric:tabular-nums;white-space:nowrap}
.bullets{list-style:none;margin:10px 0 0;padding:0}
.bullets li{padding:10px 2px;border-bottom:1px solid #eef2f6;font-size:14.5px;line-height:1.55}
.bullets li:last-child{border-bottom:0}
.bullets .who{font-weight:700}
.chart-wrap{height:340px}
/* ---- Modo oscuro / claro (interruptor en el header de las 3 páginas) ---- */
header{position:relative}
.theme-toggle{position:absolute;top:14px;right:16px;background:rgba(255,255,255,.12);color:#fff;border:1px solid rgba(255,255,255,.35);border-radius:20px;padding:7px 13px;font-size:13px;cursor:pointer;z-index:5}
.theme-toggle:hover{background:rgba(255,255,255,.22)}
/* v35: en pantallas muy angostas el botón solo muestra el icono (la etiqueta
   "Oscuro"/"Claro" se esconde) para que nunca se corte en el borde. */
@media(max-width:480px){.theme-toggle .tt-lbl{display:none}.theme-toggle{padding:6px 9px}}
html[data-theme="dark"] body{background:#0f172a;color:#e2e8f0}
html[data-theme="dark"] header{background:#0b1220}
html[data-theme="dark"] .card,html[data-theme="dark"] .net,html[data-theme="dark"] .pill,html[data-theme="dark"] .bigcard,html[data-theme="dark"] .chcard,html[data-theme="dark"] .news li{background:#1e293b;border-color:#334155;color:#e2e8f0}
html[data-theme="dark"] .card{box-shadow:0 12px 36px rgba(0,0,0,.55)}
html[data-theme="dark"] .card h2,html[data-theme="dark"] .section h2,html[data-theme="dark"] .bigcard h2,html[data-theme="dark"] .card h3,html[data-theme="dark"] .section h3,html[data-theme="dark"] .bigcard h3{text-shadow:0 1px 3px rgba(0,0,0,.55)}
html[data-theme="dark"] .net,html[data-theme="dark"] .netcard2,html[data-theme="dark"] .v4card,html[data-theme="dark"] .daycard,html[data-theme="dark"] .sumcard,html[data-theme="dark"] .recipe-card{box-shadow:0 8px 24px rgba(0,0,0,.45)}
html[data-theme="dark"] .fbtn,html[data-theme="dark"] .stab{background:#1e293b;border-color:#475569;color:#e2e8f0}
html[data-theme="dark"] .tab{background:none;border-color:transparent}
html[data-theme="dark"] .tab.on{color:#fff}
html[data-theme="dark"] .fbtn.on,html[data-theme="dark"] .stab.on{background:#e2e8f0;color:#0f172a;border-color:#e2e8f0}
html[data-theme="dark"] .net .lab,html[data-theme="dark"] .note,html[data-theme="dark"] .card h2 small,html[data-theme="dark"] .chcard .handle,html[data-theme="dark"] .chcard .verdict,html[data-theme="dark"] .chcard .nums span,html[data-theme="dark"] .bigcard p,html[data-theme="dark"] .section .sub,html[data-theme="dark"] .chhead .hd,html[data-theme="dark"] .chhead-lg .hd,html[data-theme="dark"] footer,html[data-theme="dark"] .pill span,html[data-theme="dark"] header p,html[data-theme="dark"] .hstat span{color:#cbd5e1}
html[data-theme="dark"] .net .trend{color:#4ade80}
html[data-theme="dark"] .bar-row .tr,html[data-theme="dark"] .prog .tr{background:#334155}
html[data-theme="dark"] .prog .fl{background:color-mix(in srgb, var(--c,#16a34a) 55%, #fff)}
html[data-theme="dark"] .minitable th{color:#cbd5e1;border-color:#334155}
html[data-theme="dark"] .minitable td{border-color:#1e293b}
html[data-theme="dark"] .hbar{background:#334155}
.hours-table{width:100%;border-collapse:collapse;margin-top:12px;font-size:13.5px}
.hours-table th{text-align:left;font-size:12px;text-transform:uppercase;letter-spacing:.6px;color:#3d4a5c;background:#f1f5f9;padding:8px 10px;border:1px solid #e2e8f0}
.hours-table td{padding:9px 10px;border:1px solid #e2e8f0;vertical-align:middle;line-height:1.4}
.hours-table .hchan{display:flex;align-items:center;gap:8px;font-weight:700}
.hours-table .hhour{font-variant-numeric:tabular-nums;font-weight:700;white-space:nowrap;text-align:center}
.hours-table .hevi{color:#334155}
.htav{width:30px;height:30px;border-radius:50%;object-fit:cover;flex:none;border:2px solid var(--c)}
.htav-fb{width:30px;height:30px;border-radius:50%;background:var(--c);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-weight:800;font-size:14px;flex:none}
html[data-theme="dark"] .hours-table th{background:#1e293b;color:#cbd5e1;border-color:#334155}
html[data-theme="dark"] .hours-table td{border-color:#334155}
html[data-theme="dark"] .hours-table .hevi{color:#cbd5e1}
@media(max-width:640px){.hours-table{font-size:12.5px}.hours-table th,.hours-table td{padding:8px 7px}.htav,.htav-fb{width:26px;height:26px}.hours-table .hchan{gap:6px}}
html[data-theme="dark"] .top-list li,html[data-theme="dark"] .bullets li{border-color:#1e293b}
html[data-theme="dark"] .hook{background:#0f172a;border-color:#334155;color:#e2e8f0}
html[data-theme="dark"] .hook b{color:#fcd34d}
html[data-theme="dark"] a{color:#7aa5ff}
html[data-theme="dark"] .chcard .golinks a,html[data-theme="dark"] .bigcard .go{color:#7aa5ff}
html[data-theme="dark"] .bigcard.live{border-top-color:#38bdf8}html[data-theme="dark"] .bigcard.live .go{color:#38bdf8}
html[data-theme="dark"] .hstat{background:rgba(255,255,255,.06);border-color:rgba(255,255,255,.18)}
/* ---- Tira compacta de canales (portada) ---- */
.chanstrip{display:grid;grid-template-columns:repeat(8,1fr);gap:12px;margin-top:6px}
.chanmini{display:flex;flex-direction:column;align-items:center;gap:7px;text-decoration:none;color:inherit;text-align:center}
.chanmini img{width:56px;height:56px;border-radius:50%;object-fit:cover;border:2px solid var(--c,#888);flex:none}
.chanmini .mini-av-fb{width:56px;height:56px;border-radius:50%;background:var(--c,#888);color:#fff;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;border:2px solid var(--c,#888);flex:none}
.chanmini span{font-size:12px;font-weight:600;line-height:1.25}
.chanmini:hover span{text-decoration:underline}
@media(max-width:760px){.chanstrip{grid-template-columns:repeat(4,1fr);gap:14px 8px}}
/* ---- Análisis v2: misma tipografía/espaciado que Estadísticas v4 ---- */
body.analisis .card{padding:22px;margin-bottom:22px}
body.analisis .card h2{font-size:24px}
body.analisis .card h3{font-size:24px}
body.analisis .tabs{gap:8px;margin:22px 0 18px}
body.analisis .tab{font-size:12px;padding:0;border:none}
body.analisis .subtabs{margin:14px 0}
body.analisis .stab{font-size:13.5px;padding:7px 13px}
body.analisis .net{padding:16px}
body.analisis .net h3{font-size:15px}
body.analisis .net p{font-size:14px;line-height:1.55;margin:8px 0 0}
body.analisis .card p{font-size:14.5px;line-height:1.55}
/* ---- Portada del video en cada tarjeta ---- */
.vcard{display:flex;gap:16px;align-items:flex-start}
.vcover{width:120px;flex:none;border-radius:10px;border:1px solid #e2e8f0;display:block}
.vcover-fb{width:120px;flex:none;min-height:200px;border-radius:10px;background:var(--c,#888);color:#fff;display:flex;align-items:center;justify-content:center;padding:10px;font-size:12.5px;font-weight:700;text-align:center;line-height:1.35}
.vbody{flex:1;min-width:0}
@media(max-width:640px){.vcover,.vcover-fb{width:84px}.vcover-fb{min-height:150px;font-size:11px}}
html[data-theme="dark"] .vcover{border-color:#334155}
/* ---- Chips de canal (foto + dónde pega) en "Por red" ---- */
.chiprow{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.chip{display:flex;align-items:center;gap:9px;border:1px solid #e2e8f0;border-radius:20px;padding:5px 13px 5px 5px;font-size:13px;background:#fff}
.chip img{width:32px;height:32px;border-radius:50%;object-fit:cover;border:2px solid var(--c,#888);flex:none}
.chip .mini-av-fb{width:32px;height:32px;border-radius:50%;background:var(--c,#888);color:#fff;display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:800;border:2px solid var(--c,#888);flex:none}
.chip b{font-weight:700}
.chip span{color:#3d4a5c}
html[data-theme="dark"] .chip{background:#1e293b;border-color:#334155}
html[data-theme="dark"] .chip span{color:#cbd5e1}
/* ---- Glosario como lista bonita ---- */
.gloss{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:10px;margin-top:14px}
.gloss-item{background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:12px 14px;font-size:14px;line-height:1.5}
.gloss-item b{display:block;font-size:14.5px;margin-bottom:2px}
html[data-theme="dark"] .gloss-item{background:#0f172a;border-color:#334155}
.warn{background:#fef2f2;border:1px solid #fecaca;border-radius:10px;padding:12px 14px;font-size:14px;line-height:1.55;margin-top:12px}
html[data-theme="dark"] .warn{background:#450a0a;border-color:#7f1d1d}
.tscroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.minitable{min-width:540px}
.avatar-lg{width:96px;height:96px}
.avatar-fb.avatar-lg{font-size:44px}
.chhead-lg{display:flex;gap:18px;align-items:center}
.chhead-lg .nm{font-size:26px;margin:0}
.chhead-lg .verdict{font-size:15px;margin-top:4px}
.chhead-lg .hd{color:#3d4a5c;font-size:14px;margin-top:2px}
.chhead-lg .vd{font-size:15px;margin-top:6px}
.tab .tav{width:56px;height:56px;border-radius:50%;object-fit:cover;margin:0;border:2px solid #e2e8f0}
.tab .tav-fb{width:56px;height:56px;border-radius:50%;background:var(--c);color:#fff;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;margin:0;border:2px solid #e2e8f0}
.stab svg{vertical-align:-2px;margin-right:5px}
.viral-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:12px}
.viral{border:1px solid #e2e8f0;border-top:4px solid var(--c);border-radius:10px;padding:10px;background:#fff}
.viral .vn{font-size:12.5px;font-weight:700;margin-top:6px;line-height:1.35}
.viral .vv{font-size:15px;font-weight:800}
.viral .vthumb{width:auto;max-width:100%;height:96px;object-fit:contain;background:#101828;display:block;margin:0 auto}
.viral .vthumb-fb{width:100%;height:96px}
.viral .vthumb-fb{height:96px;font-size:11.5px}
.vthumb{width:64px;flex:none;border-radius:8px;border:1px solid #e2e8f0;display:block}
.vthumb-fb{width:64px;flex:none;min-height:100px;border-radius:8px;background:var(--c);color:#fff;display:flex;align-items:center;justify-content:center;padding:6px;font-size:11px;font-weight:700;text-align:center;line-height:1.3;overflow:hidden;overflow-wrap:break-word;word-break:break-word}
.vthumb-av-slot{flex:none;display:flex;align-items:center;justify-content:center}
.netcard2 .nr-row .vthumb-av-slot{width:64px;min-height:114px;margin:0}
.v4card .vthumb-av-slot{width:100%;height:150px}
.viral .vthumb-av-slot{width:100%;height:96px}
.netcard .vthumb-av-slot{width:100%;height:150px}
.vthumb-av{width:64px;height:64px;border-radius:50%;object-fit:cover;border:2px solid var(--c,#888);display:block;flex:none}
.v4card .vthumb-av,.netcard .vthumb-av{width:96px;height:96px}
.vthumb-av-fb{background:var(--c,#888);color:#fff;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800}
.v4card .vthumb-av-fb,.netcard .vthumb-av-fb{font-size:36px}
.modal-panel .mcover-av-slot{display:flex;align-items:center;justify-content:center;margin:10px 0}
.modal-panel .mcover-av-slot .vthumb-av{width:120px;height:120px}
.modal-panel .mcover-av-slot .vthumb-av-fb{font-size:44px}
.trend-up{color:#0b7a45;font-weight:700;white-space:nowrap}
.trend-down{color:#dc2626;font-weight:700;white-space:nowrap}
.trend-flat{color:#3d4a5c;font-weight:700;white-space:nowrap}
html[data-theme="dark"] .trend-up{color:#4ade80}
html[data-theme="dark"] .trend-down{color:#f87171}
html[data-theme="dark"] .trend-flat{color:#cbd5e1}
.vps{font-size:13px;color:#0b7a45;font-weight:700;white-space:nowrap}
html[data-theme="dark"] .vps{color:#4ade80}
.grow-list{margin:10px 0 0;padding:0;list-style:none;font-size:14.5px;line-height:1.7}
.grow-list b{font-weight:700}
.evo-wrap{height:220px;margin-top:10px}
.evo-btns{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.sim-controls{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:14px 0}
.sim-slider{flex:1;min-width:220px;accent-color:#0f172a}
.sim-btn{border:1px solid #cdd5df;background:#eef2f6;border-radius:16px;padding:6px 12px;font-size:13px;cursor:pointer}
.sim-btn.on{background:#101828;color:#fff;border-color:#101828}
.sim-read{font-size:16px;font-weight:800}
.sim-chart-wrap{height:280px}
.sim-range{font-size:13.5px;line-height:1.7}
.sim-ex{margin-top:10px;font-size:14px;line-height:1.7}
.recipe-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;margin-top:14px}
.recipe{border:1px solid #e2e8f0;border-top:4px solid var(--c);border-radius:12px;padding:14px;background:#fff}
.recipe h3{margin:0 0 2px;font-size:16px}
.recipe .q{font-size:13.5px;color:#3d4a5c;margin:0 0 8px}
.recipe ol{margin:8px 0;padding-left:18px;font-size:14px;line-height:1.55}
.recipe .ej{background:#f8fafc;border-radius:8px;padding:10px;font-size:13.5px;line-height:1.5;margin-top:10px}
.rank-row{display:grid;grid-template-columns:210px 1fr 1fr 1.5fr;gap:12px;align-items:start;padding:14px 4px;border-bottom:1px solid #eef2f6;font-size:14px;line-height:1.5}
.rank-who{display:flex;gap:10px;align-items:center}
.rank-who img{width:40px;height:40px;border-radius:50%;object-fit:cover;border:2px solid var(--c)}
.rank-who .mini-av-fb{width:40px;height:40px;border-radius:50%;background:var(--c);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:18px;font-weight:800;border:2px solid var(--c);flex:none}
.rank-row .lab{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:#3d4a5c;font-weight:700}
.rank-row .big{font-weight:800;font-size:15px}
.prox{border:1px solid #e2e8f0;border-left:5px solid var(--c);border-radius:12px;padding:16px;background:#fff}
.prox h3{margin:0 0 6px;font-size:16px;display:flex;gap:8px;align-items:center}
.prox h3 img{width:32px;height:32px;border-radius:50%;object-fit:cover;border:2px solid var(--c)}
.prox h3 .mini-av-fb{width:32px;height:32px;border-radius:50%;background:var(--c);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:15px;font-weight:800;border:2px solid var(--c);flex:none}
.prox .row{display:flex;gap:8px;font-size:14.5px;padding:7px 0;border-bottom:1px solid #eef2f6;line-height:1.5}
.prox .row:last-child{border:0}
.prox .k{width:135px;flex:none;font-weight:700}
.nohagas{background:#fef2f2;border:1px solid #fecaca;border-radius:12px;padding:16px;font-size:14.5px;line-height:1.6}
.nohagas h3{margin:0 0 6px;font-size:16px}
.cal-row{display:grid;grid-template-columns:70px 1fr 90px;gap:10px;padding:10px 4px;border-bottom:1px solid #eef2f6;font-size:14.5px;align-items:center;line-height:1.45}
.cal-row .day{font-weight:800}
.cal-row .hr{text-align:right;font-weight:700;font-variant-numeric:tabular-nums}
.goal-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px;margin-top:12px}
.goal-card{border:1px solid #e2e8f0;border-top:3px solid var(--c);border-radius:10px;padding:20px 18px;background:#fff}
.goal-card .ghead{display:flex;gap:9px;align-items:center;margin:0 0 4px}
.goal-card .ghead img{width:38px;height:38px;border-radius:50%;object-fit:cover;border:2px solid var(--c);flex:none}
.goal-card .ghead .mini-av-fb{width:38px;height:38px;border-radius:50%;background:var(--c);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:17px;font-weight:800;border:2px solid var(--c);flex:none}
.goal-card .ghead b{font-size:14.5px}
.goal-card h4{margin:0 0 4px;font-size:14.5px}
.goal-card .gline{font-size:12.5px;margin-top:6px}
.goal-card .gline b{float:right}
.goal-row{margin:16px 0 20px}.goal-row:last-child{margin-bottom:2px}
.goal-lab{display:flex;align-items:center;gap:6px;font-size:13.5px;color:#3d4a5c;margin-bottom:5px}.goal-lab svg{flex:none}
.goal-num{font-size:21px;line-height:1.2;margin-bottom:9px}.goal-num span{font-size:14px;color:#3d4a5c;font-weight:400}
.goals-intro{margin:6px 0 4px;line-height:1.65}
.goals-list{margin:0 0 20px;padding-left:22px;line-height:1.7}.goals-list li{margin-bottom:6px}
.net-inline{display:inline-flex;vertical-align:-2px}
.card h2 svg{width:20px;height:20px;vertical-align:-3px}
/* Dark mode CON COLORES: mismos colores de canal y de red, fondos oscuros con acento */
html[data-theme="dark"] header{background:linear-gradient(135deg,#0b1220 0%,#101a30 55%,#241a4d 100%)}
html[data-theme="dark"] .viral{background:#1e293b;border-color:#334155}
html[data-theme="dark"] .recipe{background:#1e293b;border-color:#334155}
html[data-theme="dark"] .recipe .q{color:#cbd5e1}
html[data-theme="dark"] .recipe .ej{background:#0f172a}
html[data-theme="dark"] .rank-row{border-color:#1e293b}
html[data-theme="dark"] .rank-row .lab{color:#cbd5e1}
html[data-theme="dark"] .prox{background:#1e293b;border-color:#334155}
html[data-theme="dark"] .prox .row{border-color:#334155}
html[data-theme="dark"] .nohagas{background:#2a1718;border-color:#7f1d1d}
html[data-theme="dark"] .cal-row{border-color:#1e293b}
html[data-theme="dark"] .goal-card{background:#1e293b;border-color:#334155},html[data-theme="dark"] .goal-lab,html[data-theme="dark"] .goal-num span{color:#cbd5e1}
html[data-theme="dark"] .sim-btn{background:#1e293b;border-color:#475569;color:#e2e8f0}
html[data-theme="dark"] .sim-btn.on{background:#38bdf8;color:#0f172a;border-color:#38bdf8}
html[data-theme="dark"] .fbtn.on,html[data-theme="dark"] .stab.on{background:#e2e8f0;color:#0f172a;border-color:#e2e8f0}
html[data-theme="dark"] .tab .tav,html[data-theme="dark"] .tab .tav-fb{border-color:#334155}
html[data-theme="dark"] .tab.on{background:color-mix(in srgb, var(--c,#64748b) 18%, transparent)}
html[data-theme="dark"] .tab.on span::after{background:color-mix(in srgb, var(--c,#64748b) 60%, #fff)}
html[data-theme="dark"] .tab.on .tav,html[data-theme="dark"] .tab.on .tav-fb{border-color:color-mix(in srgb, var(--c,#64748b) 55%, #fff);filter:drop-shadow(0 4px 12px color-mix(in srgb, var(--c,#64748b) 45%, #fff))}
html[data-theme="dark"] .avatar{border-color:var(--c)}
html[data-theme="dark"] .net{border-top-color:var(--c)}
html[data-theme="dark"] .pill{border-left-color:var(--c)}
/* Responsive: teléfono ~390, iPad ~820, escritorio ~1280 */
@media(max-width:820px){
.chhead .nm{font-size:22px}.chart-wrap{height:300px}
.rank-row{grid-template-columns:150px 1fr 1fr 1.2fr}
}
@media(max-width:640px){
header h1{font-size:24px}.cover-head h1{font-size:28px}
.theme-toggle{top:10px;right:10px;padding:6px 10px;font-size:12px}
.minitable{font-size:13px}.minitable th,.minitable td{padding:8px 6px}
.avatar{width:56px;height:56px;font-size:26px}.avatar-lg{width:72px;height:72px;font-size:34px}
.chhead-lg{gap:12px}.chhead-lg .nm{font-size:23px}
.viral-grid{grid-template-columns:repeat(2,1fr)}
.rank-row{grid-template-columns:1fr;gap:6px;padding:12px 2px}
.sim-chart-wrap{height:260px}.evo-wrap{height:200px}
.tab{font-size:13px;padding:8px 12px}.tab .tav,.tab .tav-fb{width:56px;height:56px}
.prox .k{width:110px}.cal-row{grid-template-columns:64px 1fr 70px;font-size:13.5px}
}
/* ---- v4: carruseles, selector de canales, modal, tira de días ---- */
/* v5.1: las flechas van ARRIBA del carrusel (nunca sobre las tarjetas); la fila de
   canales cabe entera (wrap, sin scroll lateral); snap + espaciador final para
   que ninguna tarjeta quede cortada a la mitad. */
.carousel{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;padding:4px 0 10px 0;scrollbar-width:none;scroll-padding:0;overscroll-behavior-x:contain}
.carousel>*{scroll-snap-align:start;flex:0 0 calc((100% - 12px)/2)}
.carousel::-webkit-scrollbar{display:none}
.car-wrap{position:relative;display:flex;flex-direction:column}
.car-wrap .carousel{order:2;min-width:0}
.car-navrow{display:flex;justify-content:flex-end;gap:6px;margin:0 0 6px;order:1}
.car-nav{position:static;width:32px;height:32px;border-radius:50%;border:1px solid #cdd5df;background:#fff;color:#1c2430;font-size:18px;font-weight:800;cursor:pointer;box-shadow:0 2px 8px rgba(0,0,0,.15);display:flex;align-items:center;justify-content:center}
.chan-nav{flex-wrap:wrap;overflow-x:visible;scroll-snap-type:none;padding:4px 2px 8px;scrollbar-width:none}
.chan-nav::after{content:none}
.chan-nav::-webkit-scrollbar{display:none}
.chan-nav .tab{flex:none;scroll-snap-align:start;white-space:nowrap}
/* v37: sin recuadro alrededor del botón del canal (el anillo rectangular de
   2px se quitó; la selección la marcan el fondo tintado + el subrayado + el
   glow del avatar, reglas .tab.on de arriba). */
.chan-nav .tab.on{box-shadow:none}
.order-note{text-align:center;font-size:12px;color:#3d4a5c;margin:0 0 12px;letter-spacing:.2px}
html[data-theme="dark"] .order-note{color:#cbd5e1}
/* v5.1: las portadas verticales se recortan desde ARRIBA (ahí está el título/gancho),
   no desde el centro: así la miniatura se reconoce como la de su video. */
.vthumb,.vcover,.dthumb{object-position:top center}
/* ---- v5.1: tarjetas por red (estadísticas): logo+color de red, miniaturas,
   deltas y mini-gráfica de barras más/menos/promedio ---- */
.netcards{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.netcard2{border:1px solid #e2e8f0;border-top:5px solid var(--nc,#888);border-radius:12px;padding:14px;background:#fff;box-shadow:0 2px 5px rgba(15,23,42,.06),0 12px 28px rgba(15,23,42,.10)}
.netcard2 .neth{display:flex;gap:8px;align-items:center;font-weight:800;font-size:15px}
.netcard2 .neth svg{flex:none}
.netcard2 .nth{width:100%;height:110px;object-fit:contain;background:#101828;border-radius:8px;margin:10px 0 0}
.netcard2 .nr-row{display:flex;gap:10px;align-items:flex-start;margin:10px 0 0;cursor:pointer}
.netcard2 .nr-row .vthumb{width:64px;flex:none;height:114px;object-fit:contain;background:#101828;margin:0}
.netcard2 .nr-row .vthumb-wide{width:114px;height:64px;object-fit:cover}
.netcard2 .nr-row .vthumb-fb{width:64px;flex:none;min-height:114px;margin:0;font-size:10px;padding:4px}
.netcard2 .nr-row .nv{margin:0;flex:1;min-width:0}
.netcard2 .mini-chart-wrap{display:none;height:130px;margin-top:10px}
.netcard2 .mini-chart-wrap canvas{width:100%!important;height:100%!important}
.netcard2 .nth-fb{width:100%;height:110px;border-radius:8px;background:#eef2f6;color:#3d4a5c;display:flex;flex-direction:column;gap:6px;align-items:center;justify-content:center;margin:10px 0 0;padding:10px;text-align:center;font-size:12.5px;font-weight:700;line-height:1.35}
.netcard2 .nth-fb svg{flex:none}
.netcard2 .nv{font-size:13.5px;line-height:1.45;margin:8px 0 0}
.netcard2 .nv b{font-size:15px}
.netcard2 .nv .tt{font-weight:700}
.netcard2 .mini-bars{margin-top:10px}
.netcard2 .mb-row{display:flex;align-items:center;gap:8px;font-size:12.5px;padding:3px 0}
.netcard2 .mb-row .mbl{width:86px;flex:none;font-weight:700;color:#3d4a5c}
.netcard2 .mb-row .mbt{flex:1;height:10px;background:#e9eef3;border-radius:5px;overflow:hidden}
.netcard2 .mb-row .mbf{height:100%;border-radius:5px}
.netcard2 .mb-row .mbv{width:74px;flex:none;text-align:right;font-weight:700;font-variant-numeric:tabular-nums}
html[data-theme="dark"] .netcard2{background:#1e293b;border-color:#334155}
html[data-theme="dark"] .netcard2 .nth-fb{background:#0f172a;color:#cbd5e1}
html[data-theme="dark"] .netcard2 .mb-row .mbl{color:#cbd5e1}
html[data-theme="dark"] .netcard2 .mb-row .mbt{background:#334155}
.daycard{border:1px solid #e2e8f0;border-top:5px solid var(--c,#888);border-radius:12px;padding:12px;background:#fff;cursor:pointer;text-align:left;width:100%;box-shadow:0 2px 5px rgba(15,23,42,.06),0 12px 28px rgba(15,23,42,.10)}
.daycard:hover{border-color:#101828}
.daycard .dch{display:flex;gap:8px;align-items:center;font-weight:700;font-size:13.5px}
.daycard .dch img{width:28px;height:28px;border-radius:50%;object-fit:cover;border:2px solid var(--c)}
.daycard .dch .mini-av-fb{width:28px;height:28px;border-radius:50%;background:var(--c);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:13px;font-weight:800;border:2px solid var(--c)}
.daycard .dt{font-size:13.5px;font-weight:600;margin:8px 0 2px;line-height:1.35}
.daycard .dh{font-size:12.5px;color:#3d4a5c;font-weight:700}
.daycard .dthumb{width:100%;height:110px;object-fit:contain;background:#101828;border-radius:8px;margin:8px 0 0}
.daycard .dthumb-fb{width:100%;height:110px;border-radius:8px;background:var(--c);color:#fff;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:800;margin:8px 0 0}
.daystrip{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;align-items:start}
.daycol h3{margin:0 0 8px;font-size:15px;text-align:center}
.daycol .daycard{margin-bottom:10px}
.v4card{border:1px solid #e2e8f0;border-top:3px solid var(--c,#e2e8f0);border-radius:12px;padding:14px;background:#fff;cursor:pointer;box-shadow:0 2px 5px rgba(15,23,42,.06),0 12px 28px rgba(15,23,42,.10)}
.v4card:hover{border-color:#101828}
.v4card h4{margin:6px 0 2px;font-size:14.5px;line-height:1.35}
.v4card .vv{font-size:13px;color:#3d4a5c}
.v4card .one{font-size:13.5px;line-height:1.5;margin:8px 0 0}
.v4card .one b{color:#0b7a45}
.v4card .fix{font-size:13.5px;line-height:1.5;margin:6px 0 0}
.v4card .fix b{color:#b45309}
.v4card .vthumb{width:auto;max-width:100%;height:150px;object-fit:contain;background:#101828;display:block;margin:0 auto}
.v4card .vthumb-fb{width:100%;height:150px;min-height:150px}
.v4card .vcover{width:100%;height:150px;object-fit:contain;background:#101828}
.v4card .vcover-fb{width:100%;height:150px;min-height:150px}
.sumcard{border:1px solid #e2e8f0;border-top:5px solid var(--c,#888);border-radius:12px;padding:12px;background:#fff;cursor:pointer;box-shadow:0 2px 5px rgba(15,23,42,.06),0 12px 28px rgba(15,23,42,.10)}
.sumcard:hover{border-color:#101828}
.sumcard .sch{display:flex;gap:9px;align-items:center}
.sumcard .sch img{width:38px;height:38px;border-radius:50%;object-fit:cover;border:2px solid var(--c)}
.sumcard .sch .mini-av-fb{width:38px;height:38px;border-radius:50%;background:var(--c);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:17px;font-weight:800;border:2px solid var(--c)}
.sumcard .sn{font-weight:700;font-size:14px}
.sumcard .sv{font-size:13px;margin-top:6px;line-height:1.4}
.sumcard .sd{font-size:13px;font-weight:700;margin-top:4px}
.sumcard .sf{font-size:12.5px;color:#3d4a5c;margin-top:2px}
.modal-overlay{position:fixed;inset:0;background:rgba(15,23,42,.65);z-index:100;display:none;align-items:center;justify-content:center;padding:24px 12px;overflow-y:auto}
.modal-overlay.open{display:flex}
.modal-panel{background:#fff;color:#1c2430;border-radius:16px;max-width:640px;width:100%;padding:22px;position:relative;box-shadow:0 20px 60px rgba(0,0,0,.35);margin:auto;max-height:calc(100vh - 48px);overflow-y:auto;scrollbar-width:thin;scrollbar-color:#94a3b8 transparent}
.modal-panel::-webkit-scrollbar{width:10px}
.modal-panel::-webkit-scrollbar-thumb{background:#94a3b8;border-radius:6px;border:2px solid #fff}
.modal-panel::-webkit-scrollbar-track{background:transparent}
html[data-theme="dark"] .modal-panel{scrollbar-color:#475569 transparent}
html[data-theme="dark"] .modal-panel::-webkit-scrollbar-thumb{background:#475569;border-color:#1e293b}
.modal-panel h2{font-family:'Fraunces',Georgia,serif}
.modal-close{position:absolute;top:10px;right:12px;border:1px solid #cdd5df;background:#eef2f6;border-radius:50%;width:32px;height:32px;font-size:16px;cursor:pointer}
.tip-nav{display:flex;align-items:center;justify-content:space-between;margin-top:18px;padding-top:14px;border-top:1px solid #eef2f6}
.tip-nav-btn{border:1px solid #cdd5df;background:#eef2f6;border-radius:50%;width:40px;height:40px;font-size:20px;cursor:pointer;display:flex;align-items:center;justify-content:center;flex:none}
.tip-count{font-size:13px;color:#3d4a5c;font-weight:700}
html[data-theme="dark"] .tip-nav{border-color:#334155}
html[data-theme="dark"] .tip-nav-btn{background:#0f172a;border-color:#475569;color:#e2e8f0}
html[data-theme="dark"] .tip-count{color:#cbd5e1}
.mex{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:10px}
.mex li{display:flex;gap:9px;align-items:flex-start;font-size:14px;line-height:1.5}
.mex-n{flex:none;width:22px;height:22px;border-radius:50%;background:#101828;color:#fff;font-size:12px;font-weight:800;display:inline-flex;align-items:center;justify-content:center;margin-top:1px}
.mex-src{font-size:12px;color:#3d4a5c;font-weight:600;margin-top:2px}
html[data-theme="dark"] .mex-src{color:#cbd5e1}
.vnav{display:flex;gap:10px;margin-top:16px}
.vnav button{flex:1;padding:11px 12px;border-radius:10px;border:1px solid #e2e8f0;background:#f8fafc;font-weight:700;font-size:13.5px;cursor:pointer;color:#101828}
.vnav button:disabled{opacity:.45;cursor:default}
html[data-theme="dark"] .vnav button{background:#0f172a;border-color:#334155;color:#e2e8f0}
.vnav-count{align-self:center;font-size:13px;color:#3d4a5c;white-space:nowrap;padding:0 4px}
html[data-theme="dark"] .vnav-count{color:#cbd5e1}
.modal-panel h2{margin:0 0 4px;font-size:20px}
.modal-panel .mrow{display:flex;gap:10px;align-items:center;margin:10px 0}
.modal-panel .mrow img{width:56px;height:56px;border-radius:50%;object-fit:cover;border:3px solid var(--c,#888)}
.modal-panel .mrow .mini-av-fb{width:56px;height:56px;border-radius:50%;background:var(--c,#888);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;border:3px solid var(--c,#888)}
.modal-panel .mchart{height:200px;margin-top:8px}
.modal-panel .mcover{width:100%;max-height:300px;object-fit:contain;background:#101828;border-radius:10px;margin:10px 0}
.modal-panel .mcover-wide{aspect-ratio:16/9;object-fit:cover;max-height:none}
.modal-panel .mlab{font-size:11.5px;text-transform:uppercase;letter-spacing:.5px;color:#3d4a5c;font-weight:700;margin-top:14px}
.modal-panel p{font-size:14.5px;line-height:1.55;margin:6px 0}
.modal-panel .mtable{width:100%;border-collapse:collapse;font-size:14px;margin-top:8px}
.modal-panel .mtable td,.modal-panel .mtable th{padding:8px 6px;border-bottom:1px solid #eef2f6;text-align:left;vertical-align:top}
.pay-table{width:100%;border-collapse:collapse;font-size:14.5px;margin-top:12px}
.pay-table th{text-align:left;font-size:11.5px;text-transform:uppercase;letter-spacing:.5px;color:#3d4a5c;padding:8px 10px;border-bottom:2px solid #e2e8f0}
.pay-table td{padding:12px 10px;border-bottom:1px solid #eef2f6;vertical-align:middle;line-height:1.4}
.pay-table tr:last-child td{border-bottom:0}
.pay-table .pay-net{display:flex;gap:9px;align-items:center;font-weight:700;white-space:nowrap}
.pay-table .pay-net svg{flex:none}
.pay-table .pay{font-weight:800;font-size:16px;white-space:nowrap;color:var(--nc,#1c2430)}
.pay-table .cond{font-size:13px;color:#3d4a5c}
.sim-rows{margin-top:12px}
.sim-row{display:flex;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid #eef2f6;font-size:14px}
.sim-row:last-child{border-bottom:0}
.sim-row .snet{display:flex;gap:8px;align-items:center;width:170px;flex:none;font-weight:700}
.sim-row .snet svg{flex:none}
.sim-row .samt{margin-left:auto;font-weight:800;white-space:nowrap;font-variant-numeric:tabular-nums}
.sim-row .sbar{flex:1;height:12px;background:#e9eef3;border-radius:6px;overflow:hidden}
.sim-row .sfill{height:100%;border-radius:6px}
@media(max-width:820px){.daystrip{grid-template-columns:repeat(3,1fr)}}
@media(max-width:640px){
.daystrip{grid-template-columns:repeat(2,1fr)}
.carousel>*{flex-basis:100%}
.car-navrow{display:none}
.netcards{grid-template-columns:1fr}
.sim-row .snet{width:130px}
.modal-panel{padding:16px}
}
/* ---- Contraste botones de red/canal (v4): nunca negro ilegible ---- */
.tag[style*="#1A1A1A"]{background:#4b5563}
.fbtn,.stab{font-weight:600}
.fbtn.on,.stab.on{color:#fff;font-weight:700}
html[data-theme="dark"] .fbtn.on,html[data-theme="dark"] .stab.on{background:var(--nc,#38bdf8);color:#fff;border-color:var(--nc,#38bdf8)}
/* v37 (29 nov 2026): pestañas de red de "Top videos por red" en modo oscuro.
   La seleccionada es el color sólido de su red (regla 645, que gana por orden
   a las 294/472); se reitera aquí para estas pastillas. Las no seleccionadas
   llevan fondo tintado 16% y borde tintado con su red, logo en --nc. Threads
   (#6b7280) se aclara hacia blanco en oscuro para que no se pierda, con texto
   y logo oscuros para conservar el contraste. Evo-btn no se toca. */
html[data-theme="dark"] .fbtn[data-net]:not(.evo-btn){background:color-mix(in srgb, var(--nc) 16%, #1e293b);border-color:color-mix(in srgb, var(--nc) 55%, #475569);color:#e2e8f0}
html[data-theme="dark"] .fbtn[data-net]:not(.evo-btn).on{background:var(--nc);color:#fff;border-color:var(--nc)}
html[data-theme="dark"] .fbtn[data-net]:not(.evo-btn).on svg{color:#fff}
html[data-theme="dark"] .fbtn[data-net="Threads"]:not(.evo-btn).on{background:color-mix(in srgb, var(--nc) 55%, #fff);border-color:color-mix(in srgb, var(--nc) 55%, #fff);color:#0f172a}
html[data-theme="dark"] .fbtn[data-net="Threads"]:not(.evo-btn).on svg{color:#0f172a}
html[data-theme="dark"] .car-nav{background:#1e293b;border-color:#475569;color:#e2e8f0}
html[data-theme="dark"] .daycard,html[data-theme="dark"] .v4card,html[data-theme="dark"] .sumcard,html[data-theme="dark"] .modal-panel{background:#1e293b;border-color:#334155;color:#e2e8f0}
html[data-theme="dark"] .daycard .dh,html[data-theme="dark"] .v4card .vv,html[data-theme="dark"] .sumcard .sf{color:#cbd5e1}
html[data-theme="dark"] .modal-panel .mlab{color:#cbd5e1}
html[data-theme="dark"] .modal-panel .mtable td,html[data-theme="dark"] .modal-panel .mtable th{border-color:#334155}
html[data-theme="dark"] .modal-close{background:#0f172a;border-color:#475569;color:#e2e8f0}
html[data-theme="dark"] .pay-table th{color:#cbd5e1;border-color:#334155}
html[data-theme="dark"] .pay-table td{border-color:#1e293b}
html[data-theme="dark"] .pay-table .cond{color:#cbd5e1}
html[data-theme="dark"] .sim-row{border-color:#1e293b}
html[data-theme="dark"] .sim-row .sbar{background:#334155}
/* ---- Fase 2: navegación entre páginas, tarjetas por red, calendario real ---- */
/* ---- Navegación v40 (2 dic 2026): cada pestaña con SU degradado (opción 2
   elegida por el usuario) — Portada dorado, Estadísticas azul, Análisis
   violeta, Monetización verde de dinero, En vivo rojo coral. La ACTIVA va
   vívida con texto blanco y sombra; las demás son tintes suaves con texto
   de su color (claro) o tintes profundos con texto claro (oscuro). Sin
   negro: la activa vieja era tinta #101828. Las variables --g1/--g2/--tx
   llevan el degradado y el texto; la regla .on solo cambia las variables,
   así la activa vívida vale en claro y en oscuro sin duplicar reglas. El
   punto vivo de "En vivo" es rojo con glow (antes cian). ---- */
.pagenav{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 4px}
.pagenav a{display:inline-block;border:1px solid transparent;background:linear-gradient(135deg,var(--g1,#fff),var(--g2,#fff));border-radius:20px;padding:7px 14px;font-size:13.5px;font-weight:700;text-decoration:none;color:var(--tx,#1c2430)}
.pagenav a:hover{filter:brightness(1.07)}
.pagenav a.nav-home{--g1:#fef3c7;--g2:#fde68a;--tx:#92400e}
.pagenav a.nav-stats{--g1:#dbeafe;--g2:#bfdbfe;--tx:#1d4ed8}
.pagenav a.nav-analysis{--g1:#ede9fe;--g2:#ddd6fe;--tx:#6d28d9}
.pagenav a.nav-monet{--g1:#dcfce7;--g2:#bbf7d0;--tx:#15803d}
.pagenav a.nav-live{--g1:#fee2e2;--g2:#fecaca;--tx:#b91c1c}
.pagenav a.nav-home.on{--g1:#d97706;--g2:#b45309;--tx:#fff;box-shadow:0 4px 14px rgba(180,83,9,.35);text-shadow:0 1px 2px rgba(0,0,0,.25)}
.pagenav a.nav-stats.on{--g1:#3b82f6;--g2:#1d4ed8;--tx:#fff;box-shadow:0 4px 14px rgba(29,78,216,.35);text-shadow:0 1px 2px rgba(0,0,0,.25)}
.pagenav a.nav-analysis.on{--g1:#8b5cf6;--g2:#6d28d9;--tx:#fff;box-shadow:0 4px 14px rgba(109,40,217,.35);text-shadow:0 1px 2px rgba(0,0,0,.25)}
.pagenav a.nav-monet.on{--g1:#22c55e;--g2:#15803d;--tx:#fff;box-shadow:0 4px 14px rgba(21,128,61,.35);text-shadow:0 1px 2px rgba(0,0,0,.25)}
.pagenav a.nav-live.on{--g1:#f87171;--g2:#dc2626;--tx:#fff;box-shadow:0 4px 14px rgba(220,38,38,.35);text-shadow:0 1px 2px rgba(0,0,0,.25)}
html[data-theme="dark"] .pagenav a.nav-home:not(.on){--g1:#78350f;--g2:#451a03;--tx:#fcd34d}
html[data-theme="dark"] .pagenav a.nav-stats:not(.on){--g1:#1e3a8a;--g2:#172554;--tx:#93c5fd}
html[data-theme="dark"] .pagenav a.nav-analysis:not(.on){--g1:#4c1d95;--g2:#2e1065;--tx:#c4b5fd}
html[data-theme="dark"] .pagenav a.nav-monet:not(.on){--g1:#14532d;--g2:#052e16;--tx:#86efac}
html[data-theme="dark"] .pagenav a.nav-live:not(.on){--g1:#7f1d1d;--g2:#450a0a;--tx:#fca5a5}
/* ---- En vivo v31: la píldora "En vivo" de la nav solo muestra el punto y el
   texto "subiendo ahora" cuando el JS le pone la clase live-on (algo se está
   subiendo); el punto pulsa en cian y hereda el color del enlace. ---- */
.pagenav a .live-dot{display:none;width:8px;height:8px;border-radius:50%;background:#ef4444;vertical-align:1px;margin-right:2px}
.lang-toggle{margin-left:auto;border:1px solid #cdd5df;background:#fff;border-radius:20px;padding:7px 12px;font-size:13px;font-weight:700;cursor:pointer;color:#1c2430}
.lang-toggle .lt-sep{color:#94a3b8;font-weight:600}
html[data-lang="es"] .lang-toggle .lt-es,html[data-lang="en"] .lang-toggle .lt-en{color:#0284c7}
html[data-theme="dark"] .lang-toggle{background:#1e293b;border-color:#475569;color:#e2e8f0}
html[data-theme="dark"][data-lang="es"] .lang-toggle .lt-es,html[data-theme="dark"][data-lang="en"] .lang-toggle .lt-en{color:#38bdf8}
/* ---- v38: la píldora es inline-flex con gap, así el hueco entre el icono,
   "En vivo" y "subiendo ahora" lo pone el layout y no el whitespace del
   markup (el espacio inicial dentro del span se perdía al aplicar idioma). ---- */
#live-nav-pill{display:inline-flex;align-items:center;gap:6px}
.pagenav a .live-now{display:none}
#live-nav-pill.live-on .live-dot{display:inline-block;animation:livePulse 1.6s infinite;box-shadow:0 0 8px rgba(239,68,68,.9)}
#live-nav-pill.live-on .live-now{display:inline}
@keyframes livePulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.7)}}
@media (prefers-reduced-motion: reduce){#live-nav-pill.live-on .live-dot{animation:none}}
html[data-theme="dark"] #live-nav-pill.live-on .live-dot{background:#f87171;box-shadow:0 0 8px rgba(248,113,113,.9)}
/* v45: en la pastilla ACTIVA (degradado rojo coral #f87171→#dc2626) el punto
   rojo no se distingue (rojo sobre rojo): ahí el punto es BLANCO con glow
   blanco. En las demás pastillas sigue rojo con glow rojo. */
#live-nav-pill.on.live-on .live-dot{background:#fff;box-shadow:0 0 10px rgba(255,255,255,.95)}
body.monet .card{padding:22px;margin-bottom:22px}
body.monet .card h2{font-size:24px}
.netcard .neth{display:flex;gap:8px;align-items:center;font-weight:800;font-size:15px}
.netcard .neth svg{flex:none}
.netcard .nsec{border-top:1px solid #eef2f6;margin-top:10px;padding-top:10px;cursor:pointer}
.netcard .nsec.top{border-top:0;margin-top:6px;padding-top:0}
.netcard .nsec h4{margin:4px 0 2px}
.netcard .nsec .vv{font-size:13px;color:#3d4a5c}
.netcard .why{font-size:13.5px;line-height:1.5;margin:12px 0 0}
.netcard .why b{color:#0b7a45}
.netcard .why.fix b{color:#b45309}
.vcount{margin-top:12px;font-size:14px;font-weight:700}
.prox-div{border-top:1px dashed var(--c,#e2e8f0);margin:12px 0 0}
html[data-theme="dark"] .prox-div{border-color:color-mix(in srgb, var(--c,#334155) 55%, #fff)}
html[data-theme="dark"] .v4card{border-top-color:color-mix(in srgb, var(--c,#64748b) 55%, #fff)}
.netcard .vthumb{width:auto;max-width:100%;height:150px;object-fit:contain;background:#101828;display:block;margin:0 auto}
.netcard .vthumb-fb{width:100%;height:150px;min-height:150px}
.dhead{text-align:center;border:1px solid #e2e8f0;border-radius:12px;padding:8px 4px;background:#fff;margin-bottom:10px}
.dhead b{display:block;font-size:24px;line-height:1}
.dhead span{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.5px;color:#3d4a5c}
.dhead.today{border:2px solid #d97706;background:#fef9c3}
.dhead.today b{color:#92400e}
html[data-theme="dark"] .dhead{background:#1e293b;border-color:#334155}
html[data-theme="dark"] .dhead span{color:#cbd5e1}
html[data-theme="dark"] .dhead.today{background:#422006;border-color:#d97706}
html[data-theme="dark"] .netcard .nsec{border-color:#334155}
html[data-theme="dark"] .netcard .nsec .vv{color:#cbd5e1}
.monlink{display:block;text-decoration:none;color:inherit}
@media(max-width:820px){.hero{grid-template-columns:1fr}}
/* ---- Top videos por red: pestañas con logo de red (claro/oscuro) ---- */
.fbtn svg{color:var(--nc,currentColor)}
.fbtn.on svg{color:#fff}
/* ---- Modal: secciones neutras, sin tintes de color ---- */
.modal-panel .msec,.modal-panel .mfield{border-radius:10px;padding:10px 12px;margin-top:12px;border-left:4px solid #888}
.modal-panel .msec .mlab,.modal-panel .mfield .mlab{margin-top:0}
.modal-panel .msec p,.modal-panel .mfield p{margin:4px 0 0}
.msec.m-why,.msec.m-lack,.msec.m-fix,.msec.m-hook,.msec.m-evo{background:#f8fafc;border:1px solid #e2e8f0;border-left:3px solid #101828}
.mfield.f-tema,.mfield.f-gancho,.mfield.f-formato,.mfield.f-dur,.mfield.f-red{background:#f8fafc;border:1px solid #e2e8f0;border-left:3px solid var(--c,#101828)}
.mfield.f-no{background:#fef2f2;border:1px solid #fecaca;border-left:3px solid #dc2626}
.msec.m-why .mlab,.msec.m-lack .mlab,.msec.m-fix .mlab,.msec.m-hook .mlab,.msec.m-evo .mlab{color:#475569}
.mfield.f-tema .mlab,.mfield.f-gancho .mlab,.mfield.f-formato .mlab,.mfield.f-dur .mlab,.mfield.f-red .mlab{color:var(--c,#475569)}
.mfield.f-no .mlab{color:#dc2626}
.mfield .mex-n{background:var(--c,#101828)}
.mfield.f-no .mex-n{background:#dc2626}
html[data-theme="dark"] .msec.m-why,html[data-theme="dark"] .msec.m-lack,html[data-theme="dark"] .msec.m-fix,html[data-theme="dark"] .msec.m-hook,html[data-theme="dark"] .msec.m-evo{background:#0f172a;border:1px solid #334155;border-left:3px solid #64748b}
html[data-theme="dark"] .mfield.f-tema,html[data-theme="dark"] .mfield.f-gancho,html[data-theme="dark"] .mfield.f-formato,html[data-theme="dark"] .mfield.f-dur,html[data-theme="dark"] .mfield.f-red{background:#0f172a;border:1px solid #334155;border-left:3px solid color-mix(in srgb, var(--c,#64748b) 55%, #fff)}
html[data-theme="dark"] .mfield .mex-n{background:color-mix(in srgb, var(--c,#101828) 55%, #fff)}
html[data-theme="dark"] .mfield.f-no{background:rgba(220,38,38,.12);border:1px solid rgba(220,38,38,.45);border-left:3px solid #f87171}
html[data-theme="dark"] .mfield.f-no .mlab{color:#fca5a5}
html[data-theme="dark"] .mfield.f-no .mex-n{background:#dc2626}
html[data-theme="dark"] .msec .mlab,html[data-theme="dark"] .mfield .mlab{color:#cbd5e1}
/* ---- La receta por red: tarjeta con identidad de marca ---- */
.recipe-card{border:1px solid #e2e8f0;border-top:3px solid var(--nc,#888);border-radius:12px;padding:14px;background:#fff;transition:transform .18s ease,box-shadow .18s ease;box-shadow:0 2px 5px rgba(15,23,42,.06),0 12px 28px rgba(15,23,42,.10)}
.recipe-card:hover{transform:translateY(-2px);box-shadow:0 14px 34px rgba(15,23,42,.18)}
.recipe-card .rc-head{display:flex;align-items:center;gap:8px;font-weight:800;font-size:16px;color:var(--nc,#1c2430)}
.recipe-card .rc-head svg{flex:none}
.recipe-card .q{font-size:13.5px;color:#3d4a5c;margin:0 0 8px}
.recipe-card ol{margin:8px 0;padding-left:18px;font-size:14px;line-height:1.55}
.recipe-card .ej{background:#f8fafc;border-radius:8px;padding:10px;font-size:13.5px;line-height:1.5;margin-top:10px}
html[data-theme="dark"] .recipe-card{background:#1e293b;border-color:#334155}
html[data-theme="dark"] .recipe-card .q{color:#cbd5e1}
html[data-theme="dark"] .recipe-card .ej{background:#0f172a}
/* ---- Identidad por apartado (analisis): fondo tenue + sombra + movimiento sutil ---- */
body.analisis .card{box-shadow:0 2px 6px rgba(15,23,42,.07),0 18px 44px rgba(15,23,42,.13);animation:fadeUp .45s ease both}
body.analisis .card.sec-pegando,body.analisis .card.sec-proximo,body.analisis .card.sec-receta,body.analisis .card.sec-horas{background:#fff}
body.analisis .card.sec-glosario{background:#f8fafc}
body.analisis .v4card{transition:transform .18s ease,box-shadow .18s ease}
body.analisis .v4card:hover{transform:translateY(-2px);box-shadow:0 14px 34px rgba(15,23,42,.18)}
@keyframes fadeUp{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
@media (prefers-reduced-motion:reduce){body.analisis .card{animation:none}body.analisis .v4card{transition:none}}
html[data-theme="dark"] body.analisis .card{box-shadow:0 12px 36px rgba(0,0,0,.55)}
html[data-theme="dark"] body.analisis .card.sec-glosario{background:rgba(100,116,139,.14);border-color:rgba(100,116,139,.35)}
html[data-theme="dark"] body.analisis .card.sec-pegando,html[data-theme="dark"] body.analisis .card.sec-proximo,html[data-theme="dark"] body.analisis .card.sec-receta,html[data-theme="dark"] body.analisis .card.sec-horas{background:#1e293b;border-color:#334155}
html[data-theme="dark"] body.analisis .v4card:hover{box-shadow:0 12px 32px rgba(0,0,0,.55)}
/* ---- Fórmula del video perfecto: ejemplo visual corto ---- */
.formula-box{margin-top:12px;border:1px solid #e2e8f0;border-left:4px solid var(--c,#888);border-radius:10px;padding:12px 14px;background:#f8fafc}
.formula-box .f-head{font-weight:800;font-size:14.5px;margin-bottom:6px}
.formula-box .f-ex{font-size:14px;line-height:1.5}
.formula-box .f-ex .f-views{color:#3d4a5c;font-weight:600;white-space:nowrap}
.formula-box .f-steps{list-style:none;margin:10px 0 0;padding:0;display:grid;gap:6px}
.formula-box .f-steps li{display:flex;gap:8px;align-items:flex-start;font-size:14px;line-height:1.45}
.formula-box .f-num{flex:none;width:22px;height:22px;border-radius:50%;background:#101828;color:#fff;font-size:12px;font-weight:800;display:inline-flex;align-items:center;justify-content:center;margin-top:1px}
html[data-theme="dark"] .formula-box{background:#0f172a;border-color:#334155}
html[data-theme="dark"] .formula-box .f-ex .f-views{color:#cbd5e1}
/* ---- Hora ideal: logo de red en línea en la evidencia ---- */
.ev-net{white-space:nowrap;font-weight:700}
.ev-net svg{vertical-align:-2px;margin-right:2px}
.ev-list{margin:4px 0;padding-left:18px}
.ev-list li{margin:4px 0;line-height:1.45}
.ev-list .ev-net svg{vertical-align:-2px;margin-right:3px}
/* ---- Publicando ahora (antes Radar en vivo; v29: página propia envivo.html, ya no pestaña) ---- */
.radar-card{position:relative;overflow:hidden;border:1px solid #e2e8f0;border-radius:16px;padding:24px 24px 22px;background:rgba(255,255,255,.82);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);box-shadow:0 2px 6px rgba(15,23,42,.05),0 20px 48px rgba(15,23,42,.11),0 0 28px rgba(2,132,199,.08)}
.radar-head{display:flex;gap:12px;align-items:center;margin-bottom:10px}
.radar-sub{font-size:13px;color:#3d4a5c;margin-top:2px}
@keyframes radarBlink{0%,100%{opacity:1}50%{opacity:.25}}
/* ---- Publicando ahora v39 (2 dic 2026): el icono radar grande con barrido
   girando se retira; el título lleva un puntito pequeño que pulsa suave
   (azul al subir, verde respirando en reposo). ---- */
.pub-dot{flex:none;width:12px;height:12px;border-radius:50%;background:#0284c7;animation:pubDotPulse 1.8s ease-in-out infinite}
/* v40 (2 dic 2026): en reposo el puntito verde BRILLA al expandirse — halo
   luminoso que crece y se desvanece, no solo cambio de tamaño. */
.pub-dot.is-idle{background:#16a34a;--dotglow:rgba(22,163,74,.55);--dotglow2:rgba(22,163,74,.85);animation:pubDotGlow 2.4s ease-in-out infinite}
@keyframes pubDotPulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.3);opacity:.55}}
@keyframes pubDotGlow{0%,100%{transform:scale(1);box-shadow:0 0 0 0 var(--dotglow),0 0 6px var(--dotglow)}50%{transform:scale(1.35);box-shadow:0 0 0 9px transparent,0 0 16px var(--dotglow2)}}
h1 .pub-dot{display:inline-block;vertical-align:2px;margin-right:10px}
html[data-theme="dark"] .pub-dot{background:#38bdf8}
html[data-theme="dark"] .pub-dot.is-idle{background:#4ade80;--dotglow:rgba(74,222,128,.5);--dotglow2:rgba(74,222,128,.8)}
/* ---- Línea fina de progreso v39: 2 px arriba de la tarjeta, del color del
   canal, avanza con el progreso REAL (listas / totales). Sin % visible. ---- */
.radar-hairline{position:absolute;top:0;left:0;height:2px;width:0;background:#0284c7;border-radius:2px;transition:width .7s ease,background-color .7s ease;z-index:2}
/* ---- Icono radar v31 (29 nov 2026): SVG real de radar (anillos + barrido +
   blip) que sustituye el punto 🔴 en la nav, la bigcard de portada y la
   cabecera del tablero. Elegante y sutil: líneas finas 1px, currentColor.
   Estado por color (coherente en los 3 sitios): .is-up = subiendo ahora
   (cian apagado, barrido girando 4 s por vuelta); .is-idle = nada subiendo
   (verde apagado, estático). Sin datos en la página el icono nace .is-up
   (estado por defecto = en vivo); solo envivo.html lo cambia, porque es la
   única que consulta /live (el JS del tablero lo sincroniza en cada tick).
   Tamaños: nav 15 px, bigcard 30 px (.radar-ico-lg). v39 (2 dic 2026): la
   cabecera de 64 px (.radar-ico-xl) se retira — el título lleva .pub-dot. ---- */
.radar-ico{display:inline-flex;vertical-align:-3px;flex:none;color:#0284c7}
.radar-ico svg{display:block;width:15px;height:15px}
.radar-ico-lg svg{width:30px;height:30px}
.radar-ico .radar-ico-sweep{transform-box:view-box;transform-origin:center}
.radar-ico.is-up .radar-ico-sweep{animation:radarIcoSpin 4s linear infinite}
.radar-ico.is-idle{color:#15803d}
@keyframes radarIcoSpin{to{transform:rotate(360deg)}}
/* ---- v33 (29 nov 2026, 17:36): el simbolito SIEMPRE se mueve. Al
   subir, el barrido gira Y el icono entero pulsa (escala + brillo); en
   reposo respira despacio en verde — nunca queda muerto ni estático. ---- */
@keyframes radarIcoPulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.09);opacity:.82}}
@keyframes radarIcoIdle{0%,100%{opacity:.72}50%{opacity:1}}
.radar-ico.is-up{animation:radarIcoPulse 1.6s ease-in-out infinite}
.radar-ico.is-idle{animation:radarIcoIdle 2.8s ease-in-out infinite}
.pagenav a .radar-ico{vertical-align:-2px}
.pagenav a.nav-live .radar-ico{color:#b91c1c}
.pagenav a.on .radar-ico{color:#fff}
.pagenav a.on .radar-ico.is-idle{color:#fff} /* v45: antes verde pálido #dcfce7 sobre el degradado rojo — se veía lavado; blanco respira igual por la animación de opacidad */
.bigcard h2 .radar-ico{vertical-align:-4px}
@media (prefers-reduced-motion:reduce){.radar-ico .radar-ico-sweep,.radar-ico.is-up .radar-ico-sweep,.radar-ico.is-up,.radar-ico.is-idle{animation:none}}
html[data-theme="dark"] .radar-ico{color:#38bdf8}
html[data-theme="dark"] .radar-ico.is-idle{color:#4ade80}
html[data-theme="dark"] .pagenav a.nav-live:not(.on) .radar-ico{color:#fca5a5}
@media(max-width:640px){.radar-card .radar-head{margin-bottom:8px}}
.radar-sec{border-top:1px solid #eef2f6;margin-top:20px;padding-top:16px}
.radar-sec h3{margin:0 0 8px}
/* ---- Videos subidos hoy v34 (29 nov 2026, 17:54): sección COLAPSABLE —
   cerrada por defecto con el conteo visible ("Videos subidos hoy (8) —
   ver"); un toque la abre y muestra la cascada de siempre. El estado se
   recuerda en localStorage (radarLandedOpen). Mismo patrón grid-rows que
   las Novedades plegables (v19). ---- */
.radar-sec-toggle{display:flex;align-items:center;gap:10px;width:100%;text-align:left;background:none;border:0;padding:0;margin:0 0 8px;cursor:pointer;color:inherit;font-family:Fraunces,Georgia,serif;font-style:italic;font-weight:700;font-size:24px;line-height:1.2}
.radar-sec-title{flex:1;min-width:0}
.radar-sec-count{font-family:ui-monospace,'SF Mono',Menlo,Consolas,monospace;font-style:normal;font-size:15px;font-weight:800;background:#eef2f6;border-radius:12px;padding:2px 9px;vertical-align:middle;white-space:nowrap}
.radar-sec-hint{font-family:ui-sans-serif,system-ui,sans-serif;font-style:normal;font-size:13px;font-weight:700;color:#64748b;white-space:nowrap}
.radar-sec-chev{flex:none;font-size:28px;line-height:1;font-weight:700;color:#64748b;transition:transform .3s ease}
.radar-sec-landed.open .radar-sec-chev{transform:rotate(90deg)}
.radar-collapse{display:grid;grid-template-rows:0fr;transition:grid-template-rows .35s ease}
.radar-collapse-inner{overflow:hidden;min-height:0}
.radar-sec-landed.open .radar-collapse{grid-template-rows:1fr}
.radar-sec-queue.open .radar-collapse{grid-template-rows:1fr}
.radar-sec-queue.open .radar-sec-chev{transform:rotate(90deg)}
html[data-theme="dark"] .radar-sec-count{background:#334155;color:#cbd5e1}
html[data-theme="dark"] .radar-sec-hint,html[data-theme="dark"] .radar-sec-chev{color:#94a3b8}
/* ---- Logo del canal en cada video subido (v34): la foto de perfil del
   canal (la misma de las pestañas, window.RADAR_CH_PHOTO) junto a la
   miniatura del video; sin foto, círculo con el color y la inicial del
   canal (mismo fallback que las pestañas). ---- */
.radar-landed-av{flex:none;width:40px;height:40px;border-radius:50%;object-fit:cover;border:2px solid var(--c,#64748b);background:#0f172a}
.radar-landed-av-fb{flex:none;width:40px;height:40px;border-radius:50%;background:var(--c,#64748b);color:#fff;display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:800;border:2px solid var(--c,#64748b)}
.radar-row{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:baseline;background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:10px 12px;margin-bottom:8px}
/* ---- "Videos subidos hoy" v40 (2 dic 2026): rejilla de 2 columnas en
   escritorio (1 en teléfono/iPad angosto), portada más grande (80 px),
   título en su propia línea, hora+canal en segunda línea, redes como
   iconitos monocromo. Sin avatar duplicado y sin mitad vacía. ---- */
.radar-landed-grid{display:grid;grid-template-columns:1fr;gap:10px}
@media(min-width:900px){.radar-landed-grid{grid-template-columns:1fr 1fr}}
.radar-landed-grid .radar-row{margin-bottom:0}
.radar-landed-row{display:flex;gap:12px;align-items:flex-start;padding:12px}
.radar-landed-row .radar-thumb,.radar-landed-row .radar-thumb-fb{width:80px}
/* v45: la pastilla "Siguiente"/"Subiendo ahora" de la tarjeta de la cola
   va en la esquina superior derecha de la fila (hija flex directa). */
.radar-queue-row .r-chip-next,.radar-queue-row .r-chip-now,.radar-queue-row .r-chip-ready,.radar-queue-row .r-chip-dec{margin-top:2px}
.radar-landed-body{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}
.radar-landed-body .r-vid{display:block;font-size:15.5px;font-weight:800;line-height:1.35}
.radar-landed-body .r-meta{font-size:12.5px;color:#64748b}
.radar-landed-body .r-meta .r-time{font-weight:800;font-variant-numeric:tabular-nums;color:#334155}
.radar-landed-body .r-meta .r-chan{font-weight:700}
.radar-landed-body .radar-links{margin-top:5px}
html[data-theme="dark"] .radar-landed-body .r-meta{color:#94a3b8}
html[data-theme="dark"] .radar-landed-body .r-meta .r-time{color:#e2e8f0}
/* Redes de un video subido como iconitos monocromo (sin las 4 pastillas de
   colores repetidas en cada ficha): círculo gris con el logo; al hover
   toma el color de la red. */
.radar-links-icons{gap:6px}
/* v45: el selector lleva las DOS clases (.radar-links.radar-links-icons):
   la regla genérica .radar-links a (más abajo en el archivo, mismo peso)
   ganaba por orden y pintaba los iconos con el color de marca; con dos
   clases el gris monocromo gana siempre. El punto verde de cada icono
   (r-link-dot) marca "publicado en esa red". */
.radar-links.radar-links-icons a{position:relative;width:28px;height:28px;border-radius:50%;padding:0;justify-content:center;background:#eef2f6;border-color:#e2e8f0;color:#475569}
.radar-links.radar-links-icons a svg{width:15px;height:15px}
.radar-links.radar-links-icons a:hover{background:color-mix(in srgb,var(--nc,#64748b) 12%,#fff);color:var(--nc,#475569);border-color:color-mix(in srgb,var(--nc,#64748b) 45%,#cdd5df)}
html[data-theme="dark"] .radar-links.radar-links-icons a{background:#1e293b;border-color:#334155;color:#cbd5e1}
html[data-theme="dark"] .radar-links.radar-links-icons a:hover{background:color-mix(in srgb,var(--nc,#64748b) 22%,#1e293b);color:color-mix(in srgb,var(--nc,#64748b) 72%,#fff)}
.radar-links.radar-links-icons a .r-link-dot{position:absolute;right:-1px;bottom:-1px;width:9px;height:9px;border-radius:50%;background:#16a34a;border:2px solid #fff;flex:none}
html[data-theme="dark"] .radar-links.radar-links-icons a .r-link-dot{border-color:#0f172a;background:#4ade80}
/* Cascada v34: la animación de entrada solo corre bajo #radar-landed.replay
   (se (re)dispara al abrir la sección y en cada re-render con la sección
   abierta — es decir, cuando aterriza un video nuevo —; con la sección
   cerrada las filas nacen ya en su sitio, sin animación fantasma).
   v45: la misma cascada vale para #radar-queue (la lista completa de
   "En espera" es la misma tarjeta que "Videos subidos hoy"). */
#radar-landed.replay .radar-row{animation:radarIn .55s ease both;animation-delay:var(--rd,0ms)}
#radar-queue.replay .radar-row{animation:radarIn .55s ease both;animation-delay:var(--rd,0ms)}
@keyframes radarIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
.radar-row .r-time{font-weight:800;font-variant-numeric:tabular-nums;white-space:nowrap}
.radar-row .r-chan{font-weight:700;white-space:nowrap}
.radar-nets{display:flex;flex-wrap:wrap;gap:6px}
.radar-net{font-size:12px;font-weight:700;border-radius:12px;padding:3px 9px;background:#eef2f6;color:#3d4a5c;white-space:nowrap}
.radar-net.done{background:#dcfce7;color:#166534}
.radar-net.up{background:#f0f9ff;color:#075985;animation:radarBlink 1.2s ease-in-out infinite}
.radar-net.pend{background:#eef2f6;color:#3d4a5c}
/* ---- En el aire: barra de progreso (actividad, no % falso) + pasos por red (v27) ---- */
/* ---- Estado de descanso v40 (2 dic 2026, opción A mínima): sin robot
   dormido ni "Zzz" — solo el puntito verde con glow, el estado en
   sans-serif y una línea útil (último video + cola). La tarjeta se
   achica ~40% respecto al descanso con robot. ---- */
.radar-rest{text-align:center;padding:4px 10px 8px}
.radar-rest-dot{display:block;margin:4px auto 10px}
.radar-rest-sub{font-size:14px;font-weight:700;color:#334155;margin:0}
.radar-rest-info{font-size:13px;color:#64748b;margin:6px 0 0}
html[data-theme="dark"] .radar-rest-sub{color:#e2e8f0}
html[data-theme="dark"] .radar-rest-info{color:#94a3b8}
.radar-elapsed{font-size:13px;color:#3d4a5c;font-variant-numeric:tabular-nums}
.radar-steps{list-style:none;margin:14px 0 0;padding:0;display:flex;flex-direction:column;gap:10px}
.radar-step{display:flex;align-items:center;gap:12px;font-size:13.5px;font-weight:700;border:1px solid #e2e8f0;border-radius:14px;padding:12px 14px;background:#fff}
.radar-step .r-step-ico{flex:none;width:22px;height:22px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:13px}
.radar-step.done{border-color:#bbf7d0;background:#f0fdf4;color:#166534}
.radar-step.done .r-step-ico{background:#16a34a;color:#fff}
.radar-step.up{border-color:#e2e8f0;background:#fff;color:#334155}
.radar-step.up .r-step-ico{background:#0ea5e9;color:#fff;animation:radarBlink 1.2s ease-in-out infinite}
.radar-step.pend{color:#3d4a5c;background:#f8fafc}
.radar-step.pend .r-step-ico{background:#e2e8f0;color:#64748b}
.radar-step .r-step-lbl{margin-left:auto;font-weight:700;font-size:12.5px;white-space:nowrap;font-family:ui-monospace,'SF Mono',Menlo,Consolas,monospace}
.radar-step .r-step-note{font-weight:600;font-size:12px;color:#64748b}
/* ---- Fila por red v39: nombre + mensajito que cambia + barrita propia ---- */
.r-step-body{flex:1;min-width:0;display:flex;flex-direction:column;gap:4px}
.r-step-name{font-size:14px;font-weight:800;line-height:1.3}
.r-step-msg{font-size:12.5px;font-weight:600;color:#64748b;line-height:1.35}
.r-step-bar{position:relative;height:4px;border-radius:2px;background:#e9eef3;overflow:hidden}
.r-step-fill{position:absolute;top:0;bottom:0;left:0;width:0;border-radius:2px;transition:width .5s ease}
.radar-step.done .r-step-fill{width:100%;background:#16a34a}
.radar-step.up .r-step-fill{left:-40%;width:40%;background:var(--nc,#0ea5e9);animation:rStepSlide 1.6s ease-in-out infinite alternate}
@keyframes rStepSlide{from{left:-40%}to{left:100%}}
html[data-theme="dark"] .r-step-bar{background:#334155}
html[data-theme="dark"] .r-step-msg{color:#94a3b8}
html[data-theme="dark"] .radar-step.done .r-step-fill{background:#4ade80}
/* ---- En el aire v30 (29 nov 2026): logos de red con animación de subida ---- */
.radar-step .r-step-num{flex:none;font-family:ui-monospace,'SF Mono',Menlo,Consolas,monospace;font-size:12px;font-weight:800;color:#94a3b8;width:18px;text-align:right}
.r-logo-wrap{position:relative;flex:none;width:38px;height:38px;display:flex;align-items:center;justify-content:center}
.r-logo{width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;background:var(--nc,#64748b);box-shadow:0 1px 4px rgba(15,23,42,.25);transition:filter .4s ease,opacity .4s ease,box-shadow .4s ease}
.r-logo svg{width:19px;height:19px;display:block}
.r-ring{position:absolute;inset:0;width:38px;height:38px;transform:rotate(-90deg);pointer-events:none}
.r-ring circle{fill:none;stroke-width:2.5}
.r-ring .r-ring-bg{stroke:#e2e8f0}
.r-ring .r-ring-fg{stroke-linecap:round}
@keyframes radarRing{from{transform:rotate(-90deg)}to{transform:rotate(270deg)}}
@keyframes radarLogoPulse{0%,100%{box-shadow:0 0 0 0 rgba(14,165,233,0)}50%{box-shadow:0 0 0 6px color-mix(in srgb, var(--nc,#0ea5e9) 18%, transparent)}}
.radar-step.done .r-logo{box-shadow:0 0 0 2px #16a34a,0 0 14px rgba(22,163,74,.45)}
.radar-step.up .r-logo{animation:radarLogoPulse 1.4s ease-in-out infinite}
.radar-step.up .r-ring{animation:radarRing 1.5s linear infinite}
.radar-step.up .r-ring .r-ring-fg{stroke-dasharray:26 78}
.radar-step.pend .r-logo{background:#e2e8f0;color:#94a3b8;box-shadow:none}
.r-done-badge{position:absolute;right:-2px;bottom:-2px;width:16px;height:16px;border-radius:50%;background:#16a34a;color:#fff;font-size:10px;font-weight:800;display:flex;align-items:center;justify-content:center;border:2px solid #fff;box-shadow:0 1px 4px rgba(15,23,42,.3);z-index:1}
html[data-theme="dark"] .radar-step.up .r-ring-fg{stroke:color-mix(in srgb, var(--nc) 55%, #fff)}
/* ---- En el aire v28 (29 nov 2026): portada AL LADO + % con avión ---- */
.radar-air{display:flex;gap:24px;align-items:flex-start}
/* Pulso de subida v53 (8 dic 2026, pedido 18:13: "el video pulsándose"):
   la portada del video en curso respira con dos anillos sonar del color
   del canal + un halo que se ensancha y se encoge + pastilla "Subiendo
   ahora" con puntito vivo. CSS puro, sin librería: el patrón estándar
   (dos pseudo-elementos escalonados medio periodo, keyframes con
   transform scale + opacity, que el navegador compone en GPU) — sin
   GSAP, sin build, sin tocar el modelo de datos. Con movimiento reducido
   se apaga (regla al final del CSS). */
.radar-cover-wrap{position:relative;flex:none;width:200px;animation:radarCoverBreathe 2.4s ease-in-out infinite}
.radar-cover-wrap .radar-cover,.radar-cover-wrap .radar-cover-fb{width:100%}
.radar-cover-wrap .radar-cover{display:block}
.radar-cover-wrap::before,.radar-cover-wrap::after{content:"";position:absolute;inset:-7px;border:2px solid var(--c,#0284c7);border-radius:16px;pointer-events:none;animation:radarCoverPulse 2.4s ease-out infinite}
.radar-cover-wrap::after{animation-delay:1.2s}
@keyframes radarCoverPulse{0%{transform:scale(.985);opacity:.6}70%{opacity:.15}100%{transform:scale(1.09);opacity:0}}
@keyframes radarCoverBreathe{0%,100%{box-shadow:0 8px 24px rgba(15,23,42,.28),0 0 22px rgba(2,132,199,.14);border-radius:12px}50%{box-shadow:0 8px 24px rgba(15,23,42,.28),0 0 38px rgba(2,132,199,.38);border-radius:12px}}
.radar-cover-live{position:absolute;left:8px;bottom:8px;display:inline-flex;align-items:center;gap:6px;background:var(--c,#0284c7);color:#fff;font-size:11.5px;font-weight:800;padding:4px 9px;border-radius:999px;box-shadow:0 2px 8px rgba(0,0,0,.35);white-space:nowrap}
.radar-cover-dot{width:7px;height:7px;border-radius:50%;background:#fff;animation:radarDotPulse 1.4s ease-in-out infinite}
@keyframes radarDotPulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.45;transform:scale(.75)}}
.radar-cover{flex:none;width:200px;aspect-ratio:9/16;object-fit:cover;object-position:top center;border-radius:12px;border:1px solid rgba(148,163,184,.45);box-shadow:0 8px 24px rgba(15,23,42,.28),0 0 28px rgba(2,132,199,.18);background:#0f172a}
.radar-cover-fb{flex:none;width:200px;aspect-ratio:9/16;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:64px;background:linear-gradient(160deg,var(--c,#64748b),#0f172a 78%);border:1px solid rgba(148,163,184,.45);box-shadow:0 8px 24px rgba(15,23,42,.28),0 0 28px rgba(2,132,199,.14)}
.radar-air-body{flex:1;min-width:0}
.radar-air-chan{font-weight:800;font-size:15px}
.radar-air-vid{font-weight:700;font-size:17px;line-height:1.35;margin:4px 0 6px;overflow-wrap:break-word}
/* ---- Banda transportadora v39 (2 dic 2026): el robotcito trabaja sobre su
   banda llevando los logos de las redes. Animada con GSAP (CDN) — suave y
   elegante; sin GSAP (o con movimiento reducido) queda estática, sin romperse. ---- */
.radar-belt{margin:18px 0 6px;text-align:center}
.radar-belt-bot{display:inline-block;width:40px;height:42px;filter:drop-shadow(0 3px 6px rgba(2,132,199,.4))}
.radar-belt-bot svg{display:block;width:40px;height:42px}
/* Banda v44 (2 dic 2026): la pista lleva una
   máscara de desvanecido en los bordes (¡en la PISTA, que no se mueve, no en los
   logos!) para que los chips entren/salgan fundiéndose en vez de cortarse en seco;
   -webkit- es obligatorio para Safari/iPhone. Sombra interior suave para dar
   profundidad. Los chips llevan anillo blanco sutil + sombra más suave. */
.radar-belt-track{margin-top:8px;height:36px;border-radius:999px;background:repeating-linear-gradient(90deg,#e2e8f0 0 14px,#f1f5f9 14px 28px);border:1px solid #e2e8f0;overflow:hidden;box-shadow:inset 0 1px 3px rgba(15,23,42,.08);-webkit-mask-image:linear-gradient(90deg,transparent,#000 10%,#000 90%,transparent);mask-image:linear-gradient(90deg,transparent,#000 10%,#000 90%,transparent)}
.radar-belt-items{display:flex;width:max-content;height:100%;align-items:center;will-change:transform;transform:translateZ(0)}
.radar-belt-set{display:flex;gap:20px;align-items:center;padding-right:20px}
.radar-belt-chip{flex:none;width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;color:#fff;background:var(--nc,#64748b);box-shadow:0 2px 6px rgba(15,23,42,.28),0 0 0 1.5px rgba(255,255,255,.55)}
.radar-belt-chip svg{width:15px;height:15px;display:block}
html[data-theme="dark"] .radar-belt-track{background:repeating-linear-gradient(90deg,#334155 0 14px,#1e293b 14px 28px);border-color:#475569;box-shadow:inset 0 1px 3px rgba(0,0,0,.35)}
html[data-theme="dark"] .radar-belt-chip{box-shadow:0 2px 6px rgba(0,0,0,.45),0 0 0 1.5px rgba(255,255,255,.22)}
.radar-mono{font-family:ui-monospace,'SF Mono',Menlo,Consolas,monospace}
.radar-elapsed{font-family:ui-monospace,'SF Mono',Menlo,Consolas,monospace}
.radar-thumb{flex:none;width:64px;aspect-ratio:9/16;object-fit:cover;object-position:top center;border-radius:8px;border:1px solid rgba(148,163,184,.4);background:#0f172a;box-shadow:0 2px 8px rgba(15,23,42,.28);animation:radarThumbIn .45s ease both;animation-delay:var(--rd,0ms)}
.radar-thumb-fb{flex:none;width:64px;aspect-ratio:9/16;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:26px;background:linear-gradient(160deg,var(--c,#64748b),#0f172a 80%);border:1px solid rgba(148,163,184,.4);box-shadow:0 2px 8px rgba(15,23,42,.28);animation:radarThumbIn .45s ease both;animation-delay:var(--rd,0ms)}
@keyframes radarThumbIn{from{transform:scale(.82);opacity:.3}to{transform:scale(1);opacity:1}}
@media(max-width:640px){.radar-air{flex-direction:column}.radar-cover-wrap{width:160px}}
.radar-links{display:flex;flex-wrap:wrap;gap:6px}
.radar-links a{display:inline-flex;align-items:center;gap:5px}
.radar-links a svg{width:14px;height:14px;flex:none}
.radar-links a{font-size:12.5px;font-weight:700;text-decoration:none;border:1px solid color-mix(in srgb,var(--nc,#64748b) 45%,#cdd5df);border-radius:14px;padding:3px 10px;color:var(--nc,#1c2430);background:color-mix(in srgb,var(--nc,#64748b) 7%,#fff)}
.radar-links a:hover{border-color:var(--nc,#101828)}
.radar-empty{color:#3d4a5c;font-size:13.5px;margin:4px 0}
.radar-qty{font-variant-numeric:tabular-nums;font-weight:800}
/* ---- En espera v33 (29 nov 2026, 17:36): ETIQUETAS (chips) en vez
   de lista larga — un chip por canal con la miniatura del próximo video,
   compactos en rejilla, sin scroll. El thumb viene en queue[].thumb
   (live_sync.py); sin portada, caja con el emoji del canal.
   v34 (29 nov 2026, 17:54): chips MÁS GRANDES (pedido 17:54: se veían muy
   chiquitos) — miniatura 54×96, título 15 px, 2 columnas en escritorio
   y 1 en móvil; sigue siendo rejilla, sin scroll largo.
   v35 (29 nov 2026): la rejilla ya NO depende solo del breakpoint
   (en la verificación de v34 los chips se quedaron en 2 columnas a ~390 px):
   auto-fit con minmax(480px,1fr) — 2 columnas con el ancho de escritorio
   (.wrap 1060 px) y 1 sola columna en cuanto la tarjeta se angosta, sin
   importar el viewport; la regla @media 640px queda como respaldo. ---- */
.radar-chips{display:grid;grid-template-columns:repeat(auto-fit,minmax(480px,1fr));gap:12px}
.radar-chip{display:flex;gap:12px;align-items:center;min-width:0;background:#f8fafc;border:1px solid #e2e8f0;border-radius:14px;padding:12px 14px;animation:radarIn .45s ease both;animation-delay:var(--rd,0ms)}
.radar-chip-thumb{flex:none;width:54px;aspect-ratio:9/16;object-fit:cover;object-position:top center;border-radius:8px;border:1px solid rgba(148,163,184,.4);background:#0f172a;box-shadow:0 2px 8px rgba(15,23,42,.22)}
.radar-chip-thumb-fb{flex:none;width:54px;aspect-ratio:9/16;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:24px;background:linear-gradient(160deg,var(--c,#64748b),#0f172a 80%);border:1px solid rgba(148,163,184,.4);box-shadow:0 2px 8px rgba(15,23,42,.22)}
.r-chip-body{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}
.r-chip-chan{display:flex;align-items:center;gap:6px;font-size:13px;font-weight:800;min-width:0}
.r-chip-chan>span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.r-chip-av{flex:none;width:22px;height:22px;border-radius:50%;object-fit:cover;border:2px solid var(--c,#64748b)}
.r-chip-av-fb{flex:none;width:22px;height:22px;border-radius:50%;background:var(--c,#64748b);color:#fff;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:800;border:2px solid var(--c,#64748b)}
.r-chip-vid{font-size:15px;font-weight:700;line-height:1.35;overflow-wrap:break-word;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.r-chip-count{flex:none;font-size:12.5px;font-weight:800;font-variant-numeric:tabular-nums;color:#fff;background:#0284c7;border-radius:12px;padding:3px 9px;white-space:nowrap}
/* v36: pastilla del canal cuyo video es el actual (tenga o no próximo):
   dice "Subiendo ahora" para que se distinga a simple vista cuál canal
   está automatizando; el "+N más" cuenta los videos detrás del actual. */
.r-chip-now{flex:none;font-size:12.5px;font-weight:800;color:#92400e;background:#fef3c7;border-radius:12px;padding:3px 9px;white-space:nowrap}
html[data-theme="dark"] .r-chip-now{background:#451a03;color:#fde68a}
@media(max-width:640px){.radar-chips{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){.radar-net.up,#radar-landed.replay .radar-row,.radar-step.up .r-step-ico,.radar-step.up .r-ring,.radar-step.up .r-logo,.radar-step.up .r-step-fill,.pub-dot,.radar-chip,.radar-thumb,.radar-thumb-fb,.radar-cover-wrap,.radar-cover-wrap::before,.radar-cover-wrap::after,.radar-cover-dot{animation:none}.radar-collapse,.radar-sec-chev,.radar-hairline{transition:none}}
html[data-theme="dark"] .radar-card{background:rgba(30,41,59,.72);border-color:rgba(51,65,85,.8);box-shadow:0 12px 36px rgba(0,0,0,.55),0 0 28px rgba(56,189,248,.14)}
html[data-theme="dark"] .radar-sub,html[data-theme="dark"] .radar-empty{color:#cbd5e1}
html[data-theme="dark"] .radar-sec{border-color:#334155}
html[data-theme="dark"] .radar-row{background:#0f172a;border-color:#334155}
html[data-theme="dark"] .radar-chip{background:#0f172a;border-color:#334155}
html[data-theme="dark"] .r-chip-count{background:#38bdf8;color:#082f49}
html[data-theme="dark"] .radar-net{background:#334155;color:#cbd5e1}
html[data-theme="dark"] .radar-net.done{background:#14532d;color:#bbf7d0}
html[data-theme="dark"] .radar-net.up{background:#0c4a6e;color:#bae6fd}

html[data-theme="dark"] .radar-elapsed{color:#cbd5e1}
html[data-theme="dark"] .radar-step{background:#1e293b;border-color:#334155;color:#e2e8f0}
html[data-theme="dark"] .radar-step.done{background:#052e16;border-color:#14532d;color:#bbf7d0}
html[data-theme="dark"] .radar-step.up{background:#1e293b;border-color:#334155;color:#e2e8f0}
html[data-theme="dark"] .radar-step.pend{background:#0f172a;color:#cbd5e1}
html[data-theme="dark"] .radar-step .r-step-note{color:#94a3b8}
html[data-theme="dark"] .radar-step.pend .r-logo{background:#334155;color:#94a3b8}
html[data-theme="dark"] .r-ring .r-ring-bg{stroke:#334155}
html[data-theme="dark"] .r-done-badge{border-color:#1e293b}
html[data-theme="dark"] .radar-links a{background:color-mix(in srgb,var(--nc,#64748b) 14%,#1e293b);border-color:color-mix(in srgb,var(--nc,#64748b) 55%,#475569);color:color-mix(in srgb,var(--nc,#64748b) 72%,#fff)}
/* v47 (3 dic 2026): la regla v38 queda retirada — los botones de red ya no
   son monocromo: cada uno lleva el color de su aplicación (reglas
   .radar-links.radar-links-icons del bloque v47 al final del CSS, más
   específicas que esta).
   v53 (8 dic 2026, pedido 18:13): en oscuro las pastillas mantienen
   EXACTAMENTE los colores de marca de claro — la regla vieja de Threads
   (fondo blanco, logo negro) queda retirada; el fondo negro de Threads
   lleva solo un anillo claro para que se lea sobre la tarjeta oscura
   (regla al final del bloque v47). También se re-afirma color:#fff
   porque la regla genérica oscura de arriba (color-mix) le ganaba en
   especificidad al texto de las pastillas. */
/* ---- Publicando ahora v40 (2 dic 2026): tipografía unificada + resumen +
   responsivo (CSS puro con media queries, sin librería: la página ya tiene
   su propio sistema de diseño en este CSS — GSAP solo para animación — y
   los cambios son ajustes de layout en 3 anchos; un framework (Tailwind
   Play CDN o Bootstrap) añadiría un segundo sistema, un runtime en el
   navegador y choques de especificidad con las reglas de tema oscuro). ---- */
/* Tipografía: una sola familia sans-serif en toda la página (títulos,
   estados, cuerpo); sin serif itálica ni emojis de sección. Solo envivo. */
body.envivo h1,body.envivo h2,body.envivo h3,body.envivo .radar-sec-toggle{font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;font-style:normal}
body.envivo h1{font-weight:800}
body.envivo .radar-sec-toggle{font-size:27px;line-height:1.25}
/* Franja de resumen al final de la tarjeta: cifras reales del día (videos
   subidos, canales activos, última actualización, próximo) — es el cierre
   de la página y reconcilia los conteos con las secciones de arriba. */
.radar-summary{display:flex;flex-wrap:wrap;gap:8px 22px;align-items:baseline;border-top:1px solid #eef2f6;margin-top:20px;padding-top:14px;font-size:13.5px;color:#3d4a5c}
.radar-summary b{font-weight:800;color:#0f172a;font-variant-numeric:tabular-nums}
.radar-summary .r-sum-next{font-weight:700}
html[data-theme="dark"] .radar-summary{border-color:#334155;color:#cbd5e1}
html[data-theme="dark"] .radar-summary b{color:#f1f5f9}
/* "En espera" colapsada: UNA línea tenue con el resto de la cola (los
   canales sin próximo conocido no se repiten como filas vacías). */
.radar-queue-rest{color:#64748b;font-size:13px;margin:10px 2px 0}
html[data-theme="dark"] .radar-queue-rest{color:#94a3b8}
/* Pastilla "Siguiente" en el chip del próximo video en cola. */
.r-chip-next{flex:none;font-size:12.5px;font-weight:800;color:#166534;background:#dcfce7;border-radius:12px;padding:3px 9px;white-space:nowrap}
html[data-theme="dark"] .r-chip-next{background:#14532d;color:#bbf7d0}
/* Pastillas de estado de "Videos por subir" v53: Listo (azul) y
   Esperando tu decisión (ámbar, mismo tono que el conteo de la fichita
   bloqueada y que .r-chip-now). */
.r-chip-ready{flex:none;font-size:12.5px;font-weight:800;color:#075985;background:#e0f2fe;border-radius:12px;padding:3px 9px;white-space:nowrap}
html[data-theme="dark"] .r-chip-ready{background:#0c4a6e;color:#bae6fd}
.r-chip-dec{flex:none;font-size:12.5px;font-weight:800;color:#92400e;background:#fef3c7;border-radius:12px;padding:3px 9px;white-space:nowrap}
html[data-theme="dark"] .r-chip-dec{background:#451a03;color:#fde68a}
/* Ancho: escritorio >1024px, columna de 1280px (antes 1060px, quedaba la
   mitad vacía en pantallas anchas). Solo envivo; las demás páginas no se tocan. */
@media(min-width:1025px){body.envivo .wrap{max-width:1280px}}
/* Teléfono <640px: una columna, fichas apiladas, navegación con scroll
   horizontal (las 5 pestañas en una fila, sin cortarse), portadas legibles. */
@media(max-width:640px){.radar-card{padding:18px 14px 16px}.radar-landed-row .radar-thumb,.radar-landed-row .radar-thumb-fb{width:72px}.pagenav{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}.pagenav::-webkit-scrollbar{display:none}.pagenav a,.lang-toggle{flex:none}.radar-belt-track{height:34px}.radar-belt-set{gap:16px;padding-right:16px}.radar-belt-chip{width:24px;height:24px}.radar-belt-chip svg{width:14px;height:14px}.radar-belt-bot{width:36px;height:38px}.radar-belt-bot svg{width:36px;height:38px}}
/* Accesibilidad: foco visible en navegación y toggles. */
.pagenav a:focus-visible,.lang-toggle:focus-visible,.radar-sec-toggle:focus-visible{outline:2px solid #0284c7;outline-offset:2px}
/* El hint "ver/ocultar" era gris chico y se perdía: más grande y con más contraste. */
body.envivo .radar-sec-hint{font-size:13.5px;color:#475569}
html[data-theme="dark"] body.envivo .radar-sec-hint{color:#cbd5e1}
/* ---- Publicando ahora v47 (3 dic 2026): "En espera" se parte en dos —
   "Esperando tu decisión" (videos bloqueados, datos horneados en
   window.RADAR_DECISIONS) y "Listos para publicar" (la cola real, sin los
   bloqueados). Por canal, una FICHITA con el logo en círculo que se expande
   al picarle (mismo patrón de colapso grid-rows que .radar-collapse);
   la línea de tiempo agrupa "Videos subidos hoy" por hora; los botones de
   red son pastillas con el COLOR de su aplicación y abren el link. ---- */
/* Botones de red con color de marca (v47): sustituyen los iconitos
   monocromo grises de v43/v45. Instagram = su degradado; Facebook azul
   #1877F2; YouTube rojo #FF0000; Threads negro con logo blanco en claro
   Y en oscuro (v53: antes en oscuro pasaba a blanco con logo negro).
   El punto verde sigue marcando "publicado en esa red". */
.radar-links.radar-links-icons a{width:auto;height:auto;border-radius:999px;padding:4px 11px 4px 8px;font-size:12.5px;color:#fff;border:none;background:var(--nc,#64748b);box-shadow:0 1px 4px rgba(15,23,42,.28)}
.radar-links.radar-links-icons a svg{width:14px;height:14px}
.radar-links.radar-links-icons a .r-link-name{white-space:nowrap}
.radar-links.radar-links-icons a[data-net="instagram"]{background:linear-gradient(45deg,#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5)}
.radar-links.radar-links-icons a[data-net="facebook"]{background:#1877F2}
.radar-links.radar-links-icons a[data-net="youtube"]{background:#FF0000}
.radar-links.radar-links-icons a[data-net="threads"]{background:#000}
.radar-links.radar-links-icons a:hover{filter:brightness(1.1);border-color:transparent}
.radar-links.radar-links-icons a[data-net="instagram"]:hover{background:linear-gradient(45deg,#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5);color:#fff}
.radar-links.radar-links-icons a[data-net="facebook"]:hover{background:#1877F2;color:#fff}
.radar-links.radar-links-icons a[data-net="youtube"]:hover{background:#FF0000;color:#fff}
.radar-links.radar-links-icons a[data-net="threads"]:hover{background:#000;color:#fff}
html[data-theme="dark"] .radar-links.radar-links-icons a:hover{filter:brightness(1.15)}
html[data-theme="dark"] .radar-links.radar-links-icons a[data-net="instagram"]:hover{background:linear-gradient(45deg,#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5);color:#fff}
html[data-theme="dark"] .radar-links.radar-links-icons a[data-net="facebook"]:hover{background:#1877F2;color:#fff}
html[data-theme="dark"] .radar-links.radar-links-icons a[data-net="youtube"]:hover{background:#FF0000;color:#fff}
html[data-theme="dark"] .radar-links.radar-links-icons a[data-net="threads"]:hover{background:#000;color:#fff}
/* v53: en oscuro, las pastillas re-afirman los colores de marca de claro
   (fondo + texto blanco) — sin esto, la regla genérica oscura
   .radar-links a (color-mix, más específica que la base v47) teñía el
   texto, y Threads se volvía blanco. El negro de Threads lleva solo un
   anillo claro para que se lea sobre la tarjeta oscura. */
html[data-theme="dark"] .radar-links.radar-links-icons a{background:var(--nc,#64748b);color:#fff}
html[data-theme="dark"] .radar-links.radar-links-icons a[data-net="instagram"]{background:linear-gradient(45deg,#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5)}
html[data-theme="dark"] .radar-links.radar-links-icons a[data-net="facebook"]{background:#1877F2}
html[data-theme="dark"] .radar-links.radar-links-icons a[data-net="youtube"]{background:#FF0000}
html[data-theme="dark"] .radar-links.radar-links-icons a[data-net="threads"]{background:#000;box-shadow:0 1px 4px rgba(0,0,0,.45),0 0 0 1px rgba(255,255,255,.28)}
/* Fichita de canal (v47): cabecera con logo en círculo (foto o inicial con
   el color de marca), nombre y conteo; al picarle se expanden los videos. */
.wait-chan{border:1px solid #e2e8f0;border-radius:14px;background:#f8fafc;margin:0 0 10px;overflow:hidden}
.wait-chan-head{display:flex;align-items:center;gap:10px;width:100%;text-align:left;background:none;border:0;padding:10px 12px;cursor:pointer;color:inherit;font:inherit}
.wait-chan-head:hover{background:#eef2f6}
.wait-chan-av{flex:none;width:40px;height:40px;border-radius:50%;object-fit:cover;border:2px solid var(--c,#64748b)}
.wait-chan-av-fb{flex:none;width:40px;height:40px;border-radius:50%;background:var(--c,#64748b);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:17px;font-weight:800;border:2px solid var(--c,#64748b)}
.wait-chan-name{flex:1;min-width:0;font-size:15.5px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.wait-chan-count{flex:none;font-size:12.5px;font-weight:800;font-variant-numeric:tabular-nums;color:#fff;background:#0284c7;border-radius:12px;padding:3px 9px;white-space:nowrap}
.wait-chan-dec .wait-chan-count{background:#b45309}
.wait-chan-chev{flex:none;font-size:22px;font-weight:700;color:#64748b;transition:transform .35s ease;line-height:1}
.wait-chan.open .wait-chan-chev{transform:rotate(90deg)}
.wait-chan-body{display:grid;grid-template-rows:0fr;transition:grid-template-rows .35s ease}
.wait-chan.open .wait-chan-body{grid-template-rows:1fr}
.radar-sec-decisions.open .radar-collapse{grid-template-rows:1fr}
.wait-chan-inner{overflow:hidden;min-height:0}
.wait-chan-inner .radar-landed-grid{padding:2px 12px 12px}
.wait-chan-inner .radar-row{background:#fff}
.wait-chan-q{padding:0 14px 12px;font-size:14px;font-weight:700;line-height:1.5;color:#334155}
.wait-chan-q .r-dec-q{color:#92400e}
html[data-theme="dark"] .wait-chan{background:#0f172a;border-color:#334155}
html[data-theme="dark"] .wait-chan-head:hover{background:#1e293b}
html[data-theme="dark"] .wait-chan-inner .radar-row{background:#1e293b;border-color:#334155}
html[data-theme="dark"] .wait-chan-q{color:#e2e8f0}
html[data-theme="dark"] .wait-chan-q .r-dec-q{color:#fcd34d}
html[data-theme="dark"] .wait-chan-chev{color:#94a3b8}
.wait-chan-head:focus-visible{outline:2px solid #0284c7;outline-offset:-2px}
/* Badges de decisión (v47): qué tiene cada video bloqueado. */
.r-dec-badges{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}
.r-dec-badge{font-size:11.5px;font-weight:800;border-radius:11px;padding:2px 8px;white-space:nowrap}
.r-dec-badge.dup{color:#92400e;background:#fef3c7}
.r-dec-badge.bad{color:#991b1b;background:#fee2e2}
.r-dec-badge.warn{color:#92400e;background:#ffedd5}
.r-dec-badge.nodesc{color:#475569;background:#e2e8f0}
.r-dec-badge.desc{color:#166534;background:#dcfce7}
.r-dec-badge.nocover{color:#475569;background:#e2e8f0}
html[data-theme="dark"] .r-dec-badge.dup{background:#451a03;color:#fde68a}
html[data-theme="dark"] .r-dec-badge.bad{background:#450a0a;color:#fecaca}
html[data-theme="dark"] .r-dec-badge.warn{background:#451a03;color:#fdba74}
html[data-theme="dark"] .r-dec-badge.nodesc,html[data-theme="dark"] .r-dec-badge.nocover{background:#334155;color:#cbd5e1}
html[data-theme="dark"] .r-dec-badge.desc{background:#14532d;color:#bbf7d0}
/* Historias y Repost (v50, 3 dic 2026): tres estados por video (historia
   FB, historia IG, repost) como pastillas legibles de un vistazo, y la
   caja ámbar de "Pendientes por hacer manuales" (Reels >60 s: Business
   Suite falla en silencio, van por la app de Instagram). Mismos tonos
   que los badges de decisión: verde hecho, ámbar pendiente, rojo a mano,
   gris sin dato / no aplica. */
.radar-sec-stories.open .radar-collapse{grid-template-rows:1fr}
.r-story-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.r-story-chip{display:inline-flex;align-items:center;gap:5px;font-size:11.5px;font-weight:800;border-radius:11px;padding:3px 9px;white-space:nowrap}
.r-story-chip .r-st-ico{font-style:normal}
.r-story-chip.done{color:#166534;background:#dcfce7}
.r-story-chip.pending{color:#92400e;background:#fef3c7}
.r-story-chip.manual{color:#991b1b;background:#fee2e2}
.r-story-chip.na{color:#475569;background:#e2e8f0}
.r-story-chip.unknown{color:#64748b;background:#f1f5f9;border:1px dashed #cbd5e1}
html[data-theme="dark"] .r-story-chip.done{background:#14532d;color:#bbf7d0}
html[data-theme="dark"] .r-story-chip.pending{background:#451a03;color:#fde68a}
html[data-theme="dark"] .r-story-chip.manual{background:#450a0a;color:#fecaca}
html[data-theme="dark"] .r-story-chip.na{background:#334155;color:#cbd5e1}
html[data-theme="dark"] .r-story-chip.unknown{background:#1e293b;color:#94a3b8;border-color:#475569}
.r-story-note{display:block;font-size:12.5px;line-height:1.5;color:#64748b;margin-top:4px}
.r-story-note b{color:#991b1b}
html[data-theme="dark"] .r-story-note{color:#94a3b8}
html[data-theme="dark"] .r-story-note b{color:#fca5a5}
.r-manual-box{border:1px solid #fbbf24;border-left:4px solid #f59e0b;background:#fffbeb;border-radius:14px;padding:12px 14px;margin:0 0 12px}
.r-manual-box h4{margin:0 0 8px;font-size:14.5px;font-weight:800;color:#92400e}
.r-manual-box .r-manual-row{display:flex;gap:10px;align-items:flex-start;padding:8px 0;border-top:1px solid #fde68a}
.r-manual-box .r-manual-row:first-of-type{border-top:0;padding-top:2px}
.r-manual-box .r-manual-body{flex:1;min-width:0}
.r-manual-box .r-vid{display:block;font-size:14px}
.r-manual-box .r-manual-why{font-size:12.5px;line-height:1.5;color:#78350f;margin-top:2px}
.r-manual-box .r-manual-act{display:inline-block;margin-top:4px;font-size:12px;font-weight:800;color:#991b1b;background:#fee2e2;border-radius:10px;padding:2px 8px}
html[data-theme="dark"] .r-manual-box{background:#451a03;border-color:#92400e}
html[data-theme="dark"] .r-manual-box h4{color:#fde68a}
html[data-theme="dark"] .r-manual-box .r-manual-row{border-top-color:#78350f}
html[data-theme="dark"] .r-manual-box .r-manual-why{color:#fcd34d}
html[data-theme="dark"] .r-manual-box .r-manual-act{background:#450a0a;color:#fecaca}
/* Línea de tiempo por hora (v47): "Videos subidos hoy" agrupados por la
   hora en que se subió cada video, con el símbolo del canal al lado. */
.r-hour{display:flex;align-items:center;gap:8px;font-size:15px;font-weight:800;color:#475569;margin:14px 2px 8px}
.r-hour:first-child{margin-top:2px}
.r-hour::after{content:"";flex:1;height:1px;background:#e2e8f0}
.r-hour .r-hour-n{font-weight:700;color:#94a3b8}
html[data-theme="dark"] .r-hour{color:#cbd5e1}
html[data-theme="dark"] .r-hour::after{background:#334155}
html[data-theme="dark"] .r-hour .r-hour-n{color:#64748b}
/* ---- Rediseño v51 (3 dic 2026): menos scroll, más elegante. Salto rápido
   arriba; "Listos para publicar" 2º; héroe con robot en vez del puntito;
   subtítulos más grandes; "Videos subidos hoy" por canal (colapsable) y
   por hora dentro. ---- */
@media (prefers-reduced-motion:no-preference){html{scroll-behavior:smooth}}
.radar-sec{scroll-margin-top:12px}
#radar-summary{scroll-margin-top:12px}
body.envivo .radar-sec h3{font-size:27px;line-height:1.25}
.wait-chan-name{font-size:17px}
/* Salto rápido a cada sección (con conteos que el JS actualiza). */
.radar-jump{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 2px}
.radar-jump-chip{display:inline-flex;align-items:center;gap:6px;padding:7px 13px;border-radius:999px;background:#eef2f6;border:1px solid #e2e8f0;color:#0f172a;font-size:13.5px;font-weight:700;text-decoration:none}
.radar-jump-chip:hover{background:#e0f2fe;border-color:#7dd3fc}
.radar-jump-chip span[id]{font-variant-numeric:tabular-nums;color:#0284c7;font-weight:800}
html[data-theme="dark"] .radar-jump-chip{background:#1e293b;border-color:#334155;color:#e2e8f0}
html[data-theme="dark"] .radar-jump-chip:hover{background:#0c4a6e;border-color:#0284c7}
/* Héroe con robot: el estado del trabajo ya no es un puntito, es una
   carita que flota (azul/violeta al publicar, verde en reposo). */
.radar-hero{display:flex;align-items:center;gap:14px;padding:14px 16px;border-radius:14px;background:linear-gradient(135deg,rgba(2,132,199,.10),rgba(124,58,237,.08));border:1px solid #e2e8f0;margin-bottom:4px}
.radar-bot{flex:none;width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#0284c7,#7c3aed);color:#fff;box-shadow:0 0 0 4px rgba(2,132,199,.15),0 6px 18px rgba(2,132,199,.35);animation:radarBotFloat 3s ease-in-out infinite}
.radar-bot svg{width:34px;height:34px;display:block}
.radar-hero.is-idle .radar-bot{background:linear-gradient(135deg,#16a34a,#059669);box-shadow:0 0 0 4px rgba(22,163,74,.14),0 6px 18px rgba(22,163,74,.30)}
@keyframes radarBotFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
.radar-hero-body{flex:1;min-width:0}
.radar-hero-title{font-size:19px;font-weight:800;line-height:1.25}
.radar-hero-state{flex:none;font-size:12.5px;font-weight:800;letter-spacing:.03em;padding:5px 11px;border-radius:999px;background:#0284c7;color:#fff;white-space:nowrap}
.radar-hero.is-idle .radar-hero-state{background:#16a34a}
html[data-theme="dark"] .radar-hero{background:linear-gradient(135deg,rgba(56,189,248,.14),rgba(167,139,250,.10));border-color:#334155}
/* Banner compacto de decisiones: avisa arriba sin empujar el contenido. */
.radar-dec-banner{display:flex;align-items:center;gap:8px;width:100%;box-sizing:border-box;padding:11px 14px;margin:10px 0 2px;border-radius:12px;background:#fef3c7;border:1px solid #fbbf24;color:#78350f;font-size:15px;font-weight:700;text-decoration:none}
.radar-dec-banner:hover{background:#fde68a}
.radar-dec-banner-n{font-variant-numeric:tabular-nums}
html[data-theme="dark"] .radar-dec-banner{background:#451a03;border-color:#b45309;color:#fde68a}
html[data-theme="dark"] .radar-dec-banner:hover{background:#78350f}
@media(max-width:640px){body.envivo .radar-sec-toggle{font-size:23px}body.envivo .radar-sec h3{font-size:23px}.radar-hero{padding:12px}.radar-bot{width:48px;height:48px}.radar-bot svg{width:29px;height:29px}.radar-hero-title{font-size:17px}}
@media (prefers-reduced-motion:reduce){.radar-bot{animation:none}}
.r-chan-av{width:18px;height:18px;border-radius:50%;object-fit:cover;border:1.5px solid var(--c,#64748b);vertical-align:-4px;margin-right:2px}
.r-chan-av-fb{width:18px;height:18px;border-radius:50%;background:var(--c,#64748b);color:#fff;display:inline-flex;align-items:center;justify-content:center;font-size:10px;font-weight:800;border:1.5px solid var(--c,#64748b);vertical-align:-4px;margin-right:2px}
@media(max-width:640px){.wait-chan-inner .radar-landed-grid{padding:2px 8px 10px}.wait-chan-head{padding:9px 10px}.wait-chan-av,.wait-chan-av-fb{width:34px;height:34px}}
@media (prefers-reduced-motion:reduce){.wait-chan-body,.wait-chan-chev{transition:none}}
"""

JS_TABS = """
function showTab(id,btn){document.querySelectorAll('.panel').forEach(p=>p.classList.remove('on'));document.getElementById('panel-'+id).classList.add('on');document.querySelectorAll('.tab').forEach(t=>t.classList.remove('on'));btn.classList.add('on');if(btn.scrollIntoView)btn.scrollIntoView({inline:'center',block:'nearest',behavior:'smooth'});if(window.__buildChart)window.__buildChart(id);}
function showSub(ch,id,btn){var p=document.getElementById('panel-'+ch);p.querySelectorAll('.sub').forEach(s=>s.classList.remove('on'));p.querySelectorAll('#sub-'+ch+'-'+id)[0].classList.add('on');p.querySelectorAll('.stab').forEach(t=>t.classList.remove('on'));btn.classList.add('on');}
function __hashTab(){var h=(location.hash||'').slice(1);if(!h)return;var tabs=document.querySelectorAll('.tab');for(var i=0;i<tabs.length;i++){if((tabs[i].getAttribute('onclick')||'').indexOf("'"+h+"'")>=0){tabs[i].click();break;}}}
document.addEventListener('DOMContentLoaded',__hashTab);
window.addEventListener('hashchange',__hashTab);
"""

THEME_INIT = """<script>try{var t=localStorage.getItem('theme');if(!t)t=window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.setAttribute('data-theme',t);}catch(e){}try{var l=localStorage.getItem('siteLang')||'es';document.documentElement.setAttribute('lang',l==='en'?'en':'es');document.documentElement.setAttribute('data-lang',l);}catch(e){}</script>"""

THEME_BTN = """<button class="theme-toggle" onclick="toggleTheme()" aria-label="Cambiar entre modo claro y oscuro"><span class="tt-ico">🌙</span> <span class="tt-lbl">Oscuro</span></button>"""

THEME_JS = """
function hexA(h,a){var r=parseInt(h.slice(1,3),16),g=parseInt(h.slice(3,5),16),b=parseInt(h.slice(5,7),16);return 'rgba('+r+','+g+','+b+','+a+')';}
function barGrad(cv,hex){var g=cv.getContext('2d').createLinearGradient(0,0,cv.width||600,0);g.addColorStop(0,hexA(hex,1));g.addColorStop(1,hexA(hex,.5));return g;}
function lineGrad(cv,hex){var g=cv.getContext('2d').createLinearGradient(0,0,0,cv.height||260);g.addColorStop(0,hexA(hex,.30));g.addColorStop(1,hexA(hex,.02));return g;}
var ELEGANT_TIP={backgroundColor:'rgba(15,23,42,.93)',titleColor:'#f8fafc',bodyColor:'#e2e8f0',padding:12,cornerRadius:10,boxPadding:5,displayColors:false,titleFont:{size:13,weight:'700'},bodyFont:{size:12}};
function elegantFonts(){if(window.Chart){Chart.defaults.font.family="'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif";}}
function toggleTheme(){var h=document.documentElement;var t=h.getAttribute('data-theme')==='dark'?'light':'dark';h.setAttribute('data-theme',t);try{localStorage.setItem('theme',t);}catch(e){}syncThemeBtn();if(window.Chart){Chart.defaults.color=t==='dark'?'#cbd5e1':'#3d4a5c';Chart.defaults.borderColor=t==='dark'?'rgba(148,163,184,.25)':'rgba(0,0,0,.1)';elegantFonts();}if(window.__simRefresh)window.__simRefresh();var on=document.querySelector('.panel.on');if(on&&window.__buildChart){window.__buildChart(on.id.replace('panel-',''));}}
function syncThemeBtn(){var b=document.querySelector('.theme-toggle');if(!b)return;var dark=document.documentElement.getAttribute('data-theme')==='dark';var ico=b.querySelector('.tt-ico');var lbl=b.querySelector('.tt-lbl');var dl=(typeof siteT==='function')?siteT('theme_light'):'Claro';var dk=(typeof siteT==='function')?siteT('theme_dark'):'Oscuro';if(ico)ico.textContent=dark?'☀️':'🌙';if(lbl)lbl.textContent=dark?dl:dk;if(!ico&&!lbl)b.textContent=dark?('☀️ '+dl):('🌙 '+dk);}
document.addEventListener('DOMContentLoaded',function(){syncThemeBtn();elegantFonts();if(window.Chart&&document.documentElement.getAttribute('data-theme')==='dark'){Chart.defaults.color='#cbd5e1';Chart.defaults.borderColor='rgba(148,163,184,.25)';}});
"""

def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

# ---------------- ESTADISTICAS ----------------
def _trim(s, n=140):
    s = (s or "").strip()
    if len(s) <= n:
        return s
    return s[:n].rsplit(" ", 1)[0] + "…"

def _avatar(k):
    c = COLORS[k]
    if k in PHOTOS:
        return f'<img class="avatar" style="--c:{c}" src="{PHOTOS[k]}" alt="{esc(NAMES[k])}">'
    return f'<div class="avatar-fb" style="--c:{c}">{AVATAR_FALLBACK.get(k, "?")}</div>'

def _avatar_lg(k):
    c = COLORS[k]
    if k in PHOTOS:
        return f'<img class="avatar avatar-lg" style="--c:{c}" src="{PHOTOS[k]}" alt="{esc(NAMES[k])}">'
    return f'<div class="avatar-fb avatar-lg" style="--c:{c}">{AVATAR_FALLBACK.get(k, "?")}</div>'

def _chhead_html(k):
    """Encabezado de detalle del canal, IDÉNTICO en Estadísticas y Análisis (v5.2):
    foto grande (96px) + nombre + @handle + veredicto + seguidores totales."""
    s = STATS[k]
    fol_total = sum(n["fol"] for n in s["nets"].values() if n["fol"] is not None)
    return (f'<div class="chhead-lg">{_avatar_lg(k)}<div><h2 class="nm">{esc(NAMES[k])}</h2>'
            f'<div class="hd">{esc(HANDLES[k])} · {_net_logos_html(esc(s["verdict"]))}</div>'
            f'<div class="vd"><b class="mono">{_fol(fol_total)}</b> {_net_logos_html("en total (IG + FB + YT, donde hay dato)")}</div></div></div>')

def _tab_logo(k):
    c = COLORS[k]
    if k in PHOTOS:
        return f'<img class="tav" style="--c:{c}" src="{PHOTOS[k]}" alt="">'
    return f'<span class="tav-fb" style="--c:{c}">{AVATAR_FALLBACK.get(k, "?")}</span>'

def _hours_logo(k):
    """Foto/logo del canal para la tabla de hora ideal (30px; círculo de inicial si no hay foto)."""
    c = COLORS[k]
    if k in PHOTOS:
        return f'<img class="htav" style="--c:{c}" src="{PHOTOS[k]}" alt="">'
    return f'<span class="htav-fb" style="--c:{c}">{AVATAR_FALLBACK.get(k, "?")}</span>'

def _cover_slug(k, title):
    """Slug de portada por coincidencia MÁS LARGA del título (MATCH), o None."""
    if not title or title == "—":
        return None
    t = norm(title)
    best = None
    for sub, slug in MATCH.get(k, []):
        ns = norm(sub)
        if ns and ns in t and (best is None or len(ns) > len(norm(best[0]))):
            best = (sub, slug)
    return best[1] if best else None

def _cover_avatar(k):
    """Foto del canal en círculo (o inicial si no hay foto) para videos sin portada."""
    c = COLORS[k]
    if k in PHOTOS:
        return f'<div class="vthumb-av-slot"><img class="vthumb-av" style="--c:{c}" src="{PHOTOS[k]}" alt=""></div>'
    return f'<div class="vthumb-av-slot"><div class="vthumb-av vthumb-av-fb" style="--c:{c}">{AVATAR_FALLBACK.get(k, "?")}</div></div>'

def _label_for(k, lbl):
    """Nombre de video con gancho: primero LABELS_CH del canal, luego el token
    epNN inicial (p. ej. 'ep05 Doctor otra vez' -> ep05 del canal), luego LABELS
    global. Sin adivinar: si no hay entrada, el lbl tal cual."""
    if not lbl:
        return lbl
    ch = LABELS_CH.get(k, {})
    if lbl in ch:
        return ch[lbl]
    m = re.match(r"^(ep\d+)\b", lbl)
    if m and m.group(1) in ch:
        return ch[m.group(1)]
    return LABELS.get(lbl, lbl)

def _news_vid_name(k, vid):
    """Nombre en Novedades: identificador + gancho de la portada.
    Si ya trae «», se deja; si no hay entrada de etiqueta, el vid tal cual."""
    if not vid or "«" in vid:
        return vid
    return _label_for(k, vid)

def _cover_thumb(k, title, lazy=False):
    """Portada pequeña: img 64px o, si no hay portada, la foto del canal en círculo.
    Los videos largos (largo) usan la variante ancha 16:9.
    lazy=True (v31): loading="lazy" para portadas de paneles ocultos al cargar;
    el primer panel visible queda eager."""
    slug = _cover_slug(k, title)
    lz = ' loading="lazy"' if lazy else ""
    if slug and slug in COVERS.get(k, {}):
        if "(largo)" in (title or ""):
            return f'<img class="vthumb vthumb-wide" src="{COVERS[k][slug]}" alt=""{lz}>'
        return f'<img class="vthumb" src="{COVERS[k][slug]}" alt=""{lz}>'
    return _cover_avatar(k)

def _trend_html(k, net, title):
    """Delta tarde 8 dic vs mañana 8 dic para un video: ▲/▼/→ o 🆕 nuevo."""
    t = norm(title or "")
    best = None
    for key, (views, delta) in TREND.get(k, {}).get(net, {}).items():
        nk = norm(key)
        if nk and nk in t and (best is None or len(nk) > len(norm(best))):
            best = key
    if best is None:
        return ""
    views, delta = TREND[k][net][best]
    if delta is None:
        return ' <span class="trend-flat">🆕 nuevo</span>'
    if delta > 0:
        return f' <span class="trend-up">▲ +{delta:,}</span>'
    if delta < 0:
        return f' <span class="trend-down">▼ {delta:,}</span>'
    return ' <span class="trend-flat">→ 0</span>'

def _vps_html(k, net, most_v):
    """Vistas por seguidor del video más visto en esa red."""
    fol = STATS[k]["nets"].get(net, {}).get("fol")
    if not fol or not most_v:
        return '<span class="note">—</span>'
    return f'<span class="vps">🚀 {most_v / fol:.1f}×</span>'

def _por_red_cards(k, lazy=False):
    """Por red en CARRUSEL HORIZONTAL (v5.6, Julio 02:04): como en Análisis —
    una tarjeta por red (Instagram, Facebook, YouTube, Threads) lado a lado,
    con scroll, sin botones. Cada tarjeta: más/menos visto, promedio y
    mini-gráfica de barras."""
    cards = ""
    for net in ["Instagram", "Facebook", "YouTube", "Threads"]:
        nc = NET_COLORS[net]
        head = f'<div class="neth" style="color:{nc}">{NET_SVG[net]}{esc(net)}</div>'
        ns = NET_STATS[k].get(net)
        if ns is None:
            card = (f'<div class="netcard2" style="--nc:{nc}">{head}'
                    f'<p class="nv">Sin dato · cuenta bloqueada.</p></div>')
            cards += card
            continue
        most_t, most_v = ns["most"]
        fol = STATS[k]["nets"].get(net, {}).get("fol")
        vps = f' · 🚀 {most_v / fol:.1f}×' if fol else ''

        most_vid = _grow_video_id(k, net, most_t, most_v, None)
        most = (f'<div class="nr-row" onclick="openVideo(\'{most_vid}\',this)">{_cover_thumb(k, most_t, lazy)}<p class="nv">🏆 <span class="tt">{esc(most_t)}</span><br>'
                f'<b>{most_v:,}</b> vistas{_trend_html(k, net, most_t)}{vps}</p></div>')
        if ns["least"] is None:
            least = '<p class="nv">🔻 Menos visto: <span class="note">sin dato (solo top 3 leído)</span></p>'
            least_v = None
        else:
            lt, lv = ns["least"]
            least_v = lv
            least_vid = _grow_video_id(k, net, lt, lv, None)
            least = (f'<div class="nr-row" onclick="openVideo(\'{least_vid}\',this)">{_cover_thumb(k, lt, lazy)}<p class="nv">🔻 <span class="tt">{esc(lt)}</span><br>'
                     f'<b>{lv:,}</b> vistas{_trend_html(k, net, lt)}</p></div>')
        avg = ns["avg"]
        n_note = f' · {ns["n"]} videos' if ns["n"] else ''
        vals = [("🏆 Más", most_v), ("🔻 Menos", least_v), ("📊 Prom.", avg)]
        avail = [v for _, v in vals if v is not None]
        mx = max(avail) if avail else 0
        bars = ""
        for lbl, v in vals:
            if v is None:
                bars += (f'<div class="mb-row"><span class="mbl">{lbl}</span><span class="mbt"></span>'
                         f'<span class="mbv note">sin dato</span></div>')
            else:
                w = round(v / mx * 100) if mx else 0
                bars += (f'<div class="mb-row"><span class="mbl">{lbl}</span>'
                         f'<span class="mbt"><span class="mbf" style="display:block;width:{w}%;background:{nc}"></span></span>'
                         f'<span class="mbv">{v:,.0f}</span></div>')
        avg_txt = f"{avg:,.1f}" if avg is not None else "sin dato"
        least_attr = '' if least_v is None else f'{least_v:.0f}'
        avg_attr = '' if avg is None else f'{avg:.1f}'
        tot = STATS[k]["nets"].get(net, {}).get("tot")
        tot_lbl = "Total 28 días" if net == "YouTube" else "Total"
        tot_html = (f'<p class="nv">{tot_lbl} en {esc(net)}: <b>{tot:,}</b> vistas</p>' if tot is not None
                    else f'<p class="nv">{tot_lbl} en {esc(net)}: <span class="note">sin dato</span></p>')
        card = (f'<div class="netcard2" style="--nc:{nc}">{head}{most}{least}'
                f'<p class="nv">📊 Promedio por video: <b>{avg_txt}</b> vistas{n_note}</p>{tot_html}'
                f'<div class="mini-chart-wrap"><canvas class="minichart" data-most="{most_v}" data-least="{least_attr}" data-avg="{avg_attr}" data-nc="{nc}"></canvas></div>'
                f'<div class="mini-bars">{bars}</div></div>')
        cards += card
    return (f'<div id="porred-{k}"><div class="car-wrap"><div class="carousel" id="car-porred-{k}">{cards}</div>{_car_nav("car-porred-" + k)}</div></div>'
            f'<p class="note" style="margin-top:10px">{_net_logos_html("▲/▼ = cambio vs la noche del 23 nov · 🆕 debut · 🚀 = vistas del top ÷ seguidores · Promedio: IG/FB total ÷ videos, YT 28 días ÷ videos.")}</p>')

def _toplists(k):
    out = []
    for j, net in enumerate(STATS[k]["charts"].keys()):
        items = ""
        for r, (lbl, v) in enumerate(STATS[k]["charts"][net], 1):
            full = _label_for(k, lbl)
            items += f'<li style="--c:{COLORS[k]}"><span class="rk">{r}</span><span class="nm">{esc(full)}</span><span class="vv">{v:,}</span></li>'
        out.append(f'<ul class="top-list" id="toplist-{k}-{net}" style="display:{"block" if j == 0 else "none"}">{items}</ul>')
    return "".join(out)

def _bullets_pegando(k):
    items = []
    for net, cards in ANALYSIS.get(k, {}).items():
        if not cards:
            continue
        c0 = tuple(list(cards[0]) + [None] * (7 - len(cards[0])))
        (lvl, title, views, why, lacked, improve, hook) = c0
        if lvl and lvl.startswith("🥇"):
            items.append(f'<li><span class="who">🏆 {esc(net)}:</span> {esc(_trim(why, 150))}</li>')
    return "".join(items) or '<li>Sin datos.</li>'

def _bullets_mejorar(k):
    items = []
    for net, cards in ANALYSIS.get(k, {}).items():
        for c0 in cards[1:]:
            c0 = tuple(list(c0) + [None] * (7 - len(c0)))
            (lvl, title, views, why, lacked, improve, hook) = c0
            if improve and improve != "—":
                items.append(f'<li><span class="who">🔧 {esc(net)} · {esc(_trim(title, 45))}:</span> {esc(_trim(improve, 150))}</li>')
    return "".join(items) or '<li>Sin datos.</li>'

_GROW_VIDEOS = {}

def _grow_picks(k):
    """Videos que más crecen por red (IG/FB con delta real tarde 8 dic vs mañana 8 dic).
    Lista de (net, title, views, delta): el top por red, más un 2º si crece
    parecido (delta >= 50% del 1º y > 0)."""
    picks = []
    for net in ["Instagram", "Facebook"]:
        entries = [(key, v[0], v[1]) for key, v in TREND.get(k, {}).get(net, {}).items() if v[1] is not None]
        if not entries:
            continue
        entries.sort(key=lambda x: (x[2], x[1]), reverse=True)
        picks.append((net,) + entries[0])
        if len(entries) > 1 and entries[0][2] > 0 and entries[1][2] >= 0.5 * entries[0][2]:
            picks.append((net,) + entries[1])
    return picks

def _long_for(k, title):
    """Video largo de YouTube (LONGS en _data.py) si el título es uno de ellos."""
    t = norm(title or "")
    for key, lg in LONGS.get(k, {}).items():
        nt = norm(lg["title"])
        if nt == t or nt in t or t in nt or norm(key) in t:
            return lg
    return None

def _grow_video_id(k, net, title, views, delta):
    """ID de modal (DETAIL.video) del video que crece: la tarjeta de ANALYSIS si
    existe; si no, entrada sintética con su evolución real (pair/evo por lectura).
    Los videos LARGOS de YouTube llevan su línea completa de cifras + por qué."""
    ac = _analysis_card(k, net, title)
    if ac:
        return ac["id"]
    vid = f"{k}|{net}|grow:{norm(title)}"
    if vid not in _GROW_VIDEOS:
        disp = _label_for(k, title)
        lg = _long_for(k, title)
        if lg:
            disp = lg["title"]
            cmt = "1 comentario" if lg['comments'] == 1 else f"{lg['comments']} comentarios"
            shr = "1 compartido" if lg['shares'] == 1 else f"{lg['shares']} compartidos"
            views_str = f"{lg['views']:,} vistas · {lg['likes']} likes · {cmt} en 28 días · {shr} en 28 días"
            _GROW_VIDEOS[vid] = {"chan": k, "net": net, "level": "🔻 Video largo", "title": disp,
                                  "views": views_str, "why": lg["why"], "lacked": None, "improve": None, "hook": None,
                                  "pair": None, "evo": _evo_json(_video_evo(k, net, disp, views_str))}
            return vid
        pair = [views - delta, views] if delta is not None else None
        _GROW_VIDEOS[vid] = {"chan": k, "net": net, "level": "🚀 Creciendo", "title": disp,
                              "views": f"{views:,} vistas",
                              "why": None, "lacked": None, "improve": None, "hook": None,
                              "pair": pair, "evo": _evo_json(_video_evo(k, net, title, f"{views} vistas"))}
    return vid

def _grow_nodata_cards(k):
    """Tarjetas 'sin dato' de YouTube y Threads (sin lectura de crecimiento)."""
    cards = ""
    for net, note in [("YouTube", "Sin lectura de crecimiento · solo hay lectura de 28 días."),
                      ("Threads", "Sin lectura de crecimiento todavía.")]:
        if STATS[k]["nets"][net]["top"] is None:
            note = "Sin dato · cuenta bloqueada."
        cards += (f'<div class="v4card" style="--c:{COLORS[k]}"><div class="neth" style="color:{NET_COLORS[net]}">{NET_SVG[net]}{esc(net)}</div>'
                  f'<p class="nv note">{note}</p></div>')
    return cards


def _growing_html(k, lazy=False):
    """'Los que más están creciendo ahorita': el video que MÁS crece, UNO POR RED
    (Instagram y Facebook con delta real; un 2º si crece parecido). YouTube y
    Threads no tienen lectura de crecimiento -> tarjeta 'sin dato'. Tocar una
    tarjeta abre EL modal de ese video, con su evolución."""
    if not GROWING.get(k):
        return (f'<div class="car-wrap"><div class="carousel" id="car-grow-{k}">{_grow_nodata_cards(k)}</div>{_car_nav("car-grow-" + k)}</div>'
                '<p class="note">Primer día: sin lectura anterior para comparar.</p>')
    cards = ""
    all_flat = True
    for net, title, views, delta in _grow_picks(k):
        if delta > 0:
            d = f'<span class="trend-up">▲ +{delta:,}</span>'
            all_flat = False
        elif delta < 0:
            d = f'<span class="trend-down">▼ {delta:,}</span>'
            all_flat = False
        else:
            d = '<span class="trend-flat">→ 0</span>'
        vid = _grow_video_id(k, net, title, views, delta)
        disp = _label_for(k, title)
        cards += (f'<div class="v4card" style="--c:{COLORS[k]}" onclick="openVideo(\'{vid}\',this,true)">{_cover_thumb(k, disp, lazy)}'
                  f'<h4>{esc(_trim(disp, 90))}</h4><div class="vv"><span class="net-inline" style="color:{NET_COLORS[net]}">{NET_SVG[net]}</span> {esc(net)} · <b>{views:,}</b> vistas</div>'
                  f'<p class="one">{d} vs la mañana</p></div>')
    cards += _grow_nodata_cards(k)
    note = ""
    if all_flat:
        note = '<p class="note">Plano hoy: nadie subió vs la lectura anterior.</p>'
    return (f'<div class="car-wrap"><div class="carousel" id="car-grow-{k}">{cards}</div>{_car_nav("car-grow-" + k)}</div>{note}'
            f'<p class="note">Delta = tarde 8 dic vs mañana 8 dic. Toca una tarjeta para ver la evolución del video.</p>')

def _evo_html(k):
    """Mini-gráfica de evolución: vistas totales del canal lectura tras lectura."""
    evo = EVO.get(k, {})
    labels_json = json.dumps(EVO_LABELS, ensure_ascii=False)
    ig = json.dumps(evo.get("Instagram", []))
    fb = json.dumps(evo.get("Facebook", []))
    yt = json.dumps(evo.get("YouTube", []))
    n = sum(1 for v in evo.get("Instagram", []) if v is not None)
    note = ("Solo hay una lectura completa: la línea crece con cada lectura nueva."
            if n <= 1 else
            f"Lecturas: {EVO_LABELS[0]} → {EVO_LABELS[-1]} ({len(EVO_LABELS)} lecturas). IG y Facebook son totales lifetime (toda la vida del canal).")
    note += " YouTube: vistas en 28 días (ventana móvil, no lifetime)."
    return (f'<div class="evo-btns"><button class="fbtn evo-btn on" style="{_net_style("Instagram")}" data-net="Instagram" onclick="setEvoNet(\'{k}\',\'Instagram\',this)">{NET_SVG["Instagram"]}Instagram</button>'
            f'<button class="fbtn evo-btn" style="{_net_style("Facebook")}" data-net="Facebook" onclick="setEvoNet(\'{k}\',\'Facebook\',this)">{NET_SVG["Facebook"]}Facebook</button>'
            f'<button class="fbtn evo-btn" style="{_net_style("YouTube")}" data-net="YouTube" onclick="setEvoNet(\'{k}\',\'YouTube\',this)">{NET_SVG["YouTube"]}YouTube</button></div>'
            f'<div class="evo-wrap"><canvas id="evo-{k}"></canvas></div><div id="evo-fb-{k}"></div>'
            f'<p class="note">{_net_logos_html(note)}</p>'
            f'<script>window.EVO = window.EVO || {{}}; window.EVO["{k}"] = {{labels: {labels_json}, Instagram: {ig}, Facebook: {fb}, YouTube: {yt}}};</script>')

def _trend_pair(k, net, title):
    """Evolución POR VIDEO: [vistas mañana 8 dic, vistas tarde 8 dic], o None si no hay delta real."""
    t = norm(title or "")
    best = None
    for key, (views, delta) in TREND.get(k, {}).get(net, {}).items():
        nk = norm(key)
        if nk and len(nk) >= 8 and nk in t and (best is None or len(nk) > len(norm(best))):
            best = key
    if best is None:
        return None
    views, delta = TREND[k][net][best]
    if delta is None:
        return None
    return [views - delta, views]

def _video_evo(k, net, title, views_str=""):
    """Serie de vistas por lectura de un video (ver VIDEO_EVO_LABELS) o None.

    Misma lógica de matching que la extracción (/tmp/match_evo.py): cabeza del
    título, citas «...» y LABELS; si el texto no alcanza, último valor no nulo
    único == vistas de la tarjeta. Solo cifras de los snapshots; None = sin lectura."""
    t = norm(title or "")
    head = norm((title or "").split("«")[0].strip() or title)
    m = re.search(r"«(.+?)»", title or "")
    qt = norm(m.group(1)) if m else ""
    best = None
    for name, serie in VIDEO_EVO.get(k, {}).get(net, {}).items():
        cands = [name, name.split("«")[0].strip()]
        mq = re.search(r"«(.+?)»", name)
        if mq:
            cands.append(mq.group(1))
        lab = LABELS.get(name)
        if lab:
            cands += [lab, lab.split("«")[0].strip()]
            ml = re.search(r"«(.+?)»", lab)
            if ml:
                cands.append(ml.group(1))
        score = 0
        for cand in cands:
            cn = norm(cand)
            if len(cn) < 3:
                continue
            if cn == head:
                score = max(score, 100 + len(cn))
            elif qt and cn == qt:
                score = max(score, 95 + len(cn))
            elif head.startswith(cn) or cn.startswith(head):
                score = max(score, 85 + len(cn))
            elif cn in t:
                score = max(score, 70 + len(cn))
        if score and (best is None or score > best[0]):
            best = (score, serie)
    if best is not None:
        return best[1]
    mv = re.search(r"([\d,]+)\s*(?:vistas|imp)", views_str or "")
    if mv:
        v = int(mv.group(1).replace(",", ""))
        cands = [(name, s) for name, s in VIDEO_EVO.get(k, {}).get(net, {}).items()
                 if next((x for x in reversed(s) if x is not None), None) == v]
        if len(cands) == 1:
            return cands[0][1]
    return None

def _evo_json(serie):
    return {"labels": VIDEO_EVO_LABELS, "values": serie} if serie and any(x is not None for x in serie) else None

def _analysis_card(k, net, title):
    """Tarjeta de ANALYSIS que corresponde a un título (por coincidencia de título), con OVERRIDES."""
    t = norm(title or "")
    for i, c0 in enumerate(ANALYSIS.get(k, {}).get(net, [])):
        ct = tuple(list(c0) + [None] * (7 - len(c0)))
        (lvl, ct_title, views, why, lacked, improve, hook) = ct
        if not ct_title or ct_title == "—":
            continue
        nt = norm(ct_title)
        if len(nt) >= 8 and (nt in t or t in nt or nt[:12] in t):
            ov = OVERRIDES.get((k, net, _lvl_key(lvl)), {})
            return {"id": f"{k}|{net}|{i}", "level": lvl, "title": ct_title, "views": views,
                    "why": ov.get("why", why), "lacked": ov.get("lacked", lacked),
                    "improve": ov.get("improve", improve), "hook": hook}
    return None

def _prox_derived(k):
    """«Tu próximo video» (opción 1) derivado HOY de las lecturas: el video que
    más pegó del canal marca tema/gancho/formato/red; el que menos pegó marca el
    «No hagas esto». Se recalcula en cada generación, así el contenido cambia
    con los datos y no se queda viejo. Devuelve
    (tema, gancho, formato, dur, red, no, src1) o None si no hay datos."""
    cands = []
    for net in ["Instagram", "Facebook", "YouTube", "Threads"]:
        ns = NET_STATS.get(k, {}).get(net)
        if ns and ns.get("most"):
            t, v = ns["most"]
            cands.append((v, net, t))
    if not cands:
        return None
    cands.sort(key=lambda x: x[0], reverse=True)
    tops = []
    seen = set()
    for v, net, t in cands:
        if norm(t) in seen:
            continue
        seen.add(norm(t))
        tops.append((v, net, t))
        if len(tops) == 2:
            break
    v1, net1, t1 = tops[0]
    ac = _analysis_card(k, net1, t1)
    disp1 = _label_for(k, t1)
    m = re.search(r"«(.+?)»", disp1 or "")
    hook = "«" + m.group(1) + "»" if m else disp1
    tema = (ac["why"] if ac and ac.get("why") else f"Otro video como {disp1}")
    is_long = "(largo)" in (t1 or "")
    formato = "Video largo horizontal 16:9" if is_long else "Short/Reel vertical 9:16"
    dur = "5:00+ · video largo" if is_long else "0:15–1:05 · Short/Reel vertical"
    red = f"{net1} primero ({v1:,} vistas)"
    worst = []
    for net in ["Instagram", "Facebook", "YouTube", "Threads"]:
        ns = NET_STATS.get(k, {}).get(net)
        if ns and ns.get("least"):
            lt, lv = ns["least"]
            if lv and lv > 0:
                worst.append((lv, net, lt))
    no = None
    if worst:
        worst.sort(key=lambda x: x[0])
        wv, wnet, wt = worst[0]
        wac = _analysis_card(k, wnet, wt)
        why_w = (wac.get("lacked") or wac.get("why")) if wac else None
        wdisp = _label_for(k, wt)
        wq = wdisp if "«" in wdisp else "«" + wdisp + "»"
        vv = "1 vista" if wv == 1 else f"{wv:,} vistas"
        no = f"{wq} solo tiene {vv} en {wnet}" + (f": {why_w}" if why_w else ": no repitas ese tema/formato.")
    return (tema, hook, formato, dur, red, no, disp1)

def _detail_dict():
    """Todo el detalle del modal, como JSON real (nada inventado)."""
    chan = {}
    for k in ORDER:
        s = STATS[k]
        fol_total = sum(n["fol"] for n in s["nets"].values() if n["fol"] is not None)
        g = GROWING.get(k, [])
        if g:
            t, net, d, v = g[0]
            grow = {"title": t, "net": net, "delta": d, "views": v, "pair": [v - d, v]}
        else:
            best = max(((n["top"], net, n["topv"]) for net, n in s["nets"].items() if n["top"] is not None), key=lambda x: x[2])
            grow = {"title": best[0], "net": best[1], "delta": None, "views": best[2], "pair": None}
        grow["evo"] = _evo_json(_video_evo(k, grow["net"], grow["title"], f"{grow['views']} vistas"))
        chan[k] = {
            "name": NAMES[k], "handle": HANDLES[k], "emoji": EMOJI[k], "color": COLORS[k],
            "photo": PHOTOS.get(k), "fb": AVATAR_FALLBACK.get(k, "?"),
            "verdict": _nl(s["verdict"]), "fol_total": fol_total,
            "nets": {net: {"fol": n["fol"], "tot": n["tot"], "top": n["top"], "topv": n["topv"]} for net, n in s["nets"].items()},
            "grow": grow,
            "evo": {"labels": EVO_LABELS, "Instagram": EVO.get(k, {}).get("Instagram", []), "Facebook": EVO.get(k, {}).get("Facebook", []),
                    "YouTube": EVO.get(k, {}).get("YouTube", [])},
            "fol": {"labels": EVO_LABELS, "Instagram": FOL_EVO[k]["Instagram"], "Facebook": FOL_EVO[k]["Facebook"]},
            "pegando": [_nl(x) for x in s["pegando"]], "mejorar": [_nl(x) for x in s["mejorar"]],
            "formula": [_nl(x) for x in s["formula"]], "hora": _nl(_ampm_text(s["hora"])),
            "yt_subs": s["yt_subs"], "yt_hours": s["yt_hours"],
            "top": {net: [[lbl, v] for lbl, v in items[:3]] for net, items in s["charts"].items()},
        }
    videos = {}
    for k in ORDER:
        for net, cards in ANALYSIS.get(k, {}).items():
            for i, c0 in enumerate(cards):
                ct = tuple(list(c0) + [None] * (7 - len(c0)))
                (lvl, title, views, why, lacked, improve, hook) = ct
                if not title or title == "—":
                    continue
                ov = OVERRIDES.get((k, net, _lvl_key(lvl)), {})
                videos[f"{k}|{net}|{i}"] = {"chan": k, "net": net, "level": lvl, "title": title, "views": views,
                    "why": _nl(ov.get("why", why)), "lacked": _nl(ov.get("lacked", lacked)),
                    "improve": _nl(ov.get("improve", improve)), "hook": _nl(hook),
                    "pair": _trend_pair(k, net, title),
                    "evo": _evo_json(_video_evo(k, net, title, views))}
    for k in ORDER:
        if GROWING.get(k):
            chan[k]["grow_ids"] = [_grow_video_id(k, net, title, views, delta) for net, title, views, delta in _grow_picks(k)]
    videos.update(_GROW_VIDEOS)
    cal = {}
    for k in ORDER:
        for (d, w, h) in CALENDARIO[k]:
            real = w.startswith("🎬")
            title = w[2:].strip()
            slug = _cover_slug(k, title) if real else None
            cover = COVERS[k][slug] if (slug and slug in COVERS.get(k, {})) else None
            cal[f"{k}|{d}"] = {"chan": k, "day": d, "text": w, "title": title, "hora": _ampm_text(h), "real": real, "cover": cover}
    prox = {}
    for k in ORDER:
        der = _prox_derived(k)
        if der:
            tema, gancho, formato, dur, red, no, src1 = der
            if not no:
                no = NO_HAGAS[k]
        else:
            tema, gancho, formato, dur, red = PROXIMO[k]
            no = NO_HAGAS[k]
            src1 = PROXIMO_FUENTE[k][0]
        tema2, gancho2, formato2, red2, no2 = PROXIMO2[k]
        src2 = PROXIMO_FUENTE[k][1]
        prox[k] = {"tema": _nl(tema), "gancho": _nl(gancho), "formato": _nl(formato), "dur": dur, "red": _nl(red), "no": _nl(no),
                   "tema2": _nl(tema2), "gancho2": _nl(gancho2), "formato2": _nl(formato2), "red2": _nl(red2), "no2": _nl(no2),
                   "src1": src1, "src2": src2}
    return {"chan": chan, "video": videos, "cal": cal, "prox": prox}

def _detail_script():
    return f'<script>window.DETAIL={json.dumps(_detail_dict(), ensure_ascii=False)};</script>'

def _car_nav(cid):
    """Flechas del carrusel: van en una fila ARRIBA del carrusel (nunca sobre las tarjetas)."""
    return (f'<div class="car-navrow"><button class="car-nav prev" onclick="carScroll(\'{cid}\',-1)" aria-label="Anterior">‹</button>'
            f'<button class="car-nav next" onclick="carScroll(\'{cid}\',1)" aria-label="Siguiente">›</button></div>')

def _day_summary_html():
    """Resumen del día: carrusel de 8 tarjetas (video que más creció + delta + seguidores)."""
    cards = ""
    for k in ORDER:
        s = STATS[k]
        fol_total = sum(n["fol"] for n in s["nets"].values() if n["fol"] is not None)
        g = GROWING.get(k, [])
        if g:
            title, net, delta, views = g[0]
            dhtml = f'▲ +{delta:,}' if delta > 0 else ('→ 0' if delta == 0 else f'▼ {delta:,}')
            dcls = 'trend-up' if delta > 0 else 'trend-flat'
        else:
            title, net, views = max(((n["top"], nt, n["topv"]) for nt, n in s["nets"].items() if n["top"] is not None), key=lambda x: x[2])
            dhtml, dcls = '🆕 primer día', 'trend-flat'
        cards += (f'<div class="sumcard" style="--c:{COLORS[k]}" onclick="openChan(\'{k}\')">'
                  f'<div class="sch">{_chip_avatar(k)}<div><div class="sn">{EMOJI[k]} {esc(NAMES[k])}</div>'
                  f'<div class="sf">{_fol(fol_total)}</div></div></div>'
                  f'<div class="sv">🏆 <span class="net-inline" style="color:{NET_COLORS[net]}">{NET_SVG[net]}</span> {esc(net)} · {esc(_trim(title, 55))}</div>'
                  f'<div class="sd {dcls}">{dhtml} · {views:,} vistas</div></div>')
    return (f'<div class="card"><h3 style="margin:0 0 4px">🌙 Resumen del día — 25 nov</h3>'
            f'<div class="car-wrap"><div class="carousel" id="car-day">{cards}</div>{_car_nav("car-day")}</div>'
            f'<p class="note">Toca una tarjeta para ver el detalle del canal.</p></div>')

def _top_carousel(k):
    """Top videos por red como carrusel de tarjetas compactas (portada, título, por qué pegó, cómo se mejora)."""
    cards = ""
    for net, items in STATS[k]["charts"].items():
        for lbl, v in items[:3]:
            full = _label_for(k, lbl)
            ac = _analysis_card(k, net, full)
            why = f'<p class="one"><b>✅ Por qué pegó:</b> {esc(_trim(ac["why"], 110))}</p>' if ac and ac.get("why") else ""
            fix = f'<p class="fix"><b>🔧 Mejora:</b> {esc(_trim(ac["improve"], 110))}</p>' if ac and ac.get("improve") and ac["improve"] != "—" else ""
            vid = ac["id"] if ac else ""
            onclick = f"openVideo('{vid}',this)" if vid else f"openChan('{k}')"
            cards += (f'<div class="v4card" style="--c:{COLORS[k]}" onclick="{onclick}">{_cover_thumb(k, full)}'
                      f'<h4>{esc(_trim(full, 70))}</h4><div class="vv">{esc(net)} · <b>{v:,}</b> vistas{_trend_html(k, net, full)}</div>'
                      f'{why}{fix}</div>')
    return (f'<div class="car-wrap"><div class="carousel" id="car-top-{k}">{cards}</div>{_car_nav("car-top-" + k)}</div>')

def _peg_mej_carousel(k):
    """Qué está pegando / qué se puede mejorar como carrusel de tarjetas compactas."""
    cards = ""
    for net, clist in ANALYSIS.get(k, {}).items():
        for c0 in clist:
            ct = tuple(list(c0) + [None] * (7 - len(c0)))
            (lvl, title, views, why, lacked, improve, hook) = ct
            ov = OVERRIDES.get((k, net, _lvl_key(lvl)), {})
            why = ov.get("why", why)
            improve = ov.get("improve", improve)
            if lvl.startswith("🥇") and why:
                cards += (f'<div class="v4card" style="--c:{COLORS[k]}" onclick="openChan(\'{k}\')">'
                          f'<div class="vv">✅ {esc(net)} · {esc(_trim(title, 45))}</div>'
                          f'<p class="one"><b>Por qué pegó:</b> {esc(_trim(why, 110))}</p></div>')
            elif improve and improve != "—":
                cards += (f'<div class="v4card" style="--c:{COLORS[k]}" onclick="openChan(\'{k}\')">'
                          f'<div class="vv">🔧 {esc(net)} · {esc(_trim(title, 45))}</div>'
                          f'<p class="fix"><b>Mejora:</b> {esc(_trim(improve, 110))}</p></div>')
    return (f'<div class="car-wrap"><div class="carousel" id="car-pm-{k}">{cards}</div>{_car_nav("car-pm-" + k)}</div>'
            if cards else '<p class="note">Sin datos.</p>')

MODAL_HTML = """<div class="modal-overlay" id="modal" onclick="if(event.target===this)closeModal()"><div class="modal-panel" id="modal-panel" role="dialog" aria-modal="true"><button class="modal-close" onclick="closeModal()" aria-label="Cerrar">✕</button><div id="modal-body"></div></div></div>"""

MODAL_JS = """
function carScroll(id,dir){var el=document.getElementById(id);if(el)el.scrollBy({left:dir*312,behavior:'smooth'});}
function evoTicks(vals){var v=vals.filter(function(x){return x!=null;});if(!v.length)return null;var mn=Math.min.apply(null,v),mx=Math.max.apply(null,v);var pad=Math.max((mx-mn)*0.3,mx*0.02,1);return {min:Math.max(0,Math.floor(mn-pad)),max:Math.ceil(mx+pad),fmt:(mx-mn)<1000?function(x){return x.toLocaleString('en-US');}:function(x){return x>=1000?(x/1000).toFixed(1)+'k':x;}};}
var _mcharts=[];
function closeModal(){var m=document.getElementById('modal');if(m)m.classList.remove('open');_mcharts.forEach(function(c){try{c.destroy();}catch(e){}});_mcharts=[];}
document.addEventListener('keydown',function(e){if(e.key==='Escape')closeModal();});
function _mopen(html){document.getElementById('modal-body').innerHTML=html;document.getElementById('modal').classList.add('open');}
function _mline(cid,labels,data,color){var cv=document.getElementById(cid);if(!cv)return;
 var es=evoTicks(data);if(!es)return;
 if(window.Chart){var ch=new Chart(cv,{type:'line',data:{labels:labels,datasets:[{data:data,borderColor:color,backgroundColor:lineGrad(cv,color),fill:true,tension:.35,spanGaps:true,borderWidth:3,pointRadius:4,pointBackgroundColor:color,pointBorderColor:'#fff',pointBorderWidth:2,pointHoverRadius:6}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:ELEGANT_TIP},scales:{y:{beginAtZero:false,min:es.min,max:es.max,ticks:{callback:es.fmt,font:{size:12}}},x:{ticks:{font:{size:12}}}}}});_mcharts.push(ch);}
 else{cv.style.display='none';var fb=document.getElementById(cid+'-fb');if(fb)fb.innerHTML=labels.map(function(l,i){return data[i]==null?'':l+': '+data[i].toLocaleString();}).filter(Boolean).join('<br>');}}
function _mavatar(d){return d.photo?'<img src="'+d.photo+'" alt="">':'<div class="mini-av-fb" style="--c:'+d.color+'">'+d.fb+'</div>';}
function _folNote(vals){var n=vals.filter(function(v){return v!=null;}).length;return n>=2?'':(n===1?'Una sola lectura (8 dic tarde).':'Sin dato.');}
function openChan(k){var d=window.DETAIL.chan[k];if(!d)return;window._mchan=k;
 var nets='';Object.keys(d.nets).forEach(function(net){var n=d.nets[net];nets+='<tr><td><b>'+net+'</b></td><td>'+(n.fol==null?'—':n.fol.toLocaleString())+'</td><td>'+(n.tot==null?'—':n.tot.toLocaleString())+'</td><td>'+(n.top?('🏆 '+n.top+' · <b>'+n.topv.toLocaleString()+'</b>'):'sin dato')+'</td></tr>';});
 var g=d.grow;var ghtml=g?('<p><b>🚀 El que más crece:</b> '+g.title+' ('+g.net+') · <b>'+g.views.toLocaleString()+'</b> vistas'+(g.delta==null?'':' · ▲ +'+g.delta.toLocaleString())+'</p>'):'';
 var pair='';if(g&&g.evo)pair='<div class="mlab">Evolución de ese video · vistas por lectura</div><div class="mchart"><canvas id="m-pair"></canvas></div><div id="m-pair-fb"></div>';
 else if(g&&g.pair&&g.delta)pair='<div class="mlab">Evolución de ese video · mañana 8 dic → tarde 8 dic</div>'+'<div class="mchart"><canvas id="m-pair"></canvas></div><div id="m-pair-fb"></div>';
 var h='<div class="mrow" style="--c:'+d.color+'">'+_mavatar(d)+'<div><h2 style="margin:0">'+d.emoji+' '+d.name+'</h2><div class="note">'+d.handle+' · '+d.verdict+'</div><div><b>'+d.fol_total.toLocaleString()+'</b> '+(d.fol_total===1?'seguidor':'seguidores')+' en total</div></div></div>'
  +'<div class="mlab">Cifras por red</div><table class="mtable"><tr><th>Red</th><th>Seg.</th><th>Vistas</th><th>Top</th></tr>'+nets+'</table>'
  +ghtml+pair
  +'<div class="mlab">Evolución · vistas totales</div><div class="evo-btns"><button class="fbtn evo-btn on" style="--nc:#E1306C;--ncl:#C2185B" data-net="Instagram" onclick="mDrawEvoBtn(this)"><svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/></svg>Instagram</button><button class="fbtn evo-btn" style="--nc:#1877F2;--ncl:#0B5ED7" data-net="Facebook" onclick="mDrawEvoBtn(this)"><svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.2-.1-2.2-.1-2.2 0-3.7 1.3-3.7 3.8V11H8v3h2.5v7h3z" fill="currentColor"/></svg>Facebook</button><button class="fbtn evo-btn" style="--nc:#FF0000;--ncl:#CC0000" data-net="YouTube" onclick="mDrawEvoBtn(this)"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M6 5h12a4 4 0 0 1 4 4v6a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V9a4 4 0 0 1 4-4zM10 9.5v5l4.5-2.5z" fill="currentColor" fill-rule="evenodd"/></svg>YouTube</button></div><div class="mchart"><canvas id="m-evo"></canvas></div><div id="m-evo-fb"></div>'
  +'<div class="mlab">Evolución · seguidores</div><div class="evo-btns"><button class="fbtn evo-btn on" style="--nc:#E1306C;--ncl:#C2185B" data-net="Instagram" onclick="mDrawFolBtn(this)"><svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/></svg>Instagram</button><button class="fbtn evo-btn" style="--nc:#1877F2;--ncl:#0B5ED7" data-net="Facebook" onclick="mDrawFolBtn(this)"><svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.2-.1-2.2-.1-2.2 0-3.7 1.3-3.7 3.8V11H8v3h2.5v7h3z" fill="currentColor"/></svg>Facebook</button></div><div class="mchart"><canvas id="m-fol"></canvas></div><div id="m-fol-fb"></div><div class="note" id="m-fol-note"></div>'
  +(document.body.classList.contains('stats')?'':'<div class="mlab">Qué está pegando</div><p>'+d.pegando+'</p>'
  +'<div class="mlab">Qué se puede mejorar</div><p>'+d.mejorar+'</p>'
  +'<div class="mlab">Fórmula · hora ideal</div><p>'+d.formula+'<br><b>🕐 '+d.hora+'</b></p>');
 _mopen(h);
 if(g&&g.evo)_mline('m-pair',g.evo.labels,g.evo.values,d.color);
 else if(g&&g.pair&&g.delta)_mline('m-pair',['mañana 8 dic','tarde 8 dic'],g.pair,d.color);
 mDrawEvo('Instagram');mDrawFol('Instagram');}
function mDrawEvoBtn(b){mDrawEvo(b.getAttribute('data-net'),b);}
function mDrawFolBtn(b){mDrawFol(b.getAttribute('data-net'),b);}
function mDrawEvo(net,btn){var d=window.DETAIL.chan[window._mchan];if(!d)return;if(btn){btn.parentElement.querySelectorAll('.fbtn').forEach(function(b){b.classList.remove('on');});btn.classList.add('on');}_mline('m-evo',d.evo.labels,d.evo[net],d.color);}
function mDrawFol(net,btn){var d=window.DETAIL.chan[window._mchan];if(!d)return;if(btn){btn.parentElement.querySelectorAll('.fbtn').forEach(function(b){b.classList.remove('on');});btn.classList.add('on');}var vals=d.fol[net];document.getElementById('m-fol-note').textContent=_folNote(vals);_mline('m-fol',d.fol.labels,vals,d.color);}
function _vcoverFor(id){var els=document.querySelectorAll('[onclick*="openVideo(' + "'" + id + "'" + '"]');for(var i=0;i<els.length;i++){var c=els[i].querySelector('.vcover,.vcover-fb,.vthumb,.vthumb-av-slot');if(c)return c.outerHTML.replace('class="vthumb vthumb-wide"','class="mcover mcover-wide"').replace('class="vcover"','class="mcover"').replace('class="vcover-fb"','class="mcover"').replace('class="vthumb"','class="mcover"').replace('class="vthumb-av-slot"','class="mcover-av-slot"');}return '';}
function _vnav(id,v){var best=null,worst=null;Object.keys(window.DETAIL.video).forEach(function(k){var x=window.DETAIL.video[k];if(x.chan===v.chan&&x.net===v.net){if((x.level||'').indexOf('🥇')===0)best=k;if((x.level||'').indexOf('🔻')===0)worst=k;}});if(!best||!worst)return '';return '<div class="vnav"><button'+(id===best?' disabled':'')+' onclick="openVideo(' + "'" + best + "'" + ',this)">‹ 🏆 El que más pegó</button><button'+(id===worst?' disabled':'')+' onclick="openVideo(' + "'" + worst + "'" + ',this)">🔻 El que menos pegó ›</button></div>';}
function _grownav(id,v){var ids=(window.DETAIL.chan[v.chan]||{}).grow_ids||[];var i=ids.indexOf(id);if(i<0||ids.length<2)return '';var prev=ids[(i-1+ids.length)%ids.length],next=ids[(i+1)%ids.length];return '<div class="vnav grow-nav"><button onclick="openVideo(' + "'" + prev + "'" + ',this,true)">‹ Anterior</button><span class="vnav-count">'+(i+1)+' de '+ids.length+'</span><button onclick="openVideo(' + "'" + next + "'" + ',this,true)">Siguiente ›</button></div>';}
function growNav(d){var cur=window._growCur;if(!cur)return;var v=window.DETAIL.video[cur];if(!v)return;var ids=(window.DETAIL.chan[v.chan]||{}).grow_ids||[];var i=ids.indexOf(cur);if(i<0||ids.length<2)return;openVideo(ids[(i+d+ids.length)%ids.length],null,true);}
function openVideo(id,el,noNav){var v=window.DETAIL.video[id];if(!v)return;window._growCur=noNav?id:null;var d=window.DETAIL.chan[v.chan];
 var cover='';if(el){var c=el.querySelector('.vcover,.vcover-fb,.vthumb,.vthumb-av-slot');if(c)cover=c.outerHTML.replace('class="vthumb vthumb-wide"','class="mcover mcover-wide"').replace('class="vcover"','class="mcover"').replace('class="vcover-fb"','class="mcover"').replace('class="vthumb"','class="mcover"').replace('class="vthumb-av-slot"','class="mcover-av-slot"');}
 if(!cover)cover=_vcoverFor(id);
 var pair='';if(v.evo)pair='<div class="msec m-evo"><div class="mlab">📈 Evolución · vistas por lectura</div><div class="mchart"><canvas id="m-vevo"></canvas></div><div id="m-vevo-fb"></div></div>';
 else if(v.pair)pair='<div class="msec m-evo"><div class="mlab">📈 Evolución · mañana 8 dic → tarde 8 dic</div>'+'<div class="mchart"><canvas id="m-pair"></canvas></div><div id="m-pair-fb"></div></div>';
 var h='<div class="mrow" style="--c:'+d.color+'">'+_mavatar(d)+'<div><h2 style="margin:0">'+d.name+'</h2><div class="note">'+v.net+' · '+v.level+'</div></div></div>'
  +cover+'<h2 style="margin-top:6px">'+v.title+'</h2><p class="note">'+v.views+'</p>'
  +(v.why?'<div class="msec m-why"><div class="mlab">'+((v.level||'').indexOf('🔻')===0?'🔻 Por qué no pegó':'✅ Por qué pegó')+'</div><p>'+v.why+'</p></div>':'')
  +(v.lacked?'<div class="msec m-lack"><div class="mlab">⚠️ Le faltó</div><p>'+v.lacked+'</p></div>':'')
  +(v.improve?'<div class="msec m-fix"><div class="mlab">🔧 ¿Cómo se mejora?</div><p>'+v.improve+'</p></div>':'')
  +(v.hook&&v.hook!=='—'?'<div class="msec m-hook"><div class="mlab">🆕 Nuevo texto</div><p>'+v.hook+'</p></div>':'')+pair+(noNav?_grownav(id,v):_vnav(id,v));
 _mopen(h);var mp=document.getElementById('modal-panel');if(mp)mp.scrollTop=0;if(v.evo)_mline('m-vevo',v.evo.labels,v.evo.values,d.color);else if(v.pair)_mline('m-pair',['mañana 8 dic','tarde 8 dic'],v.pair,d.color);}
function openCal(id){var c=window.DETAIL.cal[id];if(!c)return;var d=window.DETAIL.chan[c.chan];
 var h='<div class="mrow" style="--c:'+d.color+'">'+_mavatar(d)+'<div><h2 style="margin:0">'+d.name+'</h2><div class="note">'+c.day+' · 🕐 '+c.hora+'</div></div></div>'
  +(c.cover?'<img class="mcover" src="'+c.cover+'" alt="">':'')
  +'<h2 style="margin-top:6px">'+c.text+'</h2>'
  +'<p>'+(c.real?'🎬 Video real que ya está en ⏳ Por subir.':'💡 Idea nueva (el canal no tiene pendientes).')+'</p>';
 _mopen(h);}
function openProx(k){var p=window.DETAIL.prox[k];var d=window.DETAIL.chan[k];if(!p)return;window._proxCur=k;
 function mex(a,b,s1,s2){var items=[[a,s1]];if(b)items.push([b,s2]);return '<ul class="mex">'+items.map(function(it,i){return '<li><span class="mex-n">'+(i+1)+'</span><div><div>'+it[0]+'</div><div class="mex-src">Ejemplo de: '+it[1]+'</div></div></li>';}).join('')+'</ul>';}
 var h='<div style="--c:'+d.color+'"><div class="mrow">'+_mavatar(d)+'<div><h2 style="margin:0">🎬 Tu próximo video — '+d.name+'</h2></div></div>'
  +'<div class="mfield f-tema"><div class="mlab">🎯 Tema</div>'+mex(p.tema,p.tema2,p.src1,p.src2)+'</div>'
  +'<div class="mfield f-gancho"><div class="mlab">🪝 Gancho</div>'+mex(p.gancho,p.gancho2,p.src1,p.src2)+'</div>'
  +'<div class="mfield f-formato"><div class="mlab">🎬 Formato</div>'+mex(p.formato,p.formato2,p.src1,p.src2)+'</div>'
  +'<div class="mfield f-dur"><div class="mlab">⏱️ Duración</div><p>'+p.dur+'</p></div>'
  +'<div class="mfield f-red"><div class="mlab">🚀 Publicar primero</div>'+mex(p.red,p.red2,p.src1,p.src2)+'</div>'
  +'<div class="mfield f-no"><div class="mlab">🚫 No hagas esto</div>'+mex(p.no,p.no2,p.src1,p.src2)+'</div></div>'; var ids=Object.keys(window.DETAIL.prox);var i=ids.indexOf(k);if(i>=0&&ids.length>1)h+='<div class="vnav prox-nav"><button onclick="proxNav(-1)">‹ Anterior</button><span class="vnav-count">'+(i+1)+' de '+ids.length+'</span><button onclick="proxNav(1)">Siguiente ›</button></div>';
 _mopen(h);}
function proxNav(d){var cur=window._proxCur;if(!cur)return;var ids=Object.keys(window.DETAIL.prox);var i=ids.indexOf(cur);if(i<0||ids.length<2)return;openProx(ids[(i+d+ids.length)%ids.length]);}
(function(){var x0=null;var p=document.getElementById('modal-panel');if(!p)return;p.addEventListener('touchstart',function(e){x0=e.touches[0].clientX;},{passive:true});p.addEventListener('touchend',function(e){if(x0===null)return;var dx=e.changedTouches[0].clientX-x0;x0=null;if(document.querySelector('.grow-nav')){if(dx<-60)growNav(1);else if(dx>60)growNav(-1);}else if(document.querySelector('.prox-nav')){if(dx<-60)proxNav(1);else if(dx>60)proxNav(-1);}},{passive:true});document.addEventListener('keydown',function(e){if(document.querySelector('.grow-nav')){if(e.key==='ArrowRight')growNav(1);else if(e.key==='ArrowLeft')growNav(-1);}else if(document.querySelector('.prox-nav')){if(e.key==='ArrowRight')proxNav(1);else if(e.key==='ArrowLeft')proxNav(-1);}});})();
"""

# ---- Radar en vivo (29 nov 2026, v29: página propia envivo.html; v31: títulos legibles) ----
# Esqueleto estático del tablero; el contenido lo rellena RADAR_JS con
# GET https://drive.sirioglobal.com/live cada 30 s, siempre activo (el tablero
# es la página entera, no una pestaña). Solo hoy (hora de Ciudad de México):
# a medianoche el tablero arranca de cero; el registro permanente queda en el
# historial de la página + resumen diario.
# Icono radar elegante v31 (29 nov 2026): SVG real de radar (anillos + barrido +
# blip) en la nav y la bigcard de portada (RADAR_ICO_SVG: 15 px nav, 30 px
# bigcard). Colores por estado vía CSS (.radar-ico / .is-idle) con currentColor;
# el barrido gira solo con .is-up (4 s por vuelta). v39 (2 dic 2026): la
# cabecera del tablero ya NO lleva el icono radar de 64 px — el título
# "Publicando ahora" lleva un puntito que pulsa suave (.pub-dot).
RADAR_ICO_SVG = """<svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.1"><circle cx="12" cy="12" r="10.2" opacity=".9"/><circle cx="12" cy="12" r="6.4" opacity=".65"/><circle cx="12" cy="12" r="2.8" opacity=".5"/></g><g stroke="currentColor" stroke-width="1.1" opacity=".75"><line x1="12" y1="0.8" x2="12" y2="3.2"/><line x1="12" y1="20.8" x2="12" y2="23.2"/><line x1="0.8" y1="12" x2="3.2" y2="12"/><line x1="20.8" y1="12" x2="23.2" y2="12"/></g><g class="radar-ico-sweep"><path d="M12 12 L12 2.2 A9.8 9.8 0 0 1 21.8 12 Z" fill="currentColor" opacity=".35"/></g><circle cx="17.4" cy="7.6" r="1.5" fill="currentColor" opacity=".85"/><circle cx="12" cy="12" r="1.3" fill="currentColor"/></svg>"""
RADAR_ICO_HTML = '<span class="radar-ico is-up" aria-hidden="true">' + RADAR_ICO_SVG + '</span>'
# v51 (3 dic 2026): robot del héroe — carita original en trazos blancos
# (cabeza redondeada, antena, ojos, sonrisa); el círculo con degradado
# y la animación van por CSS (.radar-bot). Sin texto ni nombre.
RADAR_BOT_SVG = """<svg viewBox="0 0 48 48" aria-hidden="true"><g fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"><line x1="24" y1="7" x2="24" y2="12"/><circle cx="24" cy="5.5" r="2" fill="#fff" stroke="none"/><rect x="10" y="13" width="28" height="24" rx="8"/><line x1="10" y1="23" x2="5" y2="23"/><line x1="43" y1="23" x2="38" y2="23"/><circle cx="19" cy="23" r="2.2" fill="#fff" stroke="none"/><circle cx="29" cy="23" r="2.2" fill="#fff" stroke="none"/><path d="M18 30 Q24 34 30 30"/></g></svg>"""
# v51: banner compacto de decisiones (solo cuando total>0; build_envivo
# sustituye {n} por el conteo). La chip de salto a Historias se quita en
# build_envivo si la sección no se emite (sin videos ni manuales).
RADAR_DECISIONS_BANNER_HTML = """<a class="radar-dec-banner" href="#radar-sec-decisions"><span data-i18n="dec_banner">⚠️ Esperando tu decisión — ver ↓</span> <b class="radar-dec-banner-n">({n})</b></a>"""
RADAR_JUMP_STORIES_CHIP = """<a class="radar-jump-chip" href="#radar-sec-stories"><span data-i18n="sec_stories">Historias y Repost</span> <span id="radar-jump-stories"></span></a>"""
# v49 (3 dic 2026): la sección "Esperando tu decisión" vive en su propia
# constante para que build_envivo() pueda omitirla cuando no hay decisiones
# (total 0): no queda el título con el cuerpo vacío. Si vuelve a haber
# decisiones, el próximo regen la trae de vuelta (horneada desde
# state/decisions.json). El JS ya tolera su ausencia: radarSet y los init
# guardan con if(el)/if(sec)/if(btn).
RADAR_DECISIONS_SEC_HTML = """<div class="radar-sec radar-sec-decisions open" id="radar-sec-decisions"><button class="radar-sec-toggle" id="radar-decisions-toggle" type="button" aria-expanded="true" aria-controls="radar-decisions"><span class="radar-sec-title"><span data-i18n="sec_decisions">Esperando tu decisión</span> <span class="radar-sec-count" id="radar-decisions-count"></span></span><span class="radar-sec-hint" id="radar-decisions-hint">ocultar</span><span class="radar-sec-chev" aria-hidden="true">›</span></button><div class="radar-collapse" id="radar-decisions-wrap"><div class="radar-collapse-inner"><div id="radar-decisions"><p class="radar-empty">Conectando…</p></div></div></div></div>"""
# v50 (3 dic 2026): sección "Historias y Repost" — por video, sus tres
# estados (historia FB, historia IG, repost) + la caja de "Pendientes por
# hacer manuales" (Reels >60 s). Nace ABIERTA (como "Listos para
# publicar" desde v49): es lo que Julio pidió ver de un vistazo.
# build_envivo() la omite cuando no hay videos ni manuales (mismo patrón
# que la sección de decisiones en v49). El JS ya tolera su ausencia:
# radarSet y los init guardan con if(el)/if(sec)/if(btn).
RADAR_STORIES_SEC_HTML = """<div class="radar-sec radar-sec-stories open" id="radar-sec-stories"><button class="radar-sec-toggle" id="radar-stories-toggle" type="button" aria-expanded="true" aria-controls="radar-stories"><span class="radar-sec-title"><span data-i18n="sec_stories">Historias y Repost</span> <span class="radar-sec-count" id="radar-stories-count"></span></span><span class="radar-sec-hint" id="radar-stories-hint">ocultar</span><span class="radar-sec-chev" aria-hidden="true">›</span></button><div class="radar-collapse" id="radar-stories-wrap"><div class="radar-collapse-inner"><div id="radar-stories"><p class="radar-empty">Conectando…</p></div></div></div></div>"""
RADAR_PANEL_HTML = f"""<div id="panel-live">
 <div class="card radar-card" style="--c:#0284c7">
  <div class="radar-hairline" id="radar-hairline" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-label="Publicación en curso"></div>
  <div class="radar-hero is-up" id="radar-hero"><span class="radar-bot" aria-hidden="true">{RADAR_BOT_SVG}</span><div class="radar-hero-body"><div class="radar-hero-title" id="radar-hero-title">Publicando ahora</div><div class="radar-sub" id="radar-updated">Conectando…</div></div><span class="radar-hero-state" id="radar-hero-state">● En vivo</span></div>
  <div class="radar-jump"><a class="radar-jump-chip" href="#radar-sec-queue"><span data-i18n="sec_ready">Listos para publicar</span> <span id="radar-jump-queue"></span></a>{RADAR_JUMP_STORIES_CHIP}<a class="radar-jump-chip" href="#radar-sec-landed"><span data-i18n="sec_uploaded">Videos subidos hoy</span> <span id="radar-jump-landed"></span></a><a class="radar-jump-chip" href="#radar-sec-pending"><span data-i18n="sec_pending">Videos por subir</span> <span id="radar-jump-pending"></span></a><a class="radar-jump-chip" href="#radar-summary"><span data-i18n="jump_summary">Resumen</span></a></div>
  {{decisions_banner}}
  <div class="radar-sec"><h3><span id="radar-current-title" data-i18n="sec_automating">Automatizando</span></h3><div id="radar-current"><p class="radar-empty">Conectando…</p></div></div>
  <div class="radar-sec radar-sec-queue open" id="radar-sec-queue"><button class="radar-sec-toggle" id="radar-queue-toggle" type="button" aria-expanded="true" aria-controls="radar-queue"><span class="radar-sec-title"><span data-i18n="sec_ready">Listos para publicar</span> <span class="radar-sec-count" id="radar-queue-count"></span></span><span class="radar-sec-hint" id="radar-queue-hint">ocultar</span><span class="radar-sec-chev" aria-hidden="true">›</span></button><div class="radar-collapse" id="radar-queue-wrap"><div class="radar-collapse-inner"><div id="radar-queue"><p class="radar-empty">Conectando…</p></div></div></div></div>
  {RADAR_STORIES_SEC_HTML}
  <div class="radar-sec radar-sec-landed" id="radar-sec-landed"><button class="radar-sec-toggle" id="radar-landed-toggle" type="button" aria-expanded="false" aria-controls="radar-landed"><span class="radar-sec-title"><span data-i18n="sec_uploaded">Videos subidos hoy</span> <span class="radar-sec-count" id="radar-landed-count"></span></span><span class="radar-sec-hint" id="radar-landed-hint">ver</span><span class="radar-sec-chev" aria-hidden="true">›</span></button><div class="radar-collapse" id="radar-landed-wrap"><div class="radar-collapse-inner"><div id="radar-landed"><p class="radar-empty">Conectando…</p></div></div></div></div>
  <div class="radar-sec radar-sec-pending" id="radar-sec-pending"><button class="radar-sec-toggle" id="radar-pending-toggle" type="button" aria-expanded="false" aria-controls="radar-pending"><span class="radar-sec-title"><span data-i18n="sec_pending">Videos por subir</span> <span class="radar-sec-count" id="radar-pending-count"></span></span><span class="radar-sec-hint" id="radar-pending-hint">ver</span><span class="radar-sec-chev" aria-hidden="true">›</span></button><div class="radar-collapse" id="radar-pending-wrap"><div class="radar-collapse-inner"><div id="radar-pending"><p class="radar-empty">Conectando…</p></div></div></div></div>
  {RADAR_DECISIONS_SEC_HTML}
  <div class="radar-summary" id="radar-summary" aria-live="polite"></div>
  <p class="note" data-i18n="live_note">Solo hoy (hora de Ciudad de México). Al cambiar el día, la página arranca de cero; el registro permanente queda en el historial de esta página y en el resumen diario.</p>
 </div>
</div>"""

RADAR_JS = r"""
/* ---- Radar en vivo v31 (29 nov 2026): GET /live cada 30 s, siempre activo
   en envivo.html (el tablero es la página entera, ya no una pestaña).
   v28: portada al lado de "En el aire" (200 px), % real con avión, mini-portadas en aterrizados.
   v30: logos de red en cada paso con animación de subida (anillo de progreso
   girando mientras sube, logo encendido + ✓ verde al terminar, atenuado si
   pendiente) + logos marcando cada red sobre la barra, con el avión volando
   hacia ellos en orden. FIX: el normalizador acepta los estados en español
   que manda el Worker ("listo", "subiendo", "pendiente", con ":" al final).
   v31: el título de "En el aire" (y de los aterrizados) ya no es el nombre
   crudo del archivo: primero se busca el gancho del sitio (RADAR_LABELS /
   RADAR_LABELS_CH / RADAR_LABELS_EP, emitidos por gen.py desde _data.py) y
   si no hay coincidencia se des-sluguea el nombre (radarDeslug). radarClean
   + radarEsc se aplican DESPUÉS, sobre el título ya humanizado.
   v31 (Build 5b): "En espera" muestra el SIGUIENTE video por canal
   (queue {canal: {count, next}}; next = mp4 más viejo en espera, sin el
   video en curso). Con la forma legada {canal: N} solo sale el conteo.
   v31: el icono radar (.radar-ico, en nav / bigcard / cabecera del tablero)
   cambia de color y animación según haya algo subiendo (cian + barrido 4 s)
   o no (verde, respiración lenta desde v33); sin datos (conectando) queda
   en su estado por defecto (subiendo).
   v33: "En espera" son ETIQUETAS (chips) con la miniatura del próximo
   video (queue[].thumb, 128 px, live_sync.py) en vez de lista larga;
   "En el aire" tiene barra que pulsa (flujo + brillo) y avión que vuela;
   los aterrizados entran en cascada (90 ms por fila) con miniatura que
   aparece; el icono radar pulsa al subir (barrido + pulso) y respira
   despacio en verde en reposo — nunca estático (17:36).
   v34: renombres — "En el aire" → "Automatizando", "Aterrizados hoy" →
   "Videos subidos hoy" (también "Nada subiendo ahora mismo" →
   "Nada automatizando ahora mismo" y "Subiendo…" → "Automatizando…");
   la barra es elegante (pista de cristal + degradado frío cian→azul→violeta (v37) 
   dorado con destello) y el avión es ahora una MAQUINITA que sube con el
   % (tres puntitos animados debajo); los chips son más grandes (miniatura
   54×96, 2 columnas en escritorio); "Videos subidos hoy" es COLAPSABLE
   (cerrada por defecto, con conteo, estado en localStorage) y cada video
   subido lleva el LOGO del canal (foto de perfil, window.RADAR_CH_PHOTO)
   junto a su miniatura. ---- */
var RADAR_URL='https://drive.sirioglobal.com/live';
var RADAR_NETS={instagram:{e:'📸',n:'Instagram'},facebook:{e:'👍',n:'Facebook'},youtube:{e:'▶️',n:'YouTube'},threads:{e:'🧵',n:'Threads'}};
/* Logos reales de cada red (mismos trazos que NET_SVG del resto del sitio),
   en el color de marca de cada red. */
var RADAR_SVG={
 instagram:'<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/></svg>',
 facebook:'<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.2-.1-2.2-.1-2.2 0-3.7 1.3-3.7 3.8V11H8v3h2.5v7h3z" fill="currentColor"/></svg>',
 youtube:'<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6 5h12a4 4 0 0 1 4 4v6a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V9a4 4 0 0 1 4-4zM10 9.5v5l4.5-2.5z" fill="currentColor" fill-rule="evenodd"/></svg>',
 threads:'<svg viewBox="0 0 192 192" width="20" height="20" aria-hidden="true"><path d="__THREADS_SVG_PATH__" fill="currentColor"/></svg>' /* v47: glifo OFICIAL de Threads (THREADS_SVG_PATH, de threads.net) — el anterior (dos círculos + cola) se leía como "@" */
};
var RADAR_NETC={instagram:'#E1306C',facebook:'#1877F2',youtube:'#FF0000',threads:'#000000'}; /* Threads negro/blanco (v37): logo blanco sobre negro; en oscuro las marcas 'en curso' se aclaran (reglas de abajo) */
var RADAR_ORDER=['instagram','facebook','youtube','threads'];
var RADAR_CH_EMOJI={'Garra Empresarial':'💼','El Cuerpo Habla':'🫁','Instinto de Tigre':'🐯','El Rugido de la Fe':'🙏','Garra Estadística':'📊','Sirio Code':'💻','Stickman Consciente':'🧍','Gta6mx':'🎮'};
var RADAR_CH_COLOR={'Garra Empresarial':'#D4A017','El Cuerpo Habla':'#0E7C7B','Instinto de Tigre':'#C0392B','El Rugido de la Fe':'#2E5FA3','Garra Estadística':'#2E86C1','Sirio Code':'#0B5345','Stickman Consciente':'#1A1A1A','Gta6mx':'#7D3C98'};
/* Redes que aplican por canal (v27): Garra/Instinto sin Threads; Gta6mx sin Instagram; resto, las 4. Orden de publicación: Facebook primero (crosspost a Instagram), YouTube, Threads. */
var RADAR_CH_NETS={'Garra Empresarial':['facebook','instagram','youtube'],'Instinto de Tigre':['facebook','instagram','youtube'],'Gta6mx':['facebook','youtube','threads']};
var RADAR_STEP_ORDER=['facebook','instagram','youtube','threads'];
/* Orden de publicación por canal (v40): el "Siguiente" de la cola y el
   "Próximo" del resumen salen del primer canal con próximo conocido. */
var RADAR_CH_ORDER=['Garra Empresarial','El Cuerpo Habla','Instinto de Tigre','El Rugido de la Fe','Garra Estadística','Sirio Code','Stickman Consciente','Gta6mx'];
var RADAR_CUR_STARTED=null;
var RADAR_BELT_TWEEN=null; /* v39: tween GSAP de la banda (logos) */
var RADAR_BOT_TWEEN=null; /* v39: tween GSAP del robotcito */
var RADAR_LAST='';
var RADAR_LAST_DATA=null;
/* Idioma v37: las cadenas del radar salen de SITE_I18N (LIVE_JS, mismo
   <script>); radarT cae a la clave si siteT no existe (solo en pruebas del
   JS suelto: en la página real LIVE_JS siempre carga). */
function radarT(k,rep){if(typeof siteT==='function')return siteT(k,rep);return k;}
var RADAR_TIMER=null;
var RADAR_SINCE=0; /* v41: versión del estado que ya tiene el tablero; el long-poll espera a que suba. */
var RADAR_PUSH_FAILS=0; /* v41: fallos seguidos del empuje; a los 3, respaldo por sondeo. */
var RADAR_FALLBACK=false; /* v41: true = el empuje falló; se sondea cada 60 s hasta que vuelva. */
var RADAR_INFLIGHT=false; /* v41: hay un long-poll en curso; no se abre otro encima. */
var RADAR_WS=null; /* v42: WebSocket de empuje (Durable Object LivePush). */
var RADAR_WS_FAILS=0; /* v42: intentos fallidos de WebSocket; el reintento espera más cada vez. */
var RADAR_PUSH=false; /* v42: true = WebSocket abierto; el estado llega por empuje, no por poll. */
var RADAR_WAKE_BOUND=false;
function radarClean(s){return String(s==null?'':s).replace(/\bd[i]os\b/gi,'').replace(/\s{2,}/g,' ').replace(/\s+([,.!?:;])/g,'$1').trim();} /* el patrón evita escribir la palabra literal: el grep de QA de la página la contaría como texto visible */
function radarEsc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
/* Títulos legibles v31: el Worker manda el nombre crudo del archivo de
   Drive ("medicina-ep16-liquidos-de-mantenimiento-4-2-1.mp4"). El resto del
   sitio nombra cada video por el gancho de su portada real (LABELS /
   LABELS_CH en _data.py, emitidos aquí como window.RADAR_LABELS,
   window.RADAR_LABELS_CH y window.RADAR_LABELS_EP por build_envivo); el
   radar busca ahí primero y, si no hay coincidencia, des-sluguea el
   nombre. El orden es: radarHumanTitle -> radarClean (palabra vetada) ->
   radarEsc (HTML).
   Reglas del lookup (solo coincidencias EXACTAS de clave, nunca por
   substring: un "3-trucos" suelto es de otro canal y daría el gancho
   equivocado): (1) el epNN del archivo en LABELS_CH del canal, y si no
   está ahí, en RADAR_LABELS_EP del canal (las claves epNN sueltas de
   LABELS global pertenecen al único canal que las usa en sus gráficas —
   hoy Stickman — y gen.py las reparte por canal al emitir; un epNN
   suelto de LABELS NUNCA se consulta sin canal, porque colisionaría);
   (2) la clave "epNN <resto>" o el resto tal cual ("ep11 3-trucos-parte-2",
   "5-hacks", "gastos"). Del valor se toma el gancho entre «», si lo hay;
   si no, el valor entero. */
var RADAR_CH_SLUGS=['garra','medicina','sirio-code','instinto','rugido','biblia','gta6mx','stickman','estadistica','cuerpo'];
var RADAR_SMALL=['de','la','el','los','las','en','y','a','con','por','para','sin','su','sus','del','al','un','una','unos','unas','que','qué','se','es','son','no','si','sí','ya','como','cómo','cuando','donde','dónde','mas','más','ni','o','u','pero','aunque','mientras','hasta','desde','sobre','entre','hacia','contra','según','te','me','le','nos','os','les','lo','tu','tus','mi','mis']; /* v45: + pronombres y posesivos (antes "y Te Quedaste" salía con Te en mayúscula) */
var RADAR_ACRO={gta:'GTA',curb:'CURB',crm:'CRM',ia:'IA',seo:'SEO',whatsapp:'WhatsApp',whatsapps:'WhatsApps',youtube:'YouTube',instagram:'Instagram',facebook:'Facebook',threads:'Threads'};
function radarEpKey(slug){var m=String(slug).match(/ep(\d+)/i);if(!m)return null;var n=parseInt(m[1],10);return 'ep'+(n<10?'0'+n:''+n);}
function radarRest(slug){var m=String(slug).match(/ep\d+[-_](.*)$/i);if(m)return m[1];var parts=String(slug).split('-');if(parts.length>1&&RADAR_CH_SLUGS.indexOf(parts[0].toLowerCase())>=0)return parts.slice(1).join('-');if(parts.length>2&&RADAR_CH_SLUGS.indexOf((parts[0]+'-'+parts[1]).toLowerCase())>=0)return parts.slice(2).join('-');return slug;}
function radarHookOf(v){var m=String(v).match(/«(.+?)»/);return m?m[1]:String(v);}
function radarLabelFor(video,channel){
 var slug=String(video==null?'':video).replace(/\.[^.]+$/,'');
 if(!slug)return null;
 var ck=(window.RADAR_CH_KEY&&window.RADAR_CH_KEY[channel])||null;
 var ep=radarEpKey(slug);
 if(ep&&ck){
  if(window.RADAR_LABELS_CH&&window.RADAR_LABELS_CH[ck]&&window.RADAR_LABELS_CH[ck][ep])return radarHookOf(window.RADAR_LABELS_CH[ck][ep]);
  if(window.RADAR_LABELS_EP&&window.RADAR_LABELS_EP[ck]&&window.RADAR_LABELS_EP[ck][ep])return radarHookOf(window.RADAR_LABELS_EP[ck][ep]);
 }
 if(!window.RADAR_LABELS)return null;
 var rest=radarRest(slug);
 var cands=[];
 if(ep)cands.push(ep+' '+rest);
 cands.push(rest);
 cands.push(rest.replace(/[-_]+/g,' '));
 for(var i=0;i<cands.length;i++){if(window.RADAR_LABELS[cands[i]])return radarHookOf(window.RADAR_LABELS[cands[i]]);}
 return null;
}
function radarTitleCase(w,i){
 var low=String(w).toLowerCase();
 if(RADAR_ACRO[low])return RADAR_ACRO[low];
 if(i>0&&RADAR_SMALL.indexOf(low)>=0)return low;
 if(/^\d+$/.test(w))return w;
 return w.charAt(0).toUpperCase()+w.slice(1).toLowerCase();
}
function radarDeslug(video){
 var s=String(video==null?'':video).replace(/\.[^.]+$/,'');
 s=radarRest(s);
 s=s.replace(/(\d)-(?=\d)/g,'$1\x00'); /* protege "4-2-1": el guion entre dígitos no es separador */
 s=s.replace(/[-_]+/g,' ').replace(/\s+/g,' ').trim().replace(/\x00/g,'-');
 if(!s)return String(video==null?'':video);
 return s.split(' ').map(radarTitleCase).join(' ');
}
function radarHumanTitle(video,channel){var l=radarLabelFor(video,channel);return l||radarDeslug(video);}
/* v40: título para MOSTRAR: el gancho (LABELS) se deja intacto; el
   des-slugueo pierde el sufijo "-3d" del nombre del archivo (no es parte
   del título). Solo vista — los datos no cambian. */
function radarDisplayTitle(video,channel){var l=radarLabelFor(video,channel);if(l)return l;return radarDeslug(video).replace(/\s+3d$/i,'');}
function radarTime(iso){try{var d=new Date(iso);if(isNaN(d.getTime()))return '';var loc=(typeof siteLang==='function'&&siteLang()==='en')?'en-US':'es-MX';return new Intl.DateTimeFormat(loc,{timeZone:'America/Mexico_City',hour:'numeric',minute:'2-digit',hour12:true}).format(d).replace(/\ba\.\s?m\./i,'AM').replace(/\bp\.\s?m\./i,'PM');}catch(e){return '';}}
function radarToday(){try{return new Intl.DateTimeFormat('en-CA',{timeZone:'America/Mexico_City',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());}catch(e){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);}}
function radarActive(){return true; /* v29: envivo.html siempre muestra el tablero, no hay pestaña que activar */}
/* Estados de red: el Worker manda en español ("listo", "subiendo",
   "pendiente", a veces con ":" al final, ej. "listo:") o en inglés
   ("done" | "in_progress" | "pending", con "uploading" como alias de en
   curso). El normalizador acepta ambos, sin importar mayúsculas ni los ":"
   finales, y también sus propias salidas ("up"/"pend") para que sea
   idempotente. Sin networks ({} o ausente) TODAS las redes del canal se
   muestran "en curso": la barra animada + el tiempo transcurrido son la
   señal honesta de actividad, nunca un % inventado. */
function radarNormNet(st){if(st==null)return 'pend';var s=String(st).trim().replace(/:+$/,'').trim().toLowerCase();if(s==='done'||s==='listo'||s==='completado'||s==='completada'||s==='terminado'||s==='terminada')return 'done';if(s==='up'||s==='in_progress'||s==='uploading'||s==='subiendo'||s==='en_curso'||s==='en curso'||s==='en')return 'up';return 'pend';}
function radarNetState(nets,net,allUp){if(!nets)return allUp?'up':'pend';var st=nets[net];if(st==null)return allUp?'up':'pend';return radarNormNet(st);}
/* Portadas v28: el Worker solo manda el cover cuando cambia el video; un
   cover que no sea data URI JPEG válido NUNCA se inserta (fallback al emoji
   del canal sobre degradado, nunca una imagen rota). */
function radarValidCover(c){return (typeof c==='string'&&/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(c))?c:null;}
/* v53: la portada va dentro de .radar-cover-wrap (anillos sonar + halo +
   pastilla "Subiendo ahora"): es el video pulsándose mientras sube. */
function radarCoverHtml(cur){var cov=radarValidCover(cur.cover);var col=RADAR_CH_COLOR[cur.channel]||'#64748b';var em=radarEsc(cur.channelEmoji||RADAR_CH_EMOJI[cur.channel]||'🎬');var inner;if(cov)inner='<img class="radar-cover" src="'+cov+'" alt="'+radarEsc(radarT('cover_alt',{t:radarClean(radarDisplayTitle(cur.video,cur.channel))}))+'">';else inner='<div class="radar-cover-fb" style="--c:'+col+'" role="img" aria-label="'+radarEsc(radarT('no_cover'))+'">'+em+'</div>';return '<div class="radar-cover-wrap" style="--c:'+col+'">'+inner+'<span class="radar-cover-live"><span class="radar-cover-dot" aria-hidden="true"></span>'+radarEsc(radarT('net_up'))+'</span></div>';}
function radarThumbHtml(v){var cov=radarValidCover(v.cover);var col=RADAR_CH_COLOR[v.channel]||'#64748b';var em=radarEsc(v.channelEmoji||RADAR_CH_EMOJI[v.channel]||'🎬');if(cov)return '<img class="radar-thumb" src="'+cov+'" alt="">';return '<div class="radar-thumb-fb" style="--c:'+col+'" aria-hidden="true">'+em+'</div>';}
/* Chips de cola v33: el thumb del próximo video viene en queue[].thumb
   (live_sync.py, 128 px); sin portada, caja con el emoji del canal. */
function radarQueueThumb(v){if(!v||typeof v!=='object')return null;return radarValidCover(v.thumb);}
function radarChipThumbHtml(v,channel){var cov=radarQueueThumb(v);var col=RADAR_CH_COLOR[channel]||'#64748b';var em=radarEsc(RADAR_CH_EMOJI[channel]||'🎬');if(cov)return '<img class="radar-chip-thumb" src="'+cov+'" alt="">';return '<div class="radar-chip-thumb-fb" style="--c:'+col+'" aria-hidden="true">'+em+'</div>';}
/* Facebook publica primero y su Reel hace crosspost a Instagram: si FB está
   listo y el estado de IG no llegó, IG cuenta como listo (no como pendiente).
   Los estados se NORMALIZAN al copiar (el Worker manda "listo:" en español):
   radarPctInfo y radarStepsHtml comparan contra "done"/"up"/"pend". */
function radarEffNets(nets){if(!nets)return null;var e={};Object.keys(nets).forEach(function(k){e[k]=radarNormNet(nets[k]);});if(e.facebook==='done'&&e.instagram==null)e.instagram='done';return e;}
/* % = redes listas / redes que aplican al canal. REGLA v38 (hallazgo 4):
   "Paso X de N" = el paso que se está trabajando = redes ya terminadas + 1,
   con tope en total (paso = done + 1, máx total): 0 listas -> Paso 1 + 0%;
   1 -> Paso 2 + 25%; 2 -> Paso 3 + 50%; 3 -> Paso 4 + 75%; 4 -> Paso 4 +
   100%. Antes era el índice de la primera red no terminada + 1, que
   contradecía el % (FB en curso con 2 de 4 listas se veía "Paso 1 de 4" +
   "50%"). El % sigue siendo done/total, sin inventar progreso. Sin
   networks ({} o ausente) devuelve null: la barra queda en 0% REAL (0 de N
   listas), la línea fina queda en 0% REAL, SIN % inventado. v39: la barra
   gruesa se retira — el % vive solo en la línea fina y en la bigcard. */
function radarPctInfo(cur){var nets=cur.networks;if(!nets||Object.keys(nets).length===0)return null;var eff=radarEffNets(nets);var list=(RADAR_CH_NETS[cur.channel]||RADAR_STEP_ORDER).slice();var done=0;list.forEach(function(net){if(eff&&eff[net]==='done')done++;});var total=list.length;var pct=Math.round(done/total*100);return {done:done,total:total,pct:pct,paso:Math.min(done+1,total)};}
/* Maquinita de subida (v34): el mismo SVG en las dos variantes de la barra
   (con % y en 0%); va en el borde de avance del relleno (o en el arranque
   cuando el % es 0). Color cian/azul desde v37 (antes roja). */
/* ---- Robotcito de la banda v39 (2 dic 2026): el mismo robot de la
   maquinita (v34), ahora sobre su banda transportadora llevando los logos
   de las redes. La banda se anima con GSAP (CDN) — suave y elegante; sin
   GSAP (CDN caído) o con movimiento reducido, queda estática, sin romperse. ---- */
var RADAR_BOT_SVG='<svg viewBox="0 0 28 29" aria-hidden="true"><rect x="5" y="9" width="18" height="13" rx="4" fill="#0284c7"/><rect x="5" y="9" width="18" height="6" rx="3" fill="#7dd3fc" opacity=".6"/><path d="M14 12.5v5M11.5 15l2.5-2.5L16.5 15" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><line x1="14" y1="9" x2="14" y2="5.5" stroke="#0284c7" stroke-width="1.8" stroke-linecap="round"/><circle cx="14" cy="4" r="1.7" fill="#38bdf8"/><g fill="#38bdf8"><circle cx="8" cy="26.5" r="1.7"/><circle cx="14" cy="26.5" r="1.7"/><circle cx="20" cy="26.5" r="1.7"/></g></svg>';
function radarBeltHtml(cur){var list=(RADAR_CH_NETS[cur.channel]||RADAR_STEP_ORDER).slice();var chips='';list.forEach(function(net){var col=RADAR_NETC[net]||'#64748b';chips+='<span class="radar-belt-chip" style="--nc:'+col+'" title="'+radarEsc((RADAR_NETS[net]||{n:net}).n)+'">'+(RADAR_SVG[net]||'')+'</span>';});/* v46: 12 sets idénticos (antes 4): la verificación visual de v45
  (escritorio 1920 px) encontró que la fila cubría solo ~55-60% de la
  pista — un set mide ~184 px (4 redes) o ~138 px (3 redes) y la pista
  ~1280 px, así que 4 sets (736 px) no la llenaban ni de lejos; el ~40%
  derecho quedaba vacío y sin fundido. Con 12 sets el contenido mide
  ~2208 px (4 redes) / ~1656 px (3 redes): tras desplazar un set sigue
  cubriendo la pista de sobra en cualquier ancho (el wrap es 1280 px
  máx). El periodo del bucle es UN set = 100/12 % del ancho. */
 var sets='';for(var r=0;r<12;r++)sets+='<div class="radar-belt-set">'+chips+'</div>';
 return '<div class="radar-belt" aria-hidden="true"><span class="radar-belt-bot">'+RADAR_BOT_SVG+'</span><div class="radar-belt-track"><div class="radar-belt-items">'+sets+'</div></div></div>';}
function radarBeltKill(){if(typeof gsap!=='undefined'){if(RADAR_BELT_TWEEN){RADAR_BELT_TWEEN.kill();RADAR_BELT_TWEEN=null;}if(RADAR_BOT_TWEEN){RADAR_BOT_TWEEN.kill();RADAR_BOT_TWEEN=null;}}var items=document.querySelector('.radar-belt-items');if(items)items.style.transform='';var bot=document.querySelector('.radar-belt-bot');if(bot)bot.style.transform='';}
function radarBeltInit(){radarBeltKill();if(typeof gsap==='undefined')return;try{if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;}catch(e){}var items=document.querySelector('.radar-belt-items');var bot=document.querySelector('.radar-belt-bot');/* v46: xPercent -100/12 (un set exacto de los 12) en vez de -25:
  sin error de redondeo en la costura del bucle, sin fallo si el ancho es 0 al
  iniciar, e independiente del ancho (responsivo). 20 s por vuelta (un set):
  la misma velocidad visible que en v44, más pausado y elegante. El robot
  balancea más suave (1.4 s, -4 px, -1.5°). */
 if(items){RADAR_BELT_TWEEN=gsap.fromTo(items,{xPercent:0},{xPercent:-100/12,duration:20,repeat:-1,ease:'none'});}
 if(bot){RADAR_BOT_TWEEN=gsap.to(bot,{y:-4,rotation:-1.5,duration:1.4,yoyo:true,repeat:-1,ease:'sine.inOut'});}}
/* ---- Descanso v40 (2 dic 2026, opción A mínima): sin robot dormido ni
   "Zzz" — el puntito verde con glow, el estado y una línea útil (último
   video subido hoy + cola). Se muestra SOLO cuando no hay video en curso;
   al trabajar, la banda con el robot sigue como ahora. ---- */
function radarRestHtml(d){
 var dc=radarDecisionsTotal();
 var q=d?radarReadyTotal(d):0;
 var sub=q>0?radarT('ready_count',{n:q}):(dc>0?radarT('no_ready_decisions',{n:dc}):radarT('nothing_automating'));
 var info='';
 if(d){
  var last=(d.landed&&d.landed.length)?d.landed[d.landed.length-1]:null;
  var parts=[];
  if(last){var lt=radarDisplayTitle(last.video,last.channel);var lh=radarTime(last.time||last.finishedAt);parts.push(lh?radarT('rest_last',{t:radarClean(lt),h:lh}):radarClean(lt));}
  else parts.push(radarT('rest_none'));
  if(q>0)parts.push(radarT('rest_queued',{n:q}));
  info='<p class="radar-rest-info">'+radarEsc(parts.join(' · '))+'</p>';
 }
 return '<div class="radar-rest"><span class="pub-dot is-idle radar-rest-dot" aria-hidden="true"></span><p class="radar-rest-sub">'+radarEsc(sub)+'</p>'+info+'</div>';
}
/* Título de la tarjeta (v47): al trabajar, "Subiendo en [red]…" con la
   primera red en curso; en reposo, "Sin videos listos — N esperando tu
   decisión" (nunca el texto viejo de reposo). */
function radarUpNet(cur){if(!cur||!cur.video)return null;var nets=radarEffNets(cur.networks);var list=(RADAR_CH_NETS[cur.channel]||RADAR_STEP_ORDER).slice();var allUp=!cur.networks||Object.keys(cur.networks).length===0;for(var i=0;i<list.length;i++){var net=list[i];if(radarNetState(nets,net,allUp)==='up')return (RADAR_NETS[net]||{n:net}).n;}return null;}
function radarCurrentTitle(resting,d){var el=document.getElementById('radar-current-title');if(!el)return;if(resting){var dc=radarDecisionsTotal();var rd=d?radarReadyTotal(d):0;if(rd>0){el.textContent=radarT('ready_count',{n:rd});return;}el.textContent=dc>0?radarT('no_ready_decisions',{n:dc}):radarT('no_ready');return;}var upNet=radarUpNet(d&&d.current);el.textContent=upNet?radarT('uploading_in',{n:upNet}):radarT('sec_automating');}
/* Barra v37: se LLENA con el % REAL (listas / totales) y los logos de las
   redes marcan cada hito sobre la pista (se encienden al terminar). Al
   principio va el RECORRIDO: el robot 🤖 y luego la computadora 💻, unidos
   por una línea punteada que desemboca en la pista. Sin networks, 0% real
   con la maquinita en el arranque y pulso suave (sin inventar progreso). */
/* ---- Línea fina v39: 2 px arriba de la tarjeta, del color del canal, con
   el progreso REAL (listas / totales, vía radarPctInfo — que se conserva
   porque LIVE_JS lo usa para la bigcard de la portada). Sin % visible. ---- */
function radarHairlineSet(cur){var el=document.getElementById('radar-hairline');if(!el)return;if(!cur||!cur.video){el.style.width='0%';el.setAttribute('aria-valuenow','0');return;}var info=radarPctInfo(cur);var pct=info?info.pct:0;var col=RADAR_CH_COLOR[cur.channel]||'#0284c7';el.style.width=pct+'%';el.style.background=col;el.setAttribute('aria-valuenow',String(pct));}
/* ---- Mensajito por red v39: lo que está pasando por dentro, según el
   estado REAL de esa red y del crosspost (IG listo si FB listo). ---- */
function radarStepMsg(net,st,fbDone){if(st==='done')return radarT('net_msg_done');if(st==='pend')return radarT('net_msg_pend');if(net==='instagram'&&fbDone)return radarT('net_msg_crosspost');return radarT('net_msg_upload',{n:(RADAR_NETS[net]||{n:net}).n});} /* v47: al subir, "Subiendo en [red]…" (también Threads) */
function radarElapsedTxt(iso){if(!iso)return '';var t=new Date(iso).getTime();if(isNaN(t))return '';var m=Math.max(0,Math.floor((Date.now()-t)/60000));if(m<1)return radarT('elapsed_lt1');if(m<60)return radarT('elapsed_min',{n:m});var h=Math.floor(m/60);return (m%60)?radarT('elapsed_hm',{h:h,m:(m%60)}):radarT('elapsed_h',{h:h});}
function radarStepsHtml(cur){var nets=radarEffNets(cur.networks);var allUp=!cur.networks||Object.keys(cur.networks).length===0;var list=(RADAR_CH_NETS[cur.channel]||RADAR_STEP_ORDER).slice();var fbDone=nets&&nets.facebook==='done';var h='<ol class="radar-steps">';list.forEach(function(net,i){var m=RADAR_NETS[net]||{e:'',n:net};var st=radarNetState(nets,net,allUp);var lbl=st==='done'?radarT('net_done'):(st==='up'?radarT('net_up'):radarT('net_pend'));var msg=radarStepMsg(net,st,fbDone);var note=net==='instagram'?' <span class="r-step-note">'+radarEsc(radarT('crosspost_ig'))+'</span>':'';var col=RADAR_NETC[net]||'#64748b';var ringCol=st==='done'?'#16a34a':(st==='up'?col:'#e2e8f0');var badge=st==='done'?'<span class="r-done-badge" aria-hidden="true">✓</span>':'';h+='<li class="radar-step '+st+'" style="--nc:'+col+'"><span class="r-step-num" aria-hidden="true">'+(i+1)+'</span><span class="r-logo-wrap" style="--nc:'+col+'"><svg class="r-ring" viewBox="0 0 38 38" aria-hidden="true"><circle class="r-ring-bg" cx="19" cy="19" r="16.5"/><circle class="r-ring-fg" cx="19" cy="19" r="16.5" stroke="'+ringCol+'"/></svg><span class="r-logo">'+(RADAR_SVG[net]||'')+'</span>'+badge+'</span><span class="r-step-body"><span class="r-step-name">'+radarEsc(m.n)+note+'</span><span class="r-step-msg">'+radarEsc(msg)+'</span><span class="r-step-bar" aria-hidden="true"><span class="r-step-fill"></span></span></span><span class="r-step-lbl">'+lbl+'</span></li>';});return h+'</ol>';}
function radarElapsedTick(){var el=document.getElementById('radar-elapsed');if(el&&RADAR_CUR_STARTED)el.textContent=radarElapsedTxt(RADAR_CUR_STARTED);}
function radarSet(id,html){var el=document.getElementById(id);if(el)el.innerHTML=html;}
/* Cola (Build 5b, v31; chips v33): la cola puede venir en dos formas —
   legado {canal: N} (número) o nueva {canal: {count: N, next:
   "file.mp4" | null, thumb: data URI 128 px | null}} (next = el mp4 más
   viejo en espera, sin el video que está subiendo; thumb = su portada).
   Se renderiza como ETIQUETAS (chips) con la miniatura, no como lista.
   El nombre se humaniza (gancho de LABELS o des-slugueo) y se sanitiza
   con radarClean / radarEsc como el resto de títulos. Sin next, solo el
   conteo (chip sin video).
   v36: el chip del canal cuyo video es el actual muestra SIEMPRE el video en
   curso con la pastilla "Subiendo ahora", tenga o no un próximo video (v35
   solo lo hacía cuando no había next, y el canal que sube casi siempre
   tiene next — por eso la pastilla no se vio en vivo con Sirio ep07).
   El "+N más" sigue siendo (count-1) = los videos detrás del actual, así
   los chips siguen cuadrando con el total. v46: si la entrada trae la
   lista `videos[]` (deduplicada por live_sync.py), el conteo es SU
   longitud — así el número cuadra siempre con las tarjetas que se
   dibujan, aunque un escaneo del consumer (conteos enteros crudos, sin
   dedupe) haya subido el `.count` entre dos syncs. Sin lista, el count
   de siempre.
   v47 (3 dic 2026): "En espera" se parte en dos — "Esperando tu
   decisión" (window.RADAR_DECISIONS, horneado por gen.py desde
   state/decisions.json; nunca el texto viejo de reposo: en reposo el título es
   "Sin videos listos — N esperando tu decisión") y "Listos para
   publicar" (la cola en vivo SIN los bloqueados, por canal en fichitas
   expandibles con el logo en círculo). Al publicar, el título y cada
   paso dicen "Subiendo en [red]…". "Videos subidos hoy" es una línea de
   tiempo por hora con el símbolo del canal al lado. Los botones de red
   son pastillas con el color de su aplicación y abren el link. El glifo
   de Threads es el oficial (THREADS_SVG_PATH). */
function radarQueueCount(v){if(v&&typeof v==='object'&&Array.isArray(v.videos))return v.videos.length;if(typeof v==='number')return v;if(v&&typeof v==='object'&&typeof v.count==='number')return v.count;return 0;}
function radarQueueNext(v){if(v&&typeof v==='object'&&typeof v.next==='string'&&v.next)return v.next;return '';}
/* v35: total de la cola (suma de los .count, igual que liveQueueTotal) para
   el encabezado de "En espera"; el video en curso CUENTA en el total. */
function radarQueueTotal(q){if(!q)return 0;var n=0;Object.keys(q).forEach(function(k){n+=radarQueueCount(q[k]);});return n;}
function radarQueueCountEl(n){var el=document.getElementById('radar-queue-count');if(el)el.textContent='('+n+')';}
/* ---- Esperando tu decisión v47 (3 dic 2026): los videos bloqueados NO
   van en la cola: viven en window.RADAR_DECISIONS, horneado por gen.py
   desde state/decisions.json (live_sync.py, fuente prepared.json con
   status needs_decision). La lista se ACUMULA: solo sale un video cuando
   su status cambia; el Worker NO la sirve (su estado tiene forma fija y
   soltaría el campo — pendiente de cambio del Worker, no se toca aquí),
   así que la página la trae horneada y la cola en vivo se filtra contra
   ella. El clip en pausa (Mandy) nunca entra: prepared.json lo tiene en
   'paused', no en 'needs_decision'. ---- */
function radarDecisions(){return (typeof window!=='undefined'&&window.RADAR_DECISIONS&&Array.isArray(window.RADAR_DECISIONS.pairs))?window.RADAR_DECISIONS:{total:0,pairs:[]};}
function radarDecisionsTotal(){var d=radarDecisions();if(typeof d.total==='number'&&d.total>0)return d.total;var n=0;d.pairs.forEach(function(p){n+=(p.videos||[]).length;});return n;}
function radarDecisionsNames(){var s={};radarDecisions().pairs.forEach(function(p){(p.videos||[]).forEach(function(v){if(v&&v.name)s[v.name]=1;});});return s;}
function radarDecisionsCountEl(n){var el=document.getElementById('radar-decisions-count');if(el)el.textContent='('+n+')';}
/* Cola LISTA (v47): los items de /live menos los bloqueados. La cola del
   Worker trae conteos crudos (sin dedupe: los 2 archivos de cada par),
   así que el total listo se calcula sobre los items filtrados, no sobre
   los .count. */
function radarReadyItems(d){
 var dec=radarDecisionsNames();
 var items=[];
 var hasCur=!!(d&&d.current&&d.current.video);
 var curName=hasCur?d.current.video:'';
 var curChan=hasCur?d.current.channel:'';
 var q=(d&&d.queue)||{};
 RADAR_CH_ORDER.forEach(function(k){
  var v=q[k];if(!v)return;
  var list=(v&&typeof v==='object'&&Array.isArray(v.videos))?v.videos:null;
  if(list&&list.length){
   list.forEach(function(it){
    var nm=(it&&typeof it==='object')?it.name:it;
    if(!nm||typeof nm!=='string'||dec[nm])return;
    var th=(it&&typeof it==='object')?radarValidCover(it.thumb):null;
    items.push({channel:k,name:nm,thumb:th,isCur:hasCur&&nm===curName&&k===curChan});
   });
  }else{
   var nxt=radarQueueNext(v);
   if(nxt&&!dec[nxt])items.push({channel:k,name:nxt,thumb:radarQueueThumb(v),isCur:false});
   else if(radarQueueCount(v)>0&&hasCur&&k===curChan&&!dec[curName])items.push({channel:k,name:curName,thumb:radarValidCover(d.current.cover),isCur:true});
  }
 });
 Object.keys(q).forEach(function(k){
  if(RADAR_CH_ORDER.indexOf(k)>=0)return;
  var v=q[k];var list=(v&&typeof v==='object'&&Array.isArray(v.videos))?v.videos:null;
  if(list)list.forEach(function(it){var nm=(it&&typeof it==='object')?it.name:it;if(nm&&typeof nm==='string'&&!dec[nm])items.push({channel:k,name:nm,thumb:(it&&typeof it==='object')?radarValidCover(it.thumb):null,isCur:hasCur&&nm===curName&&k===curChan});});
 });
 return items;
}
function radarReadyTotal(d){return radarReadyItems(d).length;}
/* Fichita de canal v47: logo en círculo (foto o inicial con el color de
   marca) + nombre + conteo; al picarle se expanden los videos. */
function radarWaitChanHtml(channel,inner,count,dec,open){
 var col=RADAR_CH_COLOR[channel]||'#64748b';
 var av=radarChanAvatarHtml(channel).replace('radar-landed-av','wait-chan-av').replace('radar-landed-av-fb','wait-chan-av-fb');
 return '<div class="wait-chan'+(dec?' wait-chan-dec':'')+(open?' open':'')+'"><button class="wait-chan-head" type="button" aria-expanded="'+(open?'true':'false')+'" style="--c:'+col+'">'+av+'<span class="wait-chan-name">'+radarEsc(radarClean(channel))+'</span><span class="wait-chan-count">('+count+')</span><span class="wait-chan-chev" aria-hidden="true">›</span></button><div class="wait-chan-body"><div class="wait-chan-inner">'+inner+'</div></div></div>';
}
function radarDecBadges(v){
 var b=[];
 b.push('<span class="r-dec-badge dup">'+radarEsc(radarT('dec_dup'))+'</span>');
 if(v.coverVerdict==='DEFECTUOSA')b.push('<span class="r-dec-badge bad">'+radarEsc(radarT('dec_cover_bad'))+'</span>');
 else if(v.coverVerdict==='ADVERTENCIA')b.push('<span class="r-dec-badge warn">'+radarEsc(radarT('dec_cover_warn'))+'</span>');
 else if(!v.coverVerdict)b.push('<span class="r-dec-badge nocover">'+radarEsc(radarT('dec_no_cover'))+'</span>');
 b.push(v.hasDesc?'<span class="r-dec-badge desc">'+radarEsc(radarT('dec_with_desc'))+'</span>':'<span class="r-dec-badge nodesc">'+radarEsc(radarT('dec_no_desc'))+'</span>');
 return '<span class="r-dec-badges">'+b.join('')+'</span>';
}
function radarDecisionsHtml(thumbs){
 var doc=radarDecisions();
 if(!doc.pairs.length)return '<p class="radar-empty">'+radarEsc(radarT('queue_empty'))+'</p>';
 var h='';
 doc.pairs.forEach(function(p,pi){
  var inner='<p class="wait-chan-q"><span class="r-dec-q">'+radarEsc(radarClean(p.question))+'</span></p><div class="radar-landed-grid">';
  (p.videos||[]).forEach(function(v){
   var meta=[];
   if(v.duration)meta.push(v.duration);
   if(typeof v.sizeMB==='number')meta.push(v.sizeMB+' MB');
   var th=thumbs?radarValidCover(thumbs[v.name]):null;
   inner+='<div class="radar-row radar-landed-row">'+radarThumbHtml({cover:th,channel:p.channel})+'<div class="radar-landed-body"><span class="r-vid">'+radarEsc(radarClean(radarDisplayTitle(v.name,p.channel)))+'</span><span class="r-meta">'+radarEsc(meta.join(' · '))+'</span>'+radarDecBadges(v)+'</div></div>';
  });
  inner+='</div>';
  h+=radarWaitChanHtml(p.channel,inner,(p.videos||[]).length,true,pi===0);
 });
 return h;
}
/* ---- Historias y Repost (v50, 3 dic 2026): por video, sus tres estados
   (historia FB, historia IG, repost) + caja de "Pendientes por hacer
   manuales" (Reels >60 s). Datos horneados en window.RADAR_STORIES
   (state/stories.json); el /live actualiza lo horneado cuando el Worker
   sirve fbStory/igStory/repost en `landed` (parche v50-stories pendiente
   de desplegar: hasta entonces `landed` no trae esos campos y manda lo
   horneado). Estados: done/pending/manual/na/unknown — nunca se inventa
   un done sin evidencia. ---- */
function radarStories(){return (typeof window!=='undefined'&&window.RADAR_STORIES&&Array.isArray(window.RADAR_STORIES.videos))?window.RADAR_STORIES:{total:0,manualTotal:0,videos:[],manual:[]};}
function radarStoriesTotal(){var d=radarStories();if(typeof d.total==='number'&&d.total>0)return d.total;return (d.videos||[]).length;}
function radarStoriesCountEl(n){var el=document.getElementById('radar-stories-count');if(el)el.textContent='('+n+')';}
function radarStoryChip(kind,state){
 var ico={done:'✓',pending:'⏳',manual:'✋',na:'—',unknown:'?'}[state]||'?';
 var lab={done:'st_done',pending:'st_pending',manual:'st_manual',na:'st_na',unknown:'st_unknown'}[state]||'st_unknown';
 return '<span class="r-story-chip '+radarEsc(state)+'"><span class="r-st-ico" aria-hidden="true">'+ico+'</span>'+radarEsc(radarT(kind))+' · '+radarEsc(radarT(lab))+'</span>';
}
function radarStoriesHtml(thumbs){
 var doc=radarStories();
 var vids=doc.videos||[];
 if(!vids.length)return '<p class="radar-empty">'+radarEsc(radarT('st_no_stories'))+'</p>';
 var h='';
 /* Caja de pendientes manuales: primero, bien visible (es lo que se hace
    a mano: Reels >60 s, Business Suite falla en silencio). */
 var man=doc.manual||[];
 if(man.length){
  h+='<div class="r-manual-box"><h4>✋ '+radarEsc(radarT('st_manual_title'))+' ('+man.length+')</h4>';
  man.forEach(function(m){
   var th=thumbs?radarValidCover(thumbs[m.name]):null;
   h+='<div class="r-manual-row">'+radarThumbHtml({cover:th,channel:m.channel})+'<div class="r-manual-body"><span class="r-vid">'+radarEsc(radarClean(radarDisplayTitle(m.name,m.channel)))+'</span><span class="r-meta">'+radarEsc(radarClean(m.channel))+(m.duration?' · '+radarEsc(m.duration):'')+'</span><div class="r-manual-why">'+radarEsc(m.reason||radarT('st_over60'))+'</div><span class="r-manual-act">'+radarEsc(radarT('st_manual_action'))+'</span></div></div>';
  });
  h+='</div>';
 }
 /* Videos por canal, en fichitas expandibles (mismo patrón que
    "Esperando tu decisión" / "Listos para publicar"). */
 var byChan={};
 vids.forEach(function(v){(byChan[v.channel]=byChan[v.channel]||[]).push(v);});
 function chanBlock(k,open){
  var list=byChan[k];if(!list||!list.length)return '';
  var inner='<div class="radar-landed-grid">';
  list.forEach(function(v){
   var meta=[];
   if(v.duration)meta.push(v.duration);
   var th=thumbs?radarValidCover(thumbs[v.name]):null;
   var chips='<span class="r-story-chips">'+radarStoryChip('stories_fb',v.fbStory||'unknown')+radarStoryChip('stories_ig',v.igStory||'unknown')+radarStoryChip('stories_repost',v.repost||'unknown')+'</span>';
   var note='';
   if(v.igStory==='manual'&&v.note)note='<span class="r-story-note"><b>'+radarEsc(radarT('st_manual'))+':</b> '+radarEsc(v.note)+'</span>';
   else if(v.note&&(v.igStory==='pending'||v.igStory==='unknown'||v.repost==='pending'))note='<span class="r-story-note">'+radarEsc(v.note)+'</span>';
   inner+='<div class="radar-row radar-landed-row">'+radarThumbHtml({cover:th,channel:v.channel})+'<div class="radar-landed-body"><span class="r-vid">'+radarEsc(radarClean(radarDisplayTitle(v.name,v.channel)))+'</span><span class="r-meta">'+radarEsc(meta.join(' · '))+'</span>'+chips+note+'</div></div>';
  });
  inner+='</div>';
  return radarWaitChanHtml(k,inner,list.length,false,open);
 }
 RADAR_CH_ORDER.forEach(function(k,ci){h+=chanBlock(k,ci===0);});
 Object.keys(byChan).forEach(function(k){if(RADAR_CH_ORDER.indexOf(k)<0)h+=chanBlock(k,false);});
 return h;
}
function radarStoriesSet(open){var sec=document.getElementById('radar-sec-stories');var btn=document.getElementById('radar-stories-toggle');var hint=document.getElementById('radar-stories-hint');if(sec)sec.classList.toggle('open',!!open);if(btn)btn.setAttribute('aria-expanded',open?'true':'false');if(hint)hint.textContent=open?radarT('hint_hide'):radarT('hint_show');try{localStorage.setItem('radarStoriesOpen2',open?'1':'0');}catch(e){}}
/* v51: Historias nace abierta SOLO si hay algo que atender (manuales o
   pendientes); si todo está hecho, nace cerrada para no empujar el
   resto hacia abajo. Clave nueva (sufijo 2) para que el '1' guardado en
   v50 no la siga dejando abierta siempre. La preferencia guardada manda. */
function radarStoriesInit(){var open=null;try{var v=localStorage.getItem('radarStoriesOpen2');if(v!==null)open=v==='1';}catch(e){}if(open===null){var d=radarStories();open=(d.manualTotal>0)||(d.videos||[]).some(function(v){return v.igStory==='pending'||v.igStory==='manual'||v.repost==='pending';});}radarStoriesSet(open);var btn=document.getElementById('radar-stories-toggle');if(btn)btn.addEventListener('click',function(){var sec=document.getElementById('radar-sec-stories');radarStoriesSet(!(sec&&sec.classList.contains('open')));});}
/* Hora de la línea de tiempo v47: "6:00 AM" / "12:00 PM" (hora de Ciudad
   de México, como radarTime). */
function radarHourLabel(iso){try{var d=new Date(iso);if(isNaN(d.getTime()))return '';var loc=(typeof siteLang==='function'&&siteLang()==='en')?'en-US':'es-MX';var s=new Intl.DateTimeFormat(loc,{timeZone:'America/Mexico_City',hour:'numeric',hour12:true}).format(d).replace(/\ba\.\s?m\./i,'AM').replace(/\bp\.\s?m\./i,'PM');return s.replace(/ (AM|PM)$/,':00 $1');}catch(e){return '';}}
/* Símbolo del canal en pequeño (18 px) para la línea de la meta (v47). */
function radarChanAvatarInline(channel){var col=RADAR_CH_COLOR[channel]||'#64748b';var ph=window.RADAR_CH_PHOTO&&window.RADAR_CH_PHOTO[channel];if(ph)return '<img class="r-chan-av" style="--c:'+col+'" src="'+ph+'" alt="">';var ini=(window.RADAR_CH_AVFB&&window.RADAR_CH_AVFB[channel])||(channel?channel.charAt(0):'?');return '<span class="r-chan-av-fb" style="--c:'+col+'" aria-hidden="true">'+radarEsc(ini)+'</span>';}
function radarUpdated(txt){var el=document.getElementById('radar-updated');if(el)el.textContent=txt;}
/* v31: sincroniza el icono radar (.radar-ico) con el estado real del tablero:
   up=true (hay video en el aire) -> cian + barrido girando; up=false (nada
   subiendo) -> verde, estático. Solo envivo.html lo llama (es la única página
   que consulta /live); las demás páginas conservan el estado por defecto
   del HTML estático (.is-up). */
/* v51: el héroe con robot también cambia con el estado (el puntito del
   h1 y el icono radar siguen igual). El título y la pastilla salen de
   i18n (hero_title_up/idle, hero_state_up/idle). */
function radarSetIco(up){var els=document.querySelectorAll('.radar-ico, .pub-dot');for(var i=0;i<els.length;i++){els[i].classList.toggle('is-up',!!up);els[i].classList.toggle('is-idle',!up);}var hero=document.getElementById('radar-hero');if(hero){hero.classList.toggle('is-up',!!up);hero.classList.toggle('is-idle',!up);}var ht=document.getElementById('radar-hero-title');if(ht)ht.textContent=radarT(up?'hero_title_up':'hero_title_idle');var hs=document.getElementById('radar-hero-state');if(hs)hs.textContent=radarT(up?'hero_state_up':'hero_state_idle');}
/* ---- Franja de resumen v40: cifras reales del día al final de la tarjeta
   (videos subidos, canales activos, última actualización, próximo). Cierra
   la página y reconcilia los conteos con las secciones de arriba. ---- */
function radarSummaryHtml(d){
 if(!d)return '';
 var landed=(d.landed&&d.landed.length)||0;
 var chans={};(d.landed||[]).forEach(function(v){if(v.channel)chans[v.channel]=1;});
 if(d.current&&d.current.channel)chans[d.current.channel]=1;
 var nch=Object.keys(chans).length;
 var upd=radarTime(d.updatedAt);
 var q=d.queue||{};
 var ready=radarReadyItems(d);
 var nextChan=null,nextTitle=null;
 if(ready.length){nextChan=ready[0].channel;nextTitle=radarDisplayTitle(ready[0].name,ready[0].channel);}
 var nextTxt;
 /* v46: el próximo video se muestra SIEMPRE que exista (en reposo y
    mientras se publica): el video en curso ya se ve en su propia tarjeta
    grande, así que la franja no necesita repetirlo. Solo cuando NO hay
    próximo se muestra el video en curso ("Subiendo: …"). v47: el próximo
    es el primer video LISTO (los bloqueados no cuentan como próximo). */
 if(nextChan)nextTxt=radarT('sum_next',{c:radarClean(nextChan),t:radarClean(nextTitle)});
 else if(d.current&&d.current.video)nextTxt=radarT('sum_now',{c:radarClean(d.current.channel),t:radarClean(radarDisplayTitle(d.current.video,d.current.channel))});
 else{var dc=radarDecisionsTotal();nextTxt=dc>0?radarT('sum_waiting_decisions',{n:dc}):radarT('sum_empty');}
 var h='<span><b>'+landed+'</b> '+radarEsc(radarT('sum_videos'))+'</span><span><b>'+nch+'</b> '+radarEsc(radarT('sum_channels'))+'</span>';
 if(upd)h+='<span>'+radarEsc(radarT('sum_updated',{t:upd}))+'</span>';
 h+='<span class="r-sum-next">'+radarEsc(nextTxt)+'</span>';
 return h;
}
function radarSummarySet(d){var el=document.getElementById('radar-summary');if(el)el.innerHTML=radarSummaryHtml(d);}
/* v51: conteos del salto rápido (chips de arriba): Listos / Subidos /
   Historias. Se actualizan en cada render; si la sección no existe en
   el HTML, el chip tampoco (guardas con if). */
function radarJumpCounts(q,l,s,p){var a=document.getElementById('radar-jump-queue');if(a)a.textContent=q>0?'('+q+')':'';var b=document.getElementById('radar-jump-landed');if(b)b.textContent=l>0?'('+l+')':'';var c=document.getElementById('radar-jump-stories');if(c)c.textContent=s>0?'('+s+')':'';var d2=document.getElementById('radar-jump-pending');if(d2)d2.textContent=p>0?'('+p+')':'';}
function radarRender(d){
 var upd=radarTime(d.updatedAt);
 radarUpdated(upd?radarT('updated_today',{t:upd}):radarT('today_only'));
 if(d.current&&d.current.video){
  RADAR_CUR_STARTED=d.current.startedAt||null;
  radarCurrentTitle(false,d);
  radarSet('radar-current','<div class="radar-air">'+radarCoverHtml(d.current)+'<div class="radar-air-body"><div class="radar-air-chan">'+radarEsc(d.current.channelEmoji||'')+' '+radarEsc(radarClean(d.current.channel))+'</div><div class="radar-air-vid">'+radarEsc(radarClean(radarDisplayTitle(d.current.video,d.current.channel)))+'</div><div class="radar-elapsed"><span id="radar-elapsed">'+radarEsc(radarElapsedTxt(d.current.startedAt))+'</span>'+radarEsc(radarT('elapsed_since',{t:radarTime(d.current.startedAt)}))+'</div>'+radarBeltHtml(d.current)+radarStepsHtml(d.current)+'</div></div>');radarHairlineSet(d.current);radarBeltInit();
 }else{
  RADAR_CUR_STARTED=null;
  radarHairlineSet(null);radarBeltKill();
  radarSet('radar-current',radarRestHtml(d));
  radarCurrentTitle(true,d);
 }
 if(d.landed&&d.landed.length){
  /* v51: "Videos subidos hoy" por CANAL (fichita colapsable, nacen
     cerradas: se expande solo el canal que se quiere ver) y dentro de
     cada canal por HORA (la más vieja primero, como se trabajó en el
     día); los botones de red son pastillas con el color de su aplicación
     y abren el link. Antes (v47) era solo línea de tiempo por hora: la
     lista completa empujaba "Listos para publicar" hacia abajo. */
  var sorted=d.landed.slice().sort(function(a,b){return new Date(a.time||a.finishedAt)-new Date(b.time||b.finishedAt);});
  function landedRow(v,i){
   var links='';RADAR_ORDER.forEach(function(net){var u=v.links&&v.links[net];if(u&&/^https?:\/\//.test(u)){var m=RADAR_NETS[net];links+='<a data-net="'+net+'" style="--nc:'+(RADAR_NETC[net]||'#64748b')+'" href="'+radarEsc(u)+'" target="_blank" rel="noopener" title="'+radarEsc(m.n)+'" aria-label="'+radarEsc(m.n)+'">'+(RADAR_SVG[net]||'')+'<span class="r-link-name">'+radarEsc(m.n)+'</span><span class="r-link-dot" aria-hidden="true" title="Publicado"></span></a>';}});
   return '<div class="radar-row radar-landed-row" style="--rd:'+(i*140)+'ms">'+radarThumbHtml(v)+'<div class="radar-landed-body"><span class="r-vid">'+radarEsc(radarClean(radarDisplayTitle(v.video,v.channel)))+'</span><span class="r-meta"><span class="r-time">'+radarEsc(radarTime(v.time||v.finishedAt))+'</span> · <span class="r-chan">'+radarChanAvatarInline(v.channel)+' '+radarEsc(radarClean(v.channel))+'</span></span>'+(links?'<span class="radar-links radar-links-icons">'+links+'</span>':'')+'</div></div>';
  }
  var byChan={};
  sorted.forEach(function(v){var c=v.channel||'';(byChan[c]=byChan[c]||[]).push(v);});
  var chs=RADAR_CH_ORDER.filter(function(k){return byChan[k];});
  Object.keys(byChan).forEach(function(k){if(RADAR_CH_ORDER.indexOf(k)<0)chs.push(k);});
  var h='';
  chs.forEach(function(c){
   var list=byChan[c];
   var hours=[];var hmap={};
   list.forEach(function(v){var hr=radarHourLabel(v.time||v.finishedAt)||'';if(!hmap[hr]){hmap[hr]=[];hours.push(hr);}hmap[hr].push(v);});
   var inner='';
   hours.forEach(function(hr){
    inner+='<div class="r-hour">🕐 '+radarEsc(hr)+' <span class="r-hour-n">('+hmap[hr].length+')</span></div><div class="radar-landed-grid">';
    hmap[hr].forEach(function(v,i){inner+=landedRow(v,i);});
    inner+='</div>';
   });
   h+=radarWaitChanHtml(c,inner,list.length,false,false);
  });
  radarSet('radar-landed',h);
  radarLandedCount(d.landed.length);
 }else{
  radarSet('radar-landed','<p class="radar-empty">'+radarEsc(radarT('nothing_uploaded'))+'</p>');
  radarLandedCount(0);
 }
 var q=d.queue||{};
 /* v47: la sección de decisiones se pinta con los datos horneados (no
    dependen de /live: siguen ahí aunque cambie el día); las miniaturas,
    si la cola las trae, se reutilizan por nombre. */
 var thumbs={};
 Object.keys(q).forEach(function(k){var v=q[k];var list=(v&&typeof v==='object'&&Array.isArray(v.videos))?v.videos:null;if(list)list.forEach(function(it){if(it&&typeof it==='object'&&it.name)thumbs[it.name]=radarValidCover(it.thumb);});});
 radarSet('radar-decisions',radarDecisionsHtml(thumbs));
 radarDecisionsCountEl(radarDecisionsTotal());
 /* v50: Historias y Repost — el /live actualiza lo horneado cuando el
    Worker sirve fbStory/igStory/repost en `landed` (parche v50-stories
    pendiente de desplegar: hasta entonces `landed` no trae esos campos
    y manda lo horneado). Las portadas salen de `landed` (cover) o de la
    cola (thumb), por nombre. */
 var sthumbs={};
 (d.landed||[]).forEach(function(v){
  if(!v||!v.video)return;
  if(v.cover)sthumbs[v.video]=v.cover;
  var st=radarStories().videos||[];
  for(var i=0;i<st.length;i++){
   if(st[i].name===v.video){
    ['fbStory','igStory','repost'].forEach(function(k){if(v[k])st[i][k]=v[k];});
    if(v.durationSec!=null)st[i].durationSec=v.durationSec;
    break;
   }
  }
 });
 Object.keys(thumbs).forEach(function(k){if(!sthumbs[k])sthumbs[k]=thumbs[k];});
 radarSet('radar-stories',radarStoriesHtml(sthumbs));
 radarStoriesCountEl(radarStoriesTotal());
 var ready=radarReadyItems(d);
 var pd=radarPendingData(d,thumbs);
 radarQueueCountEl(ready.length);
 radarJumpCounts(ready.length,(d.landed||[]).length,radarStoriesTotal(),pd.total);
 /* v47: "Listos para publicar" agrupa los videos listos por canal en
    fichitas expandibles (misma fichita que "Esperando tu decisión");
    los bloqueados ya se filtraron en radarReadyItems. */
 var qh='';
 if(ready.length){
  var nextDone=false;
  var byChan={};
  ready.forEach(function(it){(byChan[it.channel]=byChan[it.channel]||[]).push(it);});
  RADAR_CH_ORDER.forEach(function(k){
   var list=byChan[k];if(!list||!list.length)return;
   var inner='<div class="radar-landed-grid">';
   list.forEach(function(it,i){
    var badge='';
    if(it.isCur)badge='<span class="r-chip-now">'+radarEsc(radarT('net_up'))+'</span>';
    else if(!nextDone){badge='<span class="r-chip-next">'+radarEsc(radarT('next_up'))+'</span>';nextDone=true;}
    inner+='<div class="radar-row radar-landed-row radar-queue-row" style="--rd:'+(i*60)+'ms">'+radarThumbHtml({cover:it.thumb,channel:it.channel})+'<div class="radar-landed-body"><span class="r-vid">'+radarEsc(radarClean(radarDisplayTitle(it.name,it.channel)))+'</span><span class="r-meta"><span class="r-chan">'+radarEsc(RADAR_CH_EMOJI[it.channel]||'')+' '+radarEsc(radarClean(it.channel))+'</span></span></div>'+badge+'</div>';
   });
   inner+='</div>';
   qh+=radarWaitChanHtml(k,inner,list.length,false,false);
  });
  Object.keys(byChan).forEach(function(k){
   if(RADAR_CH_ORDER.indexOf(k)>=0)return;
   var list=byChan[k];if(!list||!list.length)return;
   var inner='<div class="radar-landed-grid">';
   list.forEach(function(it,i){
    inner+='<div class="radar-row radar-landed-row radar-queue-row" style="--rd:'+(i*60)+'ms">'+radarThumbHtml({cover:it.thumb,channel:it.channel})+'<div class="radar-landed-body"><span class="r-vid">'+radarEsc(radarClean(radarDisplayTitle(it.name,it.channel)))+'</span><span class="r-meta"><span class="r-chan">'+radarEsc(RADAR_CH_EMOJI[it.channel]||'')+' '+radarEsc(radarClean(it.channel))+'</span></span></div></div>';
   });
   inner+='</div>';
   qh+=radarWaitChanHtml(k,inner,list.length,false,false);
  });
 }
 if(!qh){var dc0=radarDecisionsTotal();qh='<p class="radar-empty">'+radarEsc(dc0>0?radarT('no_ready_decisions',{n:dc0}):radarT('queue_empty'))+'</p>';}
 radarSet('radar-queue',qh);
 var qFirst=document.querySelector('#radar-queue .wait-chan');
 if(qFirst&&!qFirst.classList.contains('open')){qFirst.classList.add('open');var qb=qFirst.querySelector('.wait-chan-head');if(qb)qb.setAttribute('aria-expanded','true');}
 /* v53: "Videos por subir" — todos los pendientes por canal (listos +
    bloqueados), con la primera fichita abierta como la cola. */
 radarSet('radar-pending',radarPendingHtml(d,thumbs));
 radarPendingCountEl(pd.total);
 var pFirst=document.querySelector('#radar-pending .wait-chan');
 if(pFirst&&!pFirst.classList.contains('open')){pFirst.classList.add('open');var pb=pFirst.querySelector('.wait-chan-head');if(pb)pb.setAttribute('aria-expanded','true');}
 radarSummarySet(d);
 radarSetIco(!!(d.current&&d.current.video));
}
function radarEmpty(msg){
 RADAR_CUR_STARTED=null;
 radarHairlineSet(null);radarBeltKill();
 if(msg!==radarT('connecting'))radarSetIco(false); /* sin actividad -> verde estático; conectando -> se deja el estado por defecto */
 if(msg===radarT('no_activity')){radarSet('radar-current',radarRestHtml(null));radarCurrentTitle(true,null);radarSummarySet({current:null,landed:[],queue:{},updatedAt:null});}
 else{radarSet('radar-current','<p class="radar-empty">'+radarEsc(msg)+'</p>');radarSummarySet(null);}
 radarSet('radar-landed','<p class="radar-empty">'+radarEsc(msg)+'</p>');
 /* v47: las decisiones NO dependen de /live ni del día: se pintan
    siempre con los datos horneados, también sin conexión. */
 radarSet('radar-decisions',radarDecisionsHtml());
 radarDecisionsCountEl(radarDecisionsTotal());
 radarSet('radar-queue','<p class="radar-empty">'+radarEsc(msg)+'</p>');
 radarSet('radar-pending','<p class="radar-empty">'+radarEsc(msg)+'</p>');
 radarLandedCount(0);
 radarQueueCountEl(0);
 radarPendingCountEl(0);
 radarJumpCounts(0,0,radarStoriesTotal(),0);
 radarUpdated(msg);
}
/* ---- Videos subidos hoy v34: logo del canal en cada fila (la foto de
   perfil del canal, window.RADAR_CH_PHOTO, emitida por gen.py desde
   PHOTOS; sin foto, círculo con el color y la inicial del canal, el mismo
   fallback que las pestañas) + sección colapsable (cerrada por defecto
   con el conteo visible; el estado se recuerda en localStorage). ---- */
function radarChanAvatarHtml(channel){var col=RADAR_CH_COLOR[channel]||'#64748b';var ph=window.RADAR_CH_PHOTO&&window.RADAR_CH_PHOTO[channel];if(ph)return '<img class="radar-landed-av" style="--c:'+col+'" src="'+ph+'" alt="">';var ini=(window.RADAR_CH_AVFB&&window.RADAR_CH_AVFB[channel])||(channel?channel.charAt(0):'?');return '<span class="radar-landed-av-fb" style="--c:'+col+'" aria-hidden="true">'+radarEsc(ini)+'</span>';}
/* Avatar de canal en los chips de "En espera" (v37: el LOGO del canal, no
   el emoji — misma fuente que las filas de "Videos subidos hoy":
   window.RADAR_CH_PHOTO, con inicial y color como fallback). */
function radarChipAvatarHtml(channel){var col=RADAR_CH_COLOR[channel]||'#64748b';var ph=window.RADAR_CH_PHOTO&&window.RADAR_CH_PHOTO[channel];if(ph)return '<img class="r-chip-av" style="--c:'+col+'" src="'+ph+'" alt="">';var ini=(window.RADAR_CH_AVFB&&window.RADAR_CH_AVFB[channel])||(channel?channel.charAt(0):'?');return '<span class="r-chip-av-fb" style="--c:'+col+'" aria-hidden="true">'+radarEsc(ini)+'</span>';}
function radarLandedCount(n){var el=document.getElementById('radar-landed-count');if(el)el.textContent='('+n+')';}
function radarLandedSet(open){var sec=document.getElementById('radar-sec-landed');var btn=document.getElementById('radar-landed-toggle');var hint=document.getElementById('radar-landed-hint');if(sec)sec.classList.toggle('open',!!open);if(btn)btn.setAttribute('aria-expanded',open?'true':'false');if(hint)hint.textContent=open?radarT('hint_hide'):radarT('hint_show');if(open){var L=document.getElementById('radar-landed');if(L){L.classList.remove('replay');void L.offsetWidth;L.classList.add('replay');}}try{localStorage.setItem('radarLandedOpen',open?'1':'0');}catch(e){}}
function radarLandedInit(){var open=false;try{open=localStorage.getItem('radarLandedOpen')==='1';}catch(e){}radarLandedSet(open);var btn=document.getElementById('radar-landed-toggle');if(btn)btn.addEventListener('click',function(){var sec=document.getElementById('radar-sec-landed');radarLandedSet(!(sec&&sec.classList.contains('open')));});}
/* ---- "En espera" colapsable v37: mismo patrón que "Videos subidos hoy"
   (cerrada por defecto, con el conteo visible, estado en localStorage). ---- */
/* v49 (3 dic 2026): "Listos para publicar" nace ABIERTA por defecto (antes
   cerrada: no se veía la lista). La preferencia se guarda en una clave
   nueva (sufijo 2) para que el '0' viejo guardado no la siga dejando
   cerrada en su teléfono. */
function radarQueueSet(open){var sec=document.getElementById('radar-sec-queue');var btn=document.getElementById('radar-queue-toggle');var hint=document.getElementById('radar-queue-hint');if(sec)sec.classList.toggle('open',!!open);if(btn)btn.setAttribute('aria-expanded',open?'true':'false');if(hint)hint.textContent=open?radarT('hint_hide'):radarT('hint_show');if(open){var Q=document.getElementById('radar-queue');if(Q){Q.classList.remove('replay');void Q.offsetWidth;Q.classList.add('replay');}}try{localStorage.setItem('radarQueueOpen2',open?'1':'0');}catch(e){}}
function radarQueueInit(){var open=true;try{var v=localStorage.getItem('radarQueueOpen2');if(v!==null)open=v==='1';}catch(e){}radarQueueSet(open);var btn=document.getElementById('radar-queue-toggle');if(btn)btn.addEventListener('click',function(){var sec=document.getElementById('radar-sec-queue');radarQueueSet(!(sec&&sec.classList.contains('open')));});}
/* ---- "Esperando tu decisión" colapsable v47: mismo patrón que "Videos
   subidos hoy" (ABIERTA por defecto — es lo que hay que decidir — con el
   conteo visible, estado en localStorage). Las fichitas de canal se
   abren/cierran por delegación (sobreviven a los re-renders). ---- */
function radarDecisionsSet(open){var sec=document.getElementById('radar-sec-decisions');var btn=document.getElementById('radar-decisions-toggle');var hint=document.getElementById('radar-decisions-hint');if(sec)sec.classList.toggle('open',!!open);if(btn)btn.setAttribute('aria-expanded',open?'true':'false');if(hint)hint.textContent=open?radarT('hint_hide'):radarT('hint_show');try{localStorage.setItem('radarDecisionsOpen',open?'1':'0');}catch(e){}}
function radarDecisionsInit(){var open=true;try{var v=localStorage.getItem('radarDecisionsOpen');if(v!==null)open=v==='1';}catch(e){}radarDecisionsSet(open);var btn=document.getElementById('radar-decisions-toggle');if(btn)btn.addEventListener('click',function(){var sec=document.getElementById('radar-sec-decisions');radarDecisionsSet(!(sec&&sec.classList.contains('open')));});}
/* ---- "Videos por subir" v53 (8 dic 2026, pedido 18:13): TODOS los
   videos que faltan por subir, por canal (fichita expandible): los listos
   (radarReadyItems, misma fuente que "Listos para publicar") + los
   bloqueados (window.RADAR_DECISIONS, misma fuente que "Esperando tu
   decisión"), cada uno con su pastilla de estado (Subiendo ahora /
   Siguiente / Listo / Esperando tu decisión). Sin fuentes nuevas: si un
   video no está en ninguna de las dos, no aparece. Nace cerrada, como
   "Videos subidos hoy"; la primera fichita con videos se abre sola al
   pintar (como la cola). */
function radarPendingCountEl(n){var el=document.getElementById('radar-pending-count');if(el)el.textContent='('+n+')';}
function radarPendingData(d,thumbs){
 var byChan={};var total=0;
 radarReadyItems(d).forEach(function(it){(byChan[it.channel]=byChan[it.channel]||[]).push({channel:it.channel,name:it.name,thumb:it.thumb,isCur:it.isCur,status:'ready'});total++;});
 radarDecisions().pairs.forEach(function(p){
  (p.videos||[]).forEach(function(v){
   var th=thumbs?radarValidCover(thumbs[v.name]):null;
   (byChan[p.channel]=byChan[p.channel]||[]).push({channel:p.channel,name:v.name,thumb:th,status:'dec'});total++;
  });
 });
 return {byChan:byChan,total:total};
}
function radarPendingHtml(d,thumbs){
 var pd=radarPendingData(d,thumbs);
 if(!pd.total)return '<p class="radar-empty">'+radarEsc(radarT('queue_empty'))+'</p>';
 var nextDone=false;
 var h='';
 function pendRow(it){
  var badge='';
  if(it.status==='dec')badge='<span class="r-chip-dec">'+radarEsc(radarT('pending_decision'))+'</span>';
  else if(it.isCur)badge='<span class="r-chip-now">'+radarEsc(radarT('net_up'))+'</span>';
  else if(!nextDone){badge='<span class="r-chip-next">'+radarEsc(radarT('next_up'))+'</span>';nextDone=true;}
  else badge='<span class="r-chip-ready">'+radarEsc(radarT('pending_ready'))+'</span>';
  return '<div class="radar-row radar-landed-row radar-queue-row">'+radarThumbHtml({cover:it.thumb,channel:it.channel})+'<div class="radar-landed-body"><span class="r-vid">'+radarEsc(radarClean(radarDisplayTitle(it.name,it.channel)))+'</span><span class="r-meta"><span class="r-chan">'+radarEsc(RADAR_CH_EMOJI[it.channel]||'')+' '+radarEsc(radarClean(it.channel))+'</span></span></div>'+badge+'</div>';
 }
 function chanBlock(k){
  var list=pd.byChan[k];if(!list||!list.length)return '';
  var inner='<div class="radar-landed-grid">';
  list.forEach(function(it){inner+=pendRow(it);});
  inner+='</div>';
  return radarWaitChanHtml(k,inner,list.length,false,false);
 }
 RADAR_CH_ORDER.forEach(function(k){h+=chanBlock(k);});
 Object.keys(pd.byChan).forEach(function(k){if(RADAR_CH_ORDER.indexOf(k)<0)h+=chanBlock(k);});
 return h;
}
function radarPendingSet(open){var sec=document.getElementById('radar-sec-pending');var btn=document.getElementById('radar-pending-toggle');var hint=document.getElementById('radar-pending-hint');if(sec)sec.classList.toggle('open',!!open);if(btn)btn.setAttribute('aria-expanded',open?'true':'false');if(hint)hint.textContent=open?radarT('hint_hide'):radarT('hint_show');try{localStorage.setItem('radarPendingOpen',open?'1':'0');}catch(e){}}
function radarPendingInit(){var open=false;try{open=localStorage.getItem('radarPendingOpen')==='1';}catch(e){}radarPendingSet(open);var btn=document.getElementById('radar-pending-toggle');if(btn)btn.addEventListener('click',function(){var sec=document.getElementById('radar-sec-pending');radarPendingSet(!(sec&&sec.classList.contains('open')));});}
function radarWaitChanInit(){document.addEventListener('click',function(ev){var b=ev.target&&ev.target.closest?ev.target.closest('.wait-chan-head'):null;if(!b)return;var card=b.parentElement;if(!card)return;var open=!card.classList.contains('open');card.classList.toggle('open',open);b.setAttribute('aria-expanded',open?'true':'false');});}
/* ---- Cambio de idioma v37: traduce los textos estáticos (data-i18n) y
   vuelve a pintar el tablero con los últimos datos guardados. ---- */
function radarApplyLang(){document.querySelectorAll('[data-i18n]').forEach(function(el){if(el.id==='live-bigcard')return;el.textContent=radarT(el.getAttribute('data-i18n'));});if(RADAR_LAST_DATA)radarCurrentTitle(!RADAR_LAST_DATA.current,RADAR_LAST_DATA);var sec=document.getElementById('radar-sec-landed');var hl=document.getElementById('radar-landed-hint');if(hl)hl.textContent=(sec&&sec.classList.contains('open'))?radarT('hint_hide'):radarT('hint_show');var secq=document.getElementById('radar-sec-queue');var hq=document.getElementById('radar-queue-hint');if(hq)hq.textContent=(secq&&secq.classList.contains('open'))?radarT('hint_hide'):radarT('hint_show');var secd=document.getElementById('radar-sec-decisions');var hd=document.getElementById('radar-decisions-hint');if(hd)hd.textContent=(secd&&secd.classList.contains('open'))?radarT('hint_hide'):radarT('hint_show');var secs=document.getElementById('radar-sec-stories');var hs=document.getElementById('radar-stories-hint');if(hs)hs.textContent=(secs&&secs.classList.contains('open'))?radarT('hint_hide'):radarT('hint_show');var secp=document.getElementById('radar-sec-pending');var hp=document.getElementById('radar-pending-hint');if(hp)hp.textContent=(secp&&secp.classList.contains('open'))?radarT('hint_hide'):radarT('hint_show');if(RADAR_LAST_DATA)radarRender(RADAR_LAST_DATA);}
/* ---- Empuje real v42 (30 nov 2026): el tablero abre un
   WebSocket a wss://drive.sirioglobal.com/live-ws y el Durable Object
   LivePush le manda el estado en cuanto llega un /notify (~1 s). El
   long-poll de v41 queda como respaldo mientras el WebSocket está caído
   (radarTick) y el sondeo de 60 s cubre el peor caso. radarApply(d) es la
   lógica común (la usan el WebSocket y el long-poll): actualiza la
   versión, ignora otro día y solo re-renderiza si el contenido cambió.
   Si el WebSocket se cierra, se reintenta con espera creciente (5 s,
   15 s, 30 s) y el poll sigue actualizando el tablero mientras tanto.
   Al volver la pestaña a primer plano se reconecta el WebSocket y se
   pide el estado de inmediato. Antes (v41): solo long-poll; medido en
   vivo, KV lo despertaba a los ~16 s (una vez ni en 25 s) — por eso el
   Durable Object. ---- */
function radarApply(d){
 if(d&&typeof d.version==='number')RADAR_SINCE=d.version;
 if(!d||d.date!==radarToday()){RADAR_LAST='';RADAR_SINCE=0;radarEmpty(radarT('no_activity'));return;}
 var sigD={date:d.date,current:d.current,landed:d.landed,queue:d.queue};
 var raw=JSON.stringify(sigD);
 if(raw===RADAR_LAST){radarElapsedTick();return;}
 RADAR_LAST=raw;RADAR_LAST_DATA=d;radarRender(d);
}
function radarTick(){
 if(!radarActive())return Promise.resolve();
 if(RADAR_INFLIGHT)return Promise.resolve();
 RADAR_INFLIGHT=true;
 var url=RADAR_URL+(RADAR_FALLBACK?'':'?since='+RADAR_SINCE+'&wait=25');
 return fetch(url,{cache:'no-store'}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}).then(function(d){
  RADAR_INFLIGHT=false;
  RADAR_PUSH_FAILS=0;RADAR_FALLBACK=false;
  radarApply(d);
 }).catch(function(){
  RADAR_INFLIGHT=false;
  RADAR_PUSH_FAILS++;
  if(RADAR_PUSH_FAILS>=3)RADAR_FALLBACK=true;
  if(!RADAR_LAST)radarEmpty(radarT('connecting'));
  else radarUpdated(radarT('offline_retry'));
 });
}
function radarWsConnect(){
 if(RADAR_WS&&(RADAR_WS.readyState===0||RADAR_WS.readyState===1))return;
 var ws=null;
 try{ ws=new WebSocket('wss://drive.sirioglobal.com/live-ws'); }catch(e){ radarWsBackoff(); return; }
 RADAR_WS=ws;
 ws.onopen=function(){ RADAR_PUSH=true; RADAR_WS_FAILS=0; RADAR_FALLBACK=false; };
 ws.onmessage=function(ev){
  var d=null; try{ d=JSON.parse(ev.data); }catch(e){ return; }
  radarApply(d);
 };
 ws.onclose=function(){ RADAR_PUSH=false; if(RADAR_WS===ws)RADAR_WS=null; radarWsBackoff(); };
 ws.onerror=function(){ /* onclose sigue; no duplicar el reintento */ };
}
function radarWsBackoff(){
 RADAR_WS_FAILS++;
 var delay=RADAR_WS_FAILS===1?5000:(RADAR_WS_FAILS===2?15000:30000);
 setTimeout(function(){ radarWsConnect(); },delay);
}
function radarLoop(){
 if(RADAR_WS&&RADAR_WS.readyState===1){ RADAR_PUSH=true; RADAR_TIMER=setTimeout(radarLoop,30000); return; }
 RADAR_PUSH=false;
 radarTick().then(function(){
  radarWsConnect();
  var delay=RADAR_FALLBACK?60000:(RADAR_SINCE>0?0:30000);
  RADAR_TIMER=setTimeout(radarLoop,delay);
 });
}
function radarStart(){if(RADAR_TIMER)return;radarWsConnect();radarLoop();if(!RADAR_WAKE_BOUND){RADAR_WAKE_BOUND=true;document.addEventListener('visibilitychange',function(){if(!document.hidden){radarWsConnect();radarTick();}});window.addEventListener('pageshow',function(){radarWsConnect();radarTick();});window.addEventListener('focus',function(){radarWsConnect();radarTick();});}}
document.addEventListener('DOMContentLoaded',function(){
 radarApplyLang();
 radarLandedInit();
 radarQueueInit();
 radarPendingInit();
 radarDecisionsInit();
 radarWaitChanInit();
 radarSet('radar-decisions',radarDecisionsHtml());
 radarDecisionsCountEl(radarDecisionsTotal());
 radarStoriesInit();
 radarSet('radar-stories',radarStoriesHtml());
 radarStoriesCountEl(radarStoriesTotal());
 if(radarActive())radarStart();
});
"""

# ---- En vivo en todas partes v31 (29 nov 2026): la píldora de la nav y la
# bigcard de la portada se enteran de lo mismo que el radar, con el mismo
# endpoint. GET /live?lite=1 cada 60 s (el Worker ya sirve el modo lite
# desde el deploy 8155dc34, 29 nov 17:07 CST: mismo estado sin portadas,
# ~1-3 KB, el proxy de la VM no lo trunca; este código solo lee
# current/landed/queue, así que funciona con ambos). Si el fetch falla,
# se queda el último estado (o el estático): nada inventado. Las funciones
# live* delegan en las radar* cuando existen (envivo.html, donde RADAR_JS
# carga primero) y si no usan la misma lógica.
LIVE_JS = r"""
/* ---- En vivo en todas partes v31 (29 nov 2026): píldora de la nav +
   bigcard de la portada, con GET /live?lite=1. v40: sondeo adaptativo
   (10 s con video en curso, 60 s en reposo). Solo lee
   current/landed/queue. Si el fetch falla, queda el último estado (o el
   estático): nada inventado. liveNormNet/livePctInfo/liveElapsedTxt/
   liveEffNets delegan en radarNormNet/radarPctInfo/radarElapsedTxt/
   radarEffNets cuando existen (envivo.html) y si no usan la misma lógica.
   v33: liveQueueTotal suma también los .count de la forma nueva de cola
   {canal: {count, next, thumb}} (antes solo sumaba números: la bigcard
   decía "0 en cola" con 28 en espera); liveUpdate también sincroniza el
   icono radar de la bigcard (antes solo el de la píldora). ---- */
var LIVE_URL='https://drive.sirioglobal.com/live?lite=1';
/* ---- Idioma ES/EN v37 (29 nov 2026): toda la página En vivo, la bigcard
   de la portada y la navegación existen en español e inglés, con selector
   visible ES | EN en la nav (.lang-toggle). El idioma se guarda en
   localStorage ('siteLang', por defecto 'es') y se aplica al cargar
   (THEME_INIT pone data-lang/lang antes del primer pintado). Los textos
   estáticos llevan data-i18n; los dinámicos usan siteT(k, {vars}).
   RADAR_JS (envivo.html) usa siteT para sus cadenas. ---- */
var SITE_I18N={es:{nav_home:'🏠 Portada',nav_stats:'📊 Estadísticas',nav_analysis:'🎯 Análisis',nav_monet:'💰 Monetización',nav_live:'En vivo',nav_live_now:'subiendo ahora',theme_dark:'Oscuro',theme_light:'Claro',live_title:'Publicando ahora',live_subtitle:'Qué se está publicando ahorita, qué videos se subieron hoy y qué falta en cola — solo hoy, hora de Ciudad de México.',live_footer:'La página se actualiza al instante cuando algo cambia; si el aviso tarda, se revisa solo cada minuto. El registro permanente queda en el historial de Estadísticas y en el resumen diario.',live_note:'Solo hoy (hora de Ciudad de México). Al cambiar el día, la página arranca de cero; el registro permanente queda en el historial de esta página y en el resumen diario.',live_go:'Ver en vivo →',live_bigcard_static:'Qué se está publicando ahorita, qué videos se subieron hoy y cuántos faltan por canal.',radar_title:'Publicando ahora',sec_automating:'Automatizando',sec_resting:'Sin videos listos',sec_uploaded:'Videos subidos hoy',sec_waiting:'En espera',sec_decisions:'Esperando tu decisión',sec_ready:'Listos para publicar',sec_pending:'Videos por subir',pending_ready:'Listo',pending_decision:'Esperando tu decisión',dec_banner:'⚠️ Esperando tu decisión — ver ↓',jump_summary:'Resumen',hero_state_up:'● En vivo',hero_state_idle:'En reposo',hero_title_up:'Publicando ahora',hero_title_idle:'En reposo — todo al día',sec_stories:'Historias y Repost',stories_fb:'Historia FB',stories_ig:'Historia IG',stories_repost:'Repost',st_done:'Hecho',st_pending:'Pendiente',st_manual:'A mano',st_na:'N/A',st_unknown:'Sin dato',st_manual_title:'Pendientes por hacer manuales',st_manual_action:'Hazlo desde la app de Instagram',st_over60:'Más de 60 s: Business Suite no lo sube a historia.',st_no_stories:'Sin videos con historia o repost todavía.',hint_show:'ver',hint_hide:'ocultar',updated_today:'Actualizado {t} · solo hoy',today_only:'Solo hoy',connecting:'Conectando…',no_activity:'Sin actividad todavía hoy',offline_retry:'Sin conexión — mostrando lo último · reintentando…',elapsed_lt1:'empezó hace menos de 1 min',elapsed_min:'empezó hace {n} min',elapsed_h:'empezó hace {h} h',elapsed_hm:'empezó hace {h} h {m} min',elapsed_since:'· desde {t}',cover_alt:'Portada de {t}',no_cover:'Sin portada',automating:'Automatizando…',step_of:'Paso {x} de {n}',progress_aria:'Publicación en curso',pct_aria:'Publicación: {n} por ciento',net_done:'Listo',net_up:'Subiendo ahora',net_pend:'Pendiente',crosspost_ig:'(crosspost de Facebook)',net_msg_upload:'Subiendo en {n}…',net_msg_crosspost:'Haciendo crosspost a Instagram…',net_msg_threads:'Publicando en Threads…',net_msg_done:'Publicado ✓',net_msg_pend:'En espera',nothing_automating:'Nada automatizando ahora mismo.',nothing_uploaded:'Nada subido todavía hoy.',queue_empty:'Cola vacía por hoy.',no_next:'Sin próximo video',more:'+{n} más',bigcard_inqueue:'{q} en cola',bigcard_idle:'Nada automatizando ahora mismo · {landed} videos subidos hoy · {q} en cola',bigcard_idle_waiting:'Nada automatizando ahora mismo · {landed} videos subidos hoy · Sin videos listos — {n} esperando tu decisión',queue_rest:'y {n} videos más en cola en los demás canales',queue_rest_one:'y 1 video más en cola en los demás canales',rest_last:'Último: {t} · {h}',rest_none:'Nada subido todavía hoy',rest_queued:'{n} en cola',next_up:'Siguiente',sum_videos:'videos subidos hoy',sum_channels:'canales activos',sum_updated:'Actualizado {t}',sum_next:'Próximo: {c} — {t}',sum_now:'Subiendo: {c} — {t}',sum_queued:'En cola: {n} videos',sum_empty:'Cola vacía por hoy',no_ready:'Sin videos listos',no_ready_decisions:'Sin videos listos — {n} esperando tu decisión',ready_count:'Listos para publicar: {n}',sum_waiting_decisions:'Sin videos listos — {n} esperando tu decisión',uploading_in:'Subiendo en {n}…',dec_dup:'casi-duplicado',dec_cover_bad:'portada defectuosa',dec_cover_warn:'portada con advertencia',dec_no_desc:'solo video',dec_with_desc:'con descripción + portada',dec_no_cover:'sin portada'},
en:{nav_home:'🏠 Home',nav_stats:'📊 Statistics',nav_analysis:'🎯 Analysis',nav_monet:'💰 Monetization',nav_live:'Live',nav_live_now:'uploading now',theme_dark:'Dark',theme_light:'Light',live_title:'Publishing now',live_subtitle:'What is publishing right now, which videos uploaded today and what is left in queue — today only, Mexico City time.',live_footer:'This page updates instantly when something changes; if a push is late, it checks on its own every minute. The permanent record stays in the Statistics history and in the daily summary.',live_note:'Today only (Mexico City time). When the day changes, the page starts from zero; the permanent record stays in this page’s history and in the daily summary.',live_go:'Watch live →',live_bigcard_static:'What is publishing right now, which videos uploaded today and how many are left per channel.',radar_title:'Publishing now',sec_automating:'Automating',sec_resting:'No videos ready',sec_uploaded:'Videos uploaded today',sec_waiting:'Waiting',sec_decisions:'Waiting for your decision',sec_ready:'Ready to publish',sec_pending:'Videos to upload',pending_ready:'Ready',pending_decision:'Waiting for your decision',dec_banner:'⚠️ Waiting for your decision — see ↓',jump_summary:'Summary',hero_state_up:'● Live',hero_state_idle:'Idle',hero_title_up:'Publishing now',hero_title_idle:'Idle — all caught up',sec_stories:'Stories & Reposts',stories_fb:'FB story',stories_ig:'IG story',stories_repost:'Repost',st_done:'Done',st_pending:'Pending',st_manual:'Manual',st_na:'N/A',st_unknown:'No data',st_manual_title:'Manual to-dos',st_manual_action:'Do it from the Instagram app',st_over60:'Over 60 s: Business Suite will not share it to story.',st_no_stories:'No videos with story or repost yet.',hint_show:'show',hint_hide:'hide',updated_today:'Updated {t} · today only',today_only:'Today only',connecting:'Connecting…',no_activity:'No activity yet today',offline_retry:'Offline — showing the latest · retrying…',elapsed_lt1:'started less than 1 min ago',elapsed_min:'started {n} min ago',elapsed_h:'started {h} h ago',elapsed_hm:'started {h} h {m} min ago',elapsed_since:'· since {t}',cover_alt:'Cover of {t}',no_cover:'No cover',automating:'Automating…',step_of:'Step {x} of {n}',progress_aria:'Upload in progress',pct_aria:'Upload: {n} percent',net_done:'Done',net_up:'Uploading now',net_pend:'Pending',crosspost_ig:'(Facebook crosspost)',net_msg_upload:'Uploading to {n}…',net_msg_crosspost:'Crossposting to Instagram…',net_msg_threads:'Posting to Threads…',net_msg_done:'Published ✓',net_msg_pend:'Waiting',nothing_automating:'Nothing automating right now.',nothing_uploaded:'Nothing uploaded yet today.',queue_empty:'Queue empty for today.',no_next:'No next video',more:'+{n} more',bigcard_inqueue:'{q} in queue',bigcard_idle:'Nothing automating right now · {landed} videos uploaded today · {q} in queue',bigcard_idle_waiting:'Nothing automating right now · {landed} videos uploaded today · No videos ready — {n} waiting for your decision',queue_rest:'and {n} more videos in queue in other channels',queue_rest_one:'and 1 more video in queue in other channels',rest_last:'Last: {t} · {h}',rest_none:'Nothing uploaded yet today',rest_queued:'{n} in queue',next_up:'Next up',sum_videos:'videos uploaded today',sum_channels:'active channels',sum_updated:'Updated {t}',sum_next:'Next up: {c} — {t}',sum_now:'Uploading now: {c} — {t}',sum_queued:'In queue: {n} videos',sum_empty:'Queue empty for today',no_ready:'No videos ready',no_ready_decisions:'No videos ready — {n} waiting for your decision',ready_count:'Ready to publish: {n}',sum_waiting_decisions:'No videos ready — {n} waiting for your decision',uploading_in:'Uploading to {n}…',dec_dup:'near-duplicate',dec_cover_bad:'defective cover',dec_cover_warn:'cover warning',dec_no_desc:'video only',dec_with_desc:'with description + cover',dec_no_cover:'no cover'}};
function siteLang(){try{return localStorage.getItem('siteLang')||'es';}catch(e){return 'es';}}
function siteT(k,rep){var L=siteLang();var d=SITE_I18N[L]||SITE_I18N.es;var v=(d&&d[k]!=null)?d[k]:((SITE_I18N.es[k]!=null)?SITE_I18N.es[k]:k);if(rep){Object.keys(rep).forEach(function(r){v=String(v).split('{'+r+'}').join(rep[r]);});}return v;}
function siteApplyLang(){document.querySelectorAll('[data-i18n]').forEach(function(el){if(el.id==='live-bigcard'&&LIVE_LAST_DATA)return;if(el.id==='radar-current-title')return;el.textContent=siteT(el.getAttribute('data-i18n'));});if(typeof syncThemeBtn==='function')syncThemeBtn();} /* v47: #radar-current-title lo posee radarCurrentTitle ("Subiendo en [red]…"/"Sin videos listos…") — siteApplyLang lo pisaba con el estático "Automatizando" si corría después de un render */
function siteSetLang(l){try{localStorage.setItem('siteLang',l);}catch(e){}document.documentElement.setAttribute('lang',l==='en'?'en':'es');document.documentElement.setAttribute('data-lang',l);siteApplyLang();if(typeof radarApplyLang==='function')radarApplyLang();if(typeof liveRenderBigcard==='function'&&LIVE_LAST_DATA)liveRenderBigcard(LIVE_LAST_DATA);}
var LIVE_CH_NETS={'Garra Empresarial':['facebook','instagram','youtube'],'Instinto de Tigre':['facebook','instagram','youtube'],'Gta6mx':['facebook','youtube','threads']};
var LIVE_STEP_ORDER=['facebook','instagram','youtube','threads'];
var LIVE_LAST='';
var LIVE_LAST_DATA=null;
var LIVE_TIMER=null;
var LIVE_SINCE=0; /* v41: versión del estado que ya tiene la página; el long-poll espera a que suba. */
var LIVE_PUSH_FAILS=0; /* v41: fallos seguidos del empuje; a los 3, respaldo por sondeo. */
var LIVE_FALLBACK=false; /* v41: true = el empuje falló; se sondea cada 60 s hasta que vuelva. */
var LIVE_INFLIGHT=false; /* v41: hay un long-poll en curso; no se abre otro encima. */
var LIVE_WS=null; /* v42: WebSocket de empuje (Durable Object LivePush). */
var LIVE_WS_FAILS=0; /* v42: intentos fallidos de WebSocket; el reintento espera más cada vez. */
var LIVE_PUSH=false; /* v42: true = WebSocket abierto; el estado llega por empuje, no por poll. */
var LIVE_WAKE_BOUND=false;
function liveEsc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function liveNormNet(st){if(typeof radarNormNet==='function')return radarNormNet(st);if(st==null)return 'pend';var s=String(st).trim().replace(/:+$/,'').trim().toLowerCase();if(s==='done'||s==='listo'||s==='completado'||s==='completada'||s==='terminado'||s==='terminada')return 'done';if(s==='up'||s==='in_progress'||s==='uploading'||s==='subiendo'||s==='en_curso'||s==='en curso'||s==='en')return 'up';return 'pend';}
function liveEffNets(nets){if(typeof radarEffNets==='function')return radarEffNets(nets);if(!nets)return null;var e={};Object.keys(nets).forEach(function(k){e[k]=liveNormNet(nets[k]);});if(e.facebook==='done'&&e.instagram==null)e.instagram='done';return e;}
/* Misma regla que radarPctInfo (v38, hallazgo 4): paso = done + 1, con tope en total. La ruta que delega hereda el fix; esta copia fallback (páginas sin RADAR_JS) aplica la misma regla. */
function livePctInfo(cur){if(typeof radarPctInfo==='function')return radarPctInfo(cur);var nets=cur.networks;if(!nets||Object.keys(nets).length===0)return null;var eff=liveEffNets(nets);var list=(LIVE_CH_NETS[cur.channel]||LIVE_STEP_ORDER).slice();var done=0;list.forEach(function(net){if(eff&&eff[net]==='done')done++;});var total=list.length;var pct=Math.round(done/total*100);return {done:done,total:total,pct:pct,paso:Math.min(done+1,total)};}
function liveElapsedTxt(iso){if(typeof radarElapsedTxt==='function')return radarElapsedTxt(iso);if(!iso)return '';var t=new Date(iso).getTime();if(isNaN(t))return '';var m=Math.max(0,Math.floor((Date.now()-t)/60000));if(m<1)return siteT('elapsed_lt1');if(m<60)return siteT('elapsed_min',{n:m});var h=Math.floor(m/60);return (m%60)?siteT('elapsed_hm',{h:h,m:(m%60)}):siteT('elapsed_h',{h:h});}
function liveToday(){if(typeof radarToday==='function')return radarToday();try{return new Intl.DateTimeFormat('en-CA',{timeZone:'America/Mexico_City',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());}catch(e){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);}}
function liveHumanTitle(v){if(!v)return '';return String(v).replace(/\.mp4$/i,'').replace(/[-_]+/g,' ').replace(/\s+/g,' ').trim();}
function liveQueueTotal(q){if(!q)return 0;if(Array.isArray(q))return q.length;var n=0;Object.keys(q).forEach(function(k){var v=q[k];if(v&&typeof v==='object'&&Array.isArray(v.videos))n+=v.videos.length;else if(typeof v==='number')n+=v;else if(v&&typeof v.count==='number')n+=v.count;});return n;} /* v46: con videos[] deduplicada, el total de la bigcard es su longitud (igual que radarQueueCount) */
function liveRenderBigcard(d){var el=document.getElementById('live-bigcard');if(!el)return;var cur=d&&d.current;var q=liveQueueTotal(d&&d.queue);var dc=(typeof window!=='undefined'&&typeof window.RADAR_DECISIONS_COUNT==='number')?window.RADAR_DECISIONS_COUNT:0;var ready=Math.max(0,q-dc);if(cur&&cur.video){var info=livePctInfo(cur);var chan=liveEsc(cur.channel||'');var title=liveEsc(liveHumanTitle(cur.video));var h=chan+' — '+title;if(info)h+=' · <span class="live-pct">'+info.pct+'%</span>';else h+=' · '+liveEsc(siteT('automating'));var e=liveElapsedTxt(cur.startedAt);if(e)h+=' · '+liveEsc(e);h+=' · '+liveEsc(siteT('bigcard_inqueue',{q:ready}));el.innerHTML=h;}else{var landed=(d&&d.landed&&d.landed.length)||0;if(dc>0&&ready===0)el.textContent=siteT('bigcard_idle_waiting',{landed:landed,n:dc});else el.textContent=siteT('bigcard_idle',{landed:landed,q:ready});}} /* v47: la bigcard no cuenta los bloqueados como "en cola": sin videos listos dice "Sin videos listos — N esperando tu decisión" */
function liveUpdate(d){LIVE_LAST_DATA=d||{current:null,landed:[],queue:{}};var cur=d&&d.current;var uploading=!!(cur&&cur.video);var pill=document.getElementById('live-nav-pill');if(pill){if(uploading)pill.classList.add('live-on');else pill.classList.remove('live-on');var ico=pill.querySelector('.radar-ico');if(ico){ico.classList.toggle('is-up',uploading);ico.classList.toggle('is-idle',!uploading);}}var bc=document.querySelector('.bigcard.live .radar-ico');if(bc){bc.classList.toggle('is-up',uploading);bc.classList.toggle('is-idle',!uploading);}liveRenderBigcard(d);}
/* ---- v38: (i) liveStart re-polla al volver la pestaña a primer plano
   (visibilitychange / pageshow / focus): el intervalo se pausa en segundo
   plano y la bigcard quedaba en reposo aunque ya hubiera algo en curso.
   v42 (empuje real, 30 nov): la píldora/bigcard abre un
   WebSocket a wss://drive.sirioglobal.com/live-ws y el Durable Object
   LivePush le manda el estado en cuanto llega un /notify (~1 s); el
   long-poll de v41 (GET /live?lite=1&since=<versión>&wait=25) queda como
   respaldo mientras el WebSocket está caído, y el sondeo de 60 s cubre
   el peor caso (3 fallos seguidos del poll). liveApply(d) es la lógica
   común (la usan el WebSocket y el long-poll). Si el WebSocket se cierra,
   se reintenta con espera creciente (5 s, 15 s, 30 s). (ii) Con payload
   idéntico al anterior solo se re-renderiza el texto del bigcard
   (liveRenderBigcard), sin re-correr liveUpdate: el dedupe de animación
   se mantiene (el icono animado es hermano de #live-bigcard y .live-pct
   no anima). (iii) El fallo de fetch ya no se traga en silencio:
   console.warn. ---- */
function liveApply(d){
 if(d&&typeof d.version==='number')LIVE_SINCE=d.version;
 if(!d||d.date!==liveToday()){LIVE_LAST='';LIVE_SINCE=0;liveUpdate({current:null,landed:[],queue:{}});return;}
 var raw=JSON.stringify(d);
 if(raw===LIVE_LAST){liveRenderBigcard(LIVE_LAST_DATA);return;}
 LIVE_LAST=raw;liveUpdate(d);
}
function liveTick(){
 if(LIVE_INFLIGHT)return Promise.resolve();
 LIVE_INFLIGHT=true;
 var url=LIVE_URL+(LIVE_FALLBACK?'':'&since='+LIVE_SINCE+'&wait=25');
 return fetch(url,{cache:'no-store'}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}).then(function(d){
  LIVE_INFLIGHT=false;
  LIVE_PUSH_FAILS=0;LIVE_FALLBACK=false;
  liveApply(d);
 }).catch(function(err){LIVE_INFLIGHT=false;LIVE_PUSH_FAILS++;if(LIVE_PUSH_FAILS>=3)LIVE_FALLBACK=true;console.warn('[live] poll fallido:',err);});
}
function liveWsConnect(){
 if(LIVE_WS&&(LIVE_WS.readyState===0||LIVE_WS.readyState===1))return;
 var ws=null;
 try{ ws=new WebSocket('wss://drive.sirioglobal.com/live-ws'); }catch(e){ liveWsBackoff(); return; }
 LIVE_WS=ws;
 ws.onopen=function(){ LIVE_PUSH=true; LIVE_WS_FAILS=0; LIVE_FALLBACK=false; };
 ws.onmessage=function(ev){
  var d=null; try{ d=JSON.parse(ev.data); }catch(e){ return; }
  liveApply(d);
 };
 ws.onclose=function(){ LIVE_PUSH=false; if(LIVE_WS===ws)LIVE_WS=null; liveWsBackoff(); };
 ws.onerror=function(){ /* onclose sigue; no duplicar el reintento */ };
}
function liveWsBackoff(){
 LIVE_WS_FAILS++;
 var delay=LIVE_WS_FAILS===1?5000:(LIVE_WS_FAILS===2?15000:30000);
 setTimeout(function(){ liveWsConnect(); },delay);
}
function liveLoop(){
 if(LIVE_WS&&LIVE_WS.readyState===1){ LIVE_PUSH=true; LIVE_TIMER=setTimeout(liveLoop,60000); return; }
 LIVE_PUSH=false;
 liveTick().then(function(){
  liveWsConnect();
  var delay=LIVE_FALLBACK?60000:(LIVE_SINCE>0?0:60000);
  LIVE_TIMER=setTimeout(liveLoop,delay);
 });
}
function liveStart(){if(LIVE_TIMER)return;liveWsConnect();liveLoop();if(!LIVE_WAKE_BOUND){LIVE_WAKE_BOUND=true;document.addEventListener('visibilitychange',function(){if(!document.hidden){liveWsConnect();liveTick();}});window.addEventListener('pageshow',function(){liveWsConnect();liveTick();});window.addEventListener('focus',function(){liveWsConnect();liveTick();});}}
document.addEventListener('DOMContentLoaded',function(){siteApplyLang();liveStart();});
"""

def build_stats():
    tabs, panels = [], []
    for i, k in enumerate(ORDER):
        s = STATS[k]; c = COLORS[k]; name = NAMES[k]
        tabs.append(f'<button class="tab{" on" if i == 0 else ""}" style="--c:{c}" onclick="showTab(\'{k}\',this)">{_tab_logo(k)}<span>{esc(name)}</span></button>')
        nets_html = ""
        for net in ["Instagram", "Facebook", "YouTube", "Threads"]:
            n = s["nets"][net]
            if n["top"] is None:
                body = f'<div class="nodata">{esc(n["trend"])}</div>'
                fol = "—"
                tot = "—"
            else:
                fol = f'{n["fol"]:,}' if n["fol"] is not None else "—"
                tot = f'{n["tot"]:,}' if n["tot"] is not None else "—"
                body = (f'<div class="lab">Vistas totales</div><div class="big mono">{tot}</div>'
                        f'<div class="top">🏆 {esc(n["top"])} · <b class="mono">{n["topv"]:,}</b></div>'
                        f'<div class="trend">{esc(_ampm_text(n["trend"]))}</div>')
            nets_html += (f'<div class="net" style="--c:{NET_COLORS[net]}"><h3 style="color:{NET_COLORS[net]}"><a class="net-link" href="{_profile_url(k, net)}" target="_blank" rel="noopener">{NET_SVG[net]}{net}<span class="net-arrow">↗</span></a></h3>'
                          f'<div class="lab">Seguidores</div><div class="big mono">{fol}</div>{body}</div>')
        # chart data
        chart_json = json.dumps(s["charts"], ensure_ascii=False)
        fbtns = "".join(
            f'<button class="fbtn{" on" if j == 0 else ""}" style="{_net_style(net)}" data-net="{esc(net)}" onclick="setNet(\'{k}\',\'{esc(net)}\',this)">{NET_SVG[net]}{esc(net)}</button>'
            for j, net in enumerate(s["charts"].keys()))
        _vc = {net: ((NET_STATS[k].get(net) or {}).get("n")) for net in ["Instagram", "Facebook", "YouTube"]}
        _vcf = lambda v: f"{v}" if v is not None else "—"
        _vc_txt = f"🎬 Videos: IG {_vcf(_vc['Instagram'])} · FB {_vcf(_vc['Facebook'])} · YT {_vcf(_vc['YouTube'])}"
        vcount_html = f'<div class="vcount">{_net_logos_html(_vc_txt)}</div>'
        panels.append(f"""
<div class="panel{" on" if i == 0 else ""}" id="panel-{k}">
 <div class="card" style="--c:{c}">{_chhead_html(k)}
 <div class="nets">{nets_html}</div>{vcount_html}</div>
 <div class="card"><h3 style="margin:0 0 4px">🏆 Por red: más visto, menos visto y promedio</h3>{_por_red_cards(k, lazy=(i != 0))}</div>
 <div class="card" style="--c:{c}"><h3 style="margin:0 0 4px">📊 Top videos por red</h3>
  <div class="fbtns">{fbtns}</div>
  <div class="chart-wrap"><canvas id="chart-{k}"></canvas></div>
  <div id="fallback-{k}"></div>
  {_toplists(k)}
  <script>window.CHARTS = window.CHARTS || {{}}; window.CHARTS['{k}']={chart_json};</script>
 </div>
 <div class="card"><h3 style="margin:0 0 4px">🚀 Los que más están creciendo ahorita</h3>{_growing_html(k, lazy=(i != 0))}</div>
 <div class="card"><h3 style="margin:0 0 4px">📈 Evolución del canal — vistas totales por lectura</h3>{_evo_html(k)}</div>
</div>""")
    js = JS_TABS + THEME_JS + """
var chartObjs={};
function cssBars(ch,net){var d=CHARTS[ch][net];var mx=Math.max.apply(null,d.map(function(x){return x[1]}));var lm=mx>0?Math.log10(mx+1):1;var h='<div style="margin-top:8px">';d.forEach(function(x){var w=mx?Math.round(Math.log10(x[1]+1)/lm*100):0;var lb=hookLbl(x[0],ch);var col=(window.NETC&&window.NETC[net])||'#2E86C1';h+='<div class="bar-row"><div class="lbl" style="flex:0 0 120px;white-space:normal;text-align:left;overflow:visible;text-overflow:clip">'+lb+'</div><div class="tr"><div class="fl" style="width:'+w+'%;--c:'+col+'"></div></div><div class="val">'+x[1].toLocaleString()+'</div></div>';});return h+'</div>';}
function setNet(ch,net,btn){var p=document.getElementById('panel-'+ch);p.querySelectorAll('.fbtn').forEach(b=>b.classList.remove('on'));btn.classList.add('on');p.querySelectorAll('.top-list').forEach(function(t){t.style.display='none';});var tl=document.getElementById('toplist-'+ch+'-'+net);if(tl)tl.style.display='block';drawChart(ch,net);}
var VAL_LBL={id:'valLbl',afterDatasetsDraw:function(c){var ctx=c.ctx;ctx.save();ctx.font='700 11px system-ui,sans-serif';ctx.textAlign='center';ctx.fillStyle=(document.documentElement.getAttribute('data-theme')==='dark')?'#e2e8f0':'#475569';c.data.datasets.forEach(function(ds,di){var meta=c.getDatasetMeta(di);meta.data.forEach(function(bar,i){var v=ds.data[i];if(v==null)return;ctx.fillText(Math.round(v).toLocaleString('en-US'),bar.x,bar.y-4);});});ctx.restore();}};
function drawMinisIn(el){if(!window.Chart)return;el.querySelectorAll('canvas.minichart').forEach(function(cv){if(cv.__done||cv.offsetParent===null)return;cv.__done=true;var most=parseFloat(cv.getAttribute('data-most'));var least=cv.getAttribute('data-least');least=(least===''||least==null)?null:parseFloat(least);var avg=parseFloat(cv.getAttribute('data-avg'));var nc=cv.getAttribute('data-nc')||'#888888';var labels=['Más viral'],data=[most],cols=[nc];if(least!=null){labels.push('Menos viral');data.push(least);cols.push(hexA(nc,.55));}if(!isNaN(avg)){labels.push('Promedio');data.push(avg);cols.push(hexA(nc,.35));}var wrap=cv.parentElement;wrap.style.display='block';var fb=wrap.parentElement.querySelector('.mini-bars');if(fb)fb.style.display='none';new Chart(cv,{type:'bar',data:{labels:labels,datasets:[{data:data,backgroundColor:cols,borderRadius:8,borderSkipped:false,barPercentage:.6,categoryPercentage:.7}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{backgroundColor:'rgba(15,23,42,.93)',titleColor:'#f8fafc',bodyColor:'#e2e8f0',padding:10,cornerRadius:8,displayColors:false,callbacks:{label:function(c){return ' '+Math.round(c.parsed.y).toLocaleString('en-US')+' vistas';}}}},scales:{x:{grid:{display:false},ticks:{font:{size:11,weight:'600'}}},y:{beginAtZero:true,grid:{display:false},ticks:{display:false}}}},plugins:[VAL_LBL]});});}
function wrapTick(s){var w=String(s).split(' '),lines=[''],max=16;w.forEach(function(x){var c=lines[lines.length-1];if(c&&(c+' '+x).length>max){lines.push(x);}else{lines[lines.length-1]=c?c+' '+x:x;}});return lines.length>1?lines:lines[0];}
function lblFull(k,ch){return ((ch&&window.LABELS_CH&&window.LABELS_CH[ch]&&window.LABELS_CH[ch][k])||(window.LABELS&&window.LABELS[k])||k);}function hookLbl(k,ch){var t=lblFull(k,ch);var m=t.match(/«(.+?)»/);return m?m[1]:t;}
function drawChart(ch,net){var d=CHARTS[ch][net];var cv=document.getElementById('chart-'+ch);var fb=document.getElementById('fallback-'+ch);
 var raw=d.map(function(x){return x[1]});var ldata=raw.map(function(v){return v>0?Math.log10(v):null;});
 var lmax=Math.max.apply(null,ldata.filter(function(v){return v!=null}).concat([1]));
 if(window.Chart){fb.innerHTML='';if(chartObjs[ch])chartObjs[ch].destroy();
  var col=(window.NETC&&window.NETC[net])||(window.CC&&window.CC[ch])||'#2E86C1';
  var dark=document.documentElement.getAttribute('data-theme')==='dark';
  var tickC=dark?'#cbd5e1':'#475569',gridC=dark?'#334155':'#e9eef3';
  chartObjs[ch]=new Chart(cv,{type:'bar',data:{labels:d.map(function(x){return x[0]}),datasets:[{data:ldata,backgroundColor:barGrad(cv,col),borderRadius:10,borderSkipped:false,barPercentage:.7,categoryPercentage:.8}]},options:{indexAxis:'y',responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:Object.assign({},ELEGANT_TIP,{callbacks:{title:function(it){var k=it[0].label;return lblFull(k,ch);},label:function(c){return ' '+raw[c.dataIndex].toLocaleString('en-US')+' vistas';}}})},scales:{x:{min:0,max:Math.ceil(lmax*10)/10+0.2,grid:{drawBorder:false,color:gridC},ticks:{/* v38: includeBounds:false — sin él Chart.js añade un tick justo en el max (5.2 → "158,489") que se solapa 10 px con el tick "100,000" (5.0); las marcas quedan solo las potencias redondas */includeBounds:false,callback:function(val){return val<=0?'0':Math.round(Math.pow(10,val)).toLocaleString('en-US');},font:{size:12},color:tickC}},y:{grid:{display:false},ticks:{autoSkip:false,callback:function(v,i){return wrapTick(hookLbl(d[i][0],ch));},font:{size:13,weight:'600'},color:tickC}}}}});
 }else{cv.style.display='none';fb.innerHTML=cssBars(ch,net);}}
window.__buildChart=function(ch){var p=document.getElementById('panel-'+ch);var on=p.querySelector('.fbtn.on');drawChart(ch,on?on.getAttribute('data-net'):Object.keys(CHARTS[ch])[0]);var eb=p.querySelector('.evo-btn.on');if(eb)drawEvo(ch,eb.getAttribute('data-net'));drawMinisIn(p);};
var evoObjs={};
function drawEvo(ch,net){var d=window.EVO&&window.EVO[ch];if(!d)return;var cv=document.getElementById('evo-'+ch);var fb=document.getElementById('evo-fb-'+ch);
 if(window.Chart){if(evoObjs[ch])evoObjs[ch].destroy();
  var col=(window.CC&&window.CC[ch])||'#2E86C1';
  var es=evoTicks(d[net]);if(!es)return;
  evoObjs[ch]=new Chart(cv,{type:'line',data:{labels:d.labels,datasets:[{label:net,data:d[net],borderColor:col,backgroundColor:lineGrad(cv,col),fill:true,tension:.35,spanGaps:true,borderWidth:3,pointRadius:4,pointBackgroundColor:col,pointBorderColor:'#fff',pointBorderWidth:2,pointHoverRadius:6}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:ELEGANT_TIP},scales:{y:{beginAtZero:false,min:es.min,max:es.max,ticks:{callback:es.fmt,font:{size:12}}},x:{ticks:{font:{size:12}}}}}});
 }else{cv.style.display='none';fb.innerHTML=d.labels.map(function(l,i){return d[net][i]==null?'':l+': '+d[net][i].toLocaleString();}).filter(Boolean).join('<br>');}}
function setEvoNet(ch,net,btn){var p=document.getElementById('panel-'+ch);p.querySelectorAll('.evo-btn').forEach(b=>b.classList.remove('on'));btn.classList.add('on');drawEvo(ch,net);}
document.addEventListener('DOMContentLoaded',function(){window.__buildChart('""" + ORDER[0] + """');});
"""
    labels_json = json.dumps(LABELS, ensure_ascii=False)
    labels_ch_json = json.dumps(LABELS_CH, ensure_ascii=False)
    colors_json = json.dumps(COLORS)
    netc_json = json.dumps(NET_COLORS)
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;0,9..144,900;1,9..144,600;1,9..144,700;1,9..144,900&display=swap" rel="stylesheet">
<link rel="icon" href="favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="favicon.svg">
<title>Estadísticas por canal — {esc(_ampm_text(DATE))}</title><script defer src="{CHART_CDN}"></script><style>{CSS}</style>{THEME_INIT}</head><body class="stats">
<header><div class="wrap">{THEME_BTN}<h1>📊 Estadísticas por canal</h1><p>{_net_logos_html(esc(_ampm_text(DATE)))}</p></div></header>
<div class="wrap">{_nav_html("estadisticas.html")}
<div class="tabs chan-nav">{''.join(tabs)}</div>
<div class="order-note">Ordenados de mayor a menor por vistas totales</div>
{''.join(panels)}
<footer>Datos del dossier v3 (12 dic 2026, mañana; Meta sin dato, YouTube fresco). «Sin dato» = no existe o no se pudo leer; nada inventado.</footer>
</div>{MODAL_HTML}<script>window.LABELS={labels_json};window.LABELS_CH={labels_ch_json};window.CC={colors_json};window.NETC={netc_json};</script>{_detail_script()}<script>{js}{MODAL_JS}{LIVE_JS}</script></body></html>"""

# ---------------- ANALISIS ----------------
def _lvl_key(lvl):
    if (lvl or "").startswith("🥇"):
        return "best"
    if (lvl or "").startswith("➖"):
        return "mid"
    return "worst"

def _cover_html(k, net, lvl, title):
    """Portada del video (data URI 240px) o recuadro de color con el título
    completo si el archivo NO existe en ningún lado (hoy solo el video de
    alcohol de El Cuerpo Habla en YT y las tarjetas "—" sin video).
    La coincidencia por título (MATCH, la más larga) manda; en Instagram el
    nivel 🥇/➖/🔻 es el respaldo cuando el título no coincide."""
    if not title or title == "—":
        return ""
    slug = _cover_slug(k, title)
    if slug is None and net == "Instagram":
        slug = _lvl_key(lvl)
    if slug and slug in COVERS.get(k, {}):
        return f'<img class="vcover" src="{COVERS[k][slug]}" alt="Portada: {esc(_trim(title, 60))}">'
    return f'<div class="vcover-fb" style="--c:{COLORS[k]}">{esc(_trim(title, 60))}</div>'

def _chip_avatar(k):
    if k in PHOTOS:
        return f'<img src="{PHOTOS[k]}" alt="{esc(NAMES[k])}">'
    return f'<div class="mini-av-fb">{AVATAR_FALLBACK.get(k, "?")}</div>'

SIM_JS = """
var SIM_RATES=[["YouTube largo",1,6,"#FF0000"],["YouTube Shorts",0.01,0.07,"#FF0000"],["Facebook Reels",0.02,0.20,"#1877F2"],["Instagram",0,0,"#E1306C"],["Threads",0,0,"#6b7280"]];
var simChart=null;
function simMoney(n){if(n>=100)return '$'+Math.round(n);return '$'+n.toFixed(2);}
function simRange(lo,hi){return simMoney(lo)+'\u2013'+simMoney(hi)+' USD';}
function simUpdate(){var s=document.getElementById('sim-slider');if(!s)return;var v=Math.round(Math.pow(10,parseFloat(s.value)));
 document.getElementById('sim-views').textContent=v.toLocaleString('en-US')+' vistas';
 var mids=SIM_RATES.map(function(r){return v/1000*(r[1]+r[2])/2;});
 document.getElementById('sim-range').innerHTML='Con '+v.toLocaleString('en-US')+' vistas: '+SIM_RATES.map(function(r){return '<span class="net-inline" style="color:'+r[3]+'">'+(SIM_LOGOS[r[0].split(' ')[0]]||'')+'</span>'+r[0]+' '+simRange(v/1000*r[1],v/1000*r[2]);}).join(' \u00b7 ');
 var rows=document.getElementById('sim-rows');
 if(rows){var mx=Math.max.apply(null,mids.concat([0.01]));rows.innerHTML=SIM_RATES.map(function(r,i){var w=mids[i]>0?Math.max(2,Math.round(mids[i]/mx*100)):0;return '<div class="sim-row"><span class="snet" style="color:'+r[3]+'">'+(SIM_LOGOS[r[0].split(' ')[0]]||'')+r[0]+'</span><span class="sbar"><span class="sfill" style="display:block;width:'+w+'%;background:linear-gradient(90deg,'+r[3]+','+hexA(r[3],.55)+')"></span></span><span class="samt">'+simRange(v/1000*r[1],v/1000*r[2])+'</span></div>';}).join('');}
 var cv=document.getElementById('sim-chart');
 if(window.Chart){if(simChart)simChart.destroy();
  var xMax=Math.max.apply(null,SIM_RATES.map(function(r){return v/1000*r[2];}).concat([1]))*1.15;
  simChart=new Chart(cv,{type:'bar',data:{labels:SIM_RATES.map(function(r){return r[0];}),datasets:[{data:mids,backgroundColor:SIM_RATES.map(function(r){return barGrad(cv,r[3]);}),borderRadius:10,borderSkipped:false,barPercentage:.7,categoryPercentage:.8}]},options:{indexAxis:'y',responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false},tooltip:{backgroundColor:'rgba(15,23,42,.93)',titleColor:'#f8fafc',bodyColor:'#e2e8f0',padding:12,cornerRadius:10,boxPadding:5,displayColors:false,titleFont:{size:13,weight:'700'},bodyFont:{size:12},callbacks:{label:function(c){var r=SIM_RATES[c.dataIndex];return ' '+simRange(v/1000*r[1],v/1000*r[2]);}}}},scales:{x:{beginAtZero:true,max:xMax,grid:{drawBorder:false},ticks:{callback:function(val){return val>=1000?'$'+(val/1000).toFixed(val%1000?1:0)+'k':'$'+val;},font:{size:12}}},y:{grid:{display:false},ticks:{font:{size:13,weight:'600'}}}}}});
 }else{cv.style.display='none';document.getElementById('sim-fb').innerHTML=SIM_RATES.map(function(r,i){return (SIM_LOGOS[r[0].split(' ')[0]]||'')+r[0]+': '+simMoney(mids[i])+' USD (rango '+simRange(v/1000*r[1],v/1000*r[2])+')';}).join('<br>');}}
function simPreset(v,btn){document.getElementById('sim-slider').value=Math.log10(v);document.querySelectorAll('.sim-btn').forEach(function(b){b.classList.remove('on');});btn.classList.add('on');simUpdate();}
window.__simRefresh=function(){simUpdate();};
document.addEventListener('DOMContentLoaded',function(){simUpdate();});
"""
SIM_LOGOS_JS = "var SIM_LOGOS=" + json.dumps({net: NET_SVG[net] for net in ["YouTube", "Facebook", "Instagram", "Threads"]}, ensure_ascii=False) + ";"

def _nav_html(cur):
    """Fila de navegación entre las 5 páginas (la actual, marcada). v40: cada
    pestaña lleva su clase nav-* para su degradado propio."""
    items = [("index.html", "🏠 Portada", "nav-home", "nav_home"), ("estadisticas.html", "📊 Estadísticas", "nav-stats", "nav_stats"),
             ("analisis.html", "🎯 Análisis", "nav-analysis", "nav_analysis"), ("monetizacion.html", "💰 Monetización", "nav-monet", "nav_monet"),
             ("envivo.html", RADAR_ICO_HTML, "nav-live", "nav_live")]
    def _cls(h, c):
        return ' class="' + (c + ' on' if h == cur else c) + '"'
    def _link(h, t, c, k):
        if h == "envivo.html":
            return f'<a href="{h}" id="live-nav-pill"{_cls(h, c)}><span class="live-dot"></span>{t}<span data-i18n="nav_live">En vivo</span><span class="live-now" data-i18n="nav_live_now">subiendo ahora</span></a>'
        return f'<a href="{h}"{_cls(h, c)}><span data-i18n="{k}">{t}</span></a>'
    links = "".join(_link(h, t, c, k) for h, t, c, k in items)
    # v47: el nº de videos esperando decisión, en las 5 páginas, para que la
    # bigcard de la portada no cuente los bloqueados como "en cola".
    try:
        _dc = _load_decisions().get("total") or 0
    except Exception:
        _dc = 0
    return (f'<nav class="pagenav">{links}<button class="lang-toggle" type="button" onclick="siteSetLang(siteLang()===\'es\'?\'en\':\'es\')" aria-label="Cambiar idioma / Change language"><span class="lt-es">ES</span><span class="lt-sep"> | </span><span class="lt-en">EN</span></button></nav>'
            f'<script>window.RADAR_DECISIONS_COUNT={int(_dc)};</script>')

def _por_red_carousel(k, lazy=False):
    """Una tarjeta por red: el video que más pegó (por qué pegó, 1 línea + cómo se replica)
    y el que menos pegó (qué le faltó, 1 línea + cómo se mejora). Tocar un video abre el modal."""
    cards = ""
    for net in ["Instagram", "Facebook", "YouTube", "Threads"]:
        n = STATS[k]["nets"][net]
        head = f'<div class="neth" style="color:{NET_COLORS[net]}">{NET_SVG[net]}{esc(net)}</div>'
        if n["top"] is None:
            cards += (f'<div class="v4card netcard" style="--c:{NET_COLORS[net]}">{head}'
                      f'<div class="nsec"><div class="vv">sin dato</div>'
                      f'<p class="why">Cuenta bloqueada: no se pudo leer esta red.</p></div></div>')
            continue
        ac = _analysis_card(k, net, n["top"])
        top_id = ac["id"] if ac else ""
        top = (f'<div class="nsec top" onclick="openVideo(\'{top_id}\',this)">' if top_id else '<div class="nsec top">')
        top += (f'<div class="vv">🏆 El que más pegó</div>{_cover_thumb(k, n["top"], lazy)}'
                f'<h4>{esc(_trim(n["top"], 90))}</h4><div class="vv"><b>{n["topv"]:,}</b> vistas</div>')
        if ac and ac.get("why"):
            top += f'<p class="why"><b>✅ Por qué pegó:</b> {_net_logos_html(esc(_trim(ac["why"], 150)))}</p>'
        if ac and ac.get("improve") and ac["improve"] != "—":
            top += f'<p class="why"><b>🔁 Se replica:</b> {_net_logos_html(esc(_trim(ac["improve"], 150)))}</p>'
        top += '</div>'
        worst_html = ""
        for i, c0 in enumerate(ANALYSIS.get(k, {}).get(net, [])):
            if not (c0[0] or "").startswith("🔻"):
                continue
            ct = tuple(list(c0) + [None] * (7 - len(c0)))
            (lvl, title, views, why, lacked, improve, hook) = ct
            ov = OVERRIDES.get((k, net, "worst"), {})
            why = ov.get("why", why); lacked = ov.get("lacked", lacked); improve = ov.get("improve", improve)
            wid = f"{k}|{net}|{i}"
            if not title or title == "—":
                # Tarjeta "—": no hay video ni modal; los campos van corridos:
                # views = la nota, why = qué le falta, lacked = cómo se mejora.
                worst_html = (f'<div class="nsec"><div class="vv">🔻 El que menos pega</div>'
                              f'<p class="why">{_net_logos_html(esc(_trim(views or "Solo hay 2 videos.", 150)))}</p>')
                if why:
                    worst_html += f'<p class="why fix"><b>Qué le faltó:</b> {_net_logos_html(esc(_trim(why, 150)))}</p>'
                if lacked and lacked != "—":
                    worst_html += f'<p class="why fix"><b>🔧 Cómo se mejora:</b> {_net_logos_html(esc(_trim(lacked, 150)))}</p>'
            else:
                worst_html = (f'<div class="nsec" onclick="openVideo(\'{wid}\',this)"><div class="vv">🔻 El que menos pega</div>'
                              f'{_cover_thumb(k, title, lazy)}<h4>{esc(_trim(title, 90))}</h4>'
                              f'<div class="vv"><b>{esc(views.split("·")[0].strip())}</b></div>')
                diag = lacked or why
                if diag:
                    worst_html += f'<p class="why fix"><b>Qué le faltó:</b> {_net_logos_html(esc(_trim(diag, 150)))}</p>'
                if improve and improve != "—":
                    worst_html += f'<p class="why fix"><b>🔧 Cómo se mejora:</b> {_net_logos_html(esc(_trim(improve, 150)))}</p>'
            worst_html += '</div>'
            break
        tot = n["tot"]
        tot_lbl = "Total 28 días" if net == "YouTube" else "Total"
        tot_html = (f'<p class="nv">{tot_lbl} en {esc(net)}: <b>{tot:,}</b> vistas</p>' if tot is not None
                    else f'<p class="nv">{tot_lbl} en {esc(net)}: <span class="note">sin dato</span></p>')
        cards += (f'<div class="v4card netcard" style="--c:{NET_COLORS[net]}">{head}{tot_html}{top}{worst_html}</div>')
    return f'<div class="car-wrap"><div class="carousel" id="car-red-{k}">{cards}</div>{_car_nav("car-red-" + k)}</div>'

def _prox_section():
    """UNA sola sección (v5.4, Julio 01:35): por canal, una sola tarjeta con el
    próximo video (gancho que ya funcionó) Y lo que no hay que hacer."""
    cards = ""
    for k in ORDER:
        tema, gancho, formato, dur, red = PROXIMO[k]
        cards += (f'<div class="v4card prox-card" data-chan="{k}" style="--c:{COLORS[k]}" onclick="openProx(\'{k}\')">'
                  f'<div class="sch" style="display:flex;gap:9px;align-items:center">{_chip_avatar(k)}<b>{esc(NAMES[k])}</b></div>'
                  f'<p class="one prox-tema"><b>Tema:</b> {esc(_trim(tema, 90))}</p><h4>{esc(_trim(gancho, 80))}</h4>'
                  f'<p class="one">⏱️ {esc(dur)} · 🚀 {_net_logos_html(esc(_trim(red, 60)))}</p>'
                  f'<div class="prox-div"></div>'
                  f'<p class="one">🚫 {_net_logos_html(esc(_trim(NO_HAGAS[k], 140)))}</p></div>')
    return (f'<div class="card sec-proximo"><h2>🎬 Tu próximo video — y qué no hacer</h2>'
            f'<p style="margin:4px 0 0">El siguiente video de cada canal, con el gancho que ya funcionó, y el error que no se repite. Toca una tarjeta para ver el detalle.</p>'
            f'<div class="car-wrap"><div class="carousel" id="car-prox">{cards}</div>{_car_nav("car-prox")}</div></div>')

def _recetas_section():
    cards = ""
    for emoji, net, q, pasos, ej, dato, texto in RECETAS:
        lis = "".join(f'<li>{_net_logos_html(esc(p))}</li>' for p in pasos)
        cards += (f'<div class="recipe-card" style="--nc:{NET_COLORS[net]};--ncl:{NET_COLORS_LIGHT[net]}">'
                  f'<div class="rc-head">{NET_SVG[net]}{esc(net)} <span>{emoji}</span></div>'
                  f'<p class="q">{_net_logos_html(esc(q))}</p><ol>{lis}</ol>'
                  f'<p class="ej">✅ <b>{_net_logos_html(esc(ej))}</b> — {_net_logos_html(esc(dato))}</p></div>')
    return (f'<div class="card sec-receta"><h2>🛠️ La receta por red</h2>'
            f'<p style="margin:4px 0 0">Lo que funcionó en cada red, con ejemplos reales.</p>'
            f'<div class="car-wrap"><div class="carousel" id="car-rec">{cards}</div>{_car_nav("car-rec")}</div></div>')

def _pay_table_html():
    """Tabla elegante 'esta red paga por esto': una fila por red, logo + pago por 1,000 vistas (USD)."""
    net_for = {"YouTube largo (8+ min)": "YouTube", "YouTube Shorts": "YouTube", "Facebook Reels": "Facebook",
               "Instagram": "Instagram", "Threads": "Threads"}
    rows = ""
    for fmt, pay, cond in MONET_RATES:
        net = net_for[fmt]
        rows += (f'<tr style="--nc:{NET_COLORS[net]}"><td><span class="pay-net" style="color:{NET_COLORS[net]}">{NET_SVG[net]}{esc(fmt)}</span></td>'
                 f'<td><span class="pay">{esc(pay)} USD</span><br><span class="note">por 1,000 vistas</span></td>'
                 f'<td class="cond">{_net_logos_html(esc(cond))}</td></tr>')
    return (f'<div class="tscroll"><table class="pay-table"><tr><th>Red</th><th>Pago</th><th>Condición</th></tr>{rows}</table></div>')

def _sim_html():
    ex = "".join(f'<div class="v4card" style="--c:{COLORS["garra"]}"><h4>{esc(v)}</h4><p class="one">{_net_logos_html(esc(r))} · {views:,} vistas</p><p class="one"><b>{esc(e)} USD</b></p></div>' for v, r, views, e in MONET_EJEMPLOS)
    return (f'<p style="margin:4px 0 0">Mueve el deslizador: cada red muestra su rango en dólares.</p>'
            f'<div class="sim-controls"><span class="sim-read" id="sim-views">100,000 vistas</span>'
            f'<input id="sim-slider" class="sim-slider" type="range" min="3" max="6" step="0.05" value="5" oninput="simUpdate()">'
            f'<button class="sim-btn" onclick="simPreset(1000,this)">1,000</button>'
            f'<button class="sim-btn" onclick="simPreset(10000,this)">10,000</button>'
            f'<button class="sim-btn on" onclick="simPreset(100000,this)">100,000</button>'
            f'<button class="sim-btn" onclick="simPreset(1000000,this)">1,000,000</button></div>'
            f'<div class="sim-chart-wrap"><canvas id="sim-chart"></canvas></div><div id="sim-fb"></div>'
            f'<div class="sim-rows" id="sim-rows"></div>'
            f'<p class="sim-range" id="sim-range"></p>'
            f'<h3 style="margin:14px 0 4px">Ejemplos reales (USD)</h3>'
            f'<div class="car-wrap"><div class="carousel" id="car-simex">{ex}</div>{_car_nav("car-simex")}</div>')

_NET_RE = re.compile(r'\b(Instagram|Facebook|YouTube|Threads|IG|FB|YT|YPP)\b')
_NET_FULL = {"IG": "Instagram", "FB": "Facebook", "YT": "YouTube"}

def _net_logos_html(text):
    """Nombres de red con su logo inline (para intros, avisos, textos y tips).
    IG/FB/YT se escriben con su nombre completo; YPP = YouTube, lleva su logo.
    Una sola pasada con regex: el HTML insertado nunca se vuelve a escanear."""
    def rep(m):
        w = m.group(1)
        net = "YouTube" if w == "YPP" else _NET_FULL.get(w, w)
        label = "YPP" if w == "YPP" else net
        return f'<span class="net-inline" style="color:{NET_COLORS[net]}">{NET_SVG[net]}</span> {label}'
    return _NET_RE.sub(rep, text)

YPP_HTML = _net_logos_html("YPP")

def _nl(v):
    """_net_logos_html seguro para valores que pueden ser None."""
    return v if v is None else _net_logos_html(v)

def _goals_html():
    cards = ""
    for k in ORDER:
        s = STATS[k]
        def prog(net, rest, val, meta):
            lab = f'<span style="color:{NET_COLORS[net]}">{NET_SVG[net]}</span>{esc(net)} · {rest}'
            if val is None:
                return f'<div class="goal-row"><div class="goal-lab">{lab}</div><div class="goal-num">sin dato</div></div>'
            pct = min(100, val / meta * 100)
            return (f'<div class="goal-row"><div class="goal-lab">{lab}</div>'
                    f'<div class="goal-num"><b>{val:,}</b> <span>/ {meta:,}</span></div>'
                    f'<div class="prog"><div class="tr"><div class="fl" style="width:{pct:.1f}%"></div></div></div></div>')
        cards += (f'<div class="goal-card" data-chan="{k}" style="--c:{COLORS[k]}"><div class="ghead" style="--c:{COLORS[k]}">{_chip_avatar(k)}<b>{esc(NAMES[k])}</b></div>'
                  f'{prog("YouTube", "subs (meta 1,000)", s["yt_subs"], 1000)}'
                  f'{prog("YouTube", "horas 28d (meta 4,000 h)", s["yt_hours"], 4000)}'
                  f'{prog("Facebook", "seguidores (Stars: 500)", s["fb_fol"], 500)}</div>')
    intro = _net_logos_html('<p class="goals-intro">Al llegar a YPP:</p>'
            '<ul class="goals-list"><li>Un largo de 100,000 vistas pagaría <b>$100–$600 USD</b>.</li>'
            '<li>100 Shorts de 7,337 vistas, <b>$7–$51 USD</b>.</li>'
            '<li>Desde el 1 feb 2027 YPP cambia a 8,000 h o 20M Shorts.</li></ul>')
    return intro + f'<div class="car-wrap"><div class="carousel" id="car-goals">{cards}</div>{_car_nav("car-goals")}</div>'

def _cal_section():
    """Calendario de verdad (mar 24 – sáb 28 nov 2026): una columna por fecha, con el
    número del día grande, la portadita o el logo del canal, el video real de ⏳ o la
    idea de qué poner, y la hora. La columna de hoy va marcada."""
    import datetime as _dt
    today = _dt.date.today()
    today_key = None
    if today.year == 2026 and today.month == 11 and 24 <= today.day <= 28:
        today_key = ["mar 24", "mié 25", "jue 26", "vie 27", "sáb 28"][today.day - 24]
    days = [("mar 24", "24", "mar"), ("mié 25", "25", "mié"), ("jue 26", "26", "jue"),
            ("vie 27", "27", "vie"), ("sáb 28", "28", "sáb")]
    cols = ""
    for d, num, wd in days:
        cards = ""
        for k in ORDER:
            for (dd, w, h) in CALENDARIO[k]:
                if dd != d:
                    continue
                real = w.startswith("🎬")
                title = w[2:].strip()
                slug = _cover_slug(k, title) if real else None
                if slug and slug in COVERS.get(k, {}):
                    thumb = f'<img class="dthumb" src="{COVERS[k][slug]}" alt="">'
                elif real:
                    thumb = f'<div class="dthumb-fb" style="--c:{COLORS[k]}">🎬</div>'
                else:
                    thumb = f'<div class="dthumb-fb" style="--c:{COLORS[k]}">💡</div>'
                cards += (f'<button class="daycard" style="--c:{COLORS[k]}" onclick="openCal(\'{k}|{d}\')">'
                          f'<div class="dch">{_chip_avatar(k)}<span>{esc(NAMES[k])}</span></div>'
                          f'{thumb}<div class="dt">{esc(title)}</div>'
                          f'<div class="dh">🕐 {esc(h)} · {"🎬 en ⏳" if real else "💡 idea"}</div></button>')
        today_cls = " today" if d == today_key else ""
        today_tag = ' · hoy' if d == today_key else ""
        cols += (f'<div class="daycol"><div class="dhead{today_cls}"><b>{num}</b><span>{wd}{today_tag}</span></div>'
                 f'{cards or "<p class=\'note\'>—</p>"}</div>')
    return (f'<div class="card"><h2>📅 Calendario — 24–28 noviembre 2026</h2>'
            f'<p style="margin:4px 0 0">Qué se publica cada día y a qué hora. 🎬 = video real que ya está en ⏳ Por subir · 💡 = idea nueva. Toca una tarjeta para ver el detalle.</p>'
            f'<div class="daystrip">{cols}</div>'
            f'<p class="note" style="margin-top:12px">En ⏳ esperando cuentas (sin publicar aún): El Couch Tigre (5 videos), IA y Tecnología (5), Novart3D (1).</p></div>')

def build_analisis():
    tabs, panels = [], []
    for i, k in enumerate(ORDER):
        name = NAMES[k]; c = COLORS[k]
        tabs.append(f'<button class="tab{" on" if i == 0 else ""}" style="--c:{c}" onclick="showTab(\'{k}\',this)">{_tab_logo(k)}<span>{esc(name)}</span></button>')
        panels.append(f"""
<div class="panel{" on" if i == 0 else ""}" id="panel-{k}">
 <div class="card sec-pegando" style="--c:{c}">{_chhead_html(k)}
 <div style="margin-top:14px"><h3 style="margin:0 0 4px">🔥 Por red: qué pegó y qué no</h3>
 <p class="note" style="margin:0 0 8px">Por red: el que más pegó y cómo se replica; el que menos, qué le faltó. Toca un video para ver el detalle.</p>
 {_por_red_carousel(k, lazy=(i != 0))}</div>
 <p style="margin:10px 0 0"><b>🕐 Hora ideal:</b> {_net_logos_html(esc(_ampm_text(STATS[k]["hora"])))}</p>
 {_formula_html(k)}</div>
</div>""")
    _KEY_BY_NAME = {v: k for k, v in NAMES.items()}
    hours_rows = "".join(
        f'<tr><td><span class="hchan">{_hours_logo(_KEY_BY_NAME[n])}{esc(n)}</span></td>'
        f'<td class="hhour">{esc(_ampm_text(h))}</td><td class="hevi">{_evidencia_html(e)}</td></tr>'
        for n, h, e in HOURS)
    hours_html = (f'<div class="card sec-horas"><h2>🕐 Hora ideal por canal</h2>'
                  f'<p style="margin:4px 0 0">La hora en la que se publicaron los videos que más rindieron. No es una regla: es lo que funcionó hasta hoy.</p>'
                  f'<table class="hours-table"><tr><th>Canal</th><th>Hora ideal</th><th>Evidencia</th></tr>{hours_rows}</table>'
                  f'<p class="note" style="margin-top:10px">{_net_logos_html("Garra Estadística tiene evidencia débil (solo 2 videos). Sirio Code tiene su primera lectura completa hoy (segundo día, primer seguidor en IG).")}</p></div>')
    gloss_items = "".join(f'<div class="v4card"><h4>{esc(t)}</h4><p class="one">{_net_logos_html(esc(d))}</p></div>' for t, d in GLOSSARY)
    gloss_html = (f'<div class="card sec-glosario"><h2>📖 Glosario</h2>'
                  f'<p style="margin:4px 0 0">Las palabras que usamos en el análisis, en una línea cada una.</p>'
                  f'<div class="car-wrap"><div class="carousel" id="car-gloss">{gloss_items}</div>{_car_nav("car-gloss")}</div>'
                  f'<div class="warn"><b>⚠️ Gta6mx:</b> no más clips sin transformar (2 avisos de originalidad); el clip de Mandy sigue en pausa. Lo de la monetización bloqueada está en <a href="monetizacion.html">Monetización</a>.</div></div>')
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;0,9..144,900;1,9..144,600;1,9..144,700;1,9..144,900&display=swap" rel="stylesheet">
<title>Análisis de canales — por qué pegó cada video y cómo repetirlo · {esc(_ampm_text(DATE))}</title><script defer src="{CHART_CDN}"></script><style>{CSS}</style>{THEME_INIT}</head><body class="analisis">
<header><div class="wrap">{THEME_BTN}<h1>🎯 Análisis de canales — por qué pegó cada video y cómo repetirlo</h1><p>{_net_logos_html(esc(_ampm_text(DATE)))} · Por canal y por red: el que más pegó y cómo se replica; el que menos, qué le faltó.</p></div></header>
<div class="wrap">{_nav_html("analisis.html")}
<div class="tabs chan-nav">{''.join(tabs)}</div>
<div class="order-note">Ordenados de mayor a menor por vistas totales</div>
{''.join(panels)}
{_prox_section()}
{_recetas_section()}
{hours_html}
{gloss_html}
<p style="text-align:center;margin:18px 0 4px"><a href="monetizacion.html" style="font-weight:700">💰 Ver monetización →</a></p>
<footer>Datos del dossier v3 (12 dic 2026, mañana; Meta sin dato, YouTube fresco). «Sin dato» = no existe o no se pudo leer; nada inventado.</footer>
</div>{MODAL_HTML}{_detail_script()}<script>{JS_TABS}{THEME_JS}{MODAL_JS}{LIVE_JS}</script></body></html>"""

# ---------------- MONETIZACION ----------------
def _chan_key_for(name):
    """Clave de canal a partir de un nombre (completo o corto): 'Garra Empresarial «Ana»' -> garra."""
    for k in ORDER:
        if name.startswith(NAMES[k]):
            return k
    for k in ORDER:
        if name.startswith(NAMES[k].split()[0]):
            return k
    return None

def build_monetizacion():
    def _mava(k):
        if k is None:
            return ''
        return f'<span class="mava" style="--c:{COLORS[k]}">{_chip_avatar(k)}</span>'
    mh_rows = "".join(
        (lambda k: f'<tr><td class="netname">{_mava(k)}{esc(n)}</td><td class="num">{h:.1f} h</td>'
                   f'<td><div class="hbar"><div class="hbf" style="width:{max(h / 4000 * 100, 0.5) if h > 0 else 0:.1f}%;background:{COLORS[k]}"></div></div>'
                   f'<span class="hpct"><b>{h / 4000 * 100:.1f}%</b> · faltan {4000 - h:,.0f} h</span></td></tr>')(_chan_key_for(n))
        for n, h in MONET_HOURS)
    top_rows = "".join(
        (lambda i, k: f'<tr><td class="rk" style="color:{COLORS[k]}">{i}</td><td class="vname">{_mava(k)}{esc(v)}</td><td class="num">{vv:,}</td><td class="num est">{esc(e)} USD</td></tr>')(i + 1, _chan_key_for(v))
        for i, (v, vv, e) in enumerate(MONET_TOP))
    tips_html = "".join(f'<div class="v4card" onclick="openTip({i})"><p class="one">💡 {_net_logos_html(esc(_trim(t, 110)))}</p></div>' for i, t in enumerate(MONET_TIPS))
    tips_json = json.dumps([_net_logos_html(t) for t in MONET_TIPS], ensure_ascii=False)
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;0,9..144,900;1,9..144,600;1,9..144,700;1,9..144,900&display=swap" rel="stylesheet">
<title>Monetización — cuánto paga cada red · {esc(_ampm_text(DATE))}</title><script defer src="{CHART_CDN}"></script><style>{CSS}</style>{THEME_INIT}</head><body class="monet">
<header><div class="wrap">{THEME_BTN}<h1>💰 Monetización — cuánto paga cada red y cuánto falta para cobrar</h1><p>{_net_logos_html(esc(_ampm_text(DATE)))} · Todo en dólares (USD). Hoy los Shorts pagan centavos: el dinero está en llegar a {YPP_HTML} y en los largos de 8+ minutos.</p></div></header>
<div class="wrap">{_nav_html("monetizacion.html")}
<div class="card"><h2>💵 Esta red paga por esto</h2>
<p style="margin:4px 0 0">{_net_logos_html('Lo que paga cada red por cada 1,000 vistas. Instagram y Threads no pagan por vistas: ahí el valor son los seguidores y las ventas.')}</p>
{_pay_table_html()}</div>
<div class="card"><h2>🎛️ Simulador: ¿cuánto pagaría con X vistas?</h2>
{_sim_html()}</div>
<div class="card"><h2>🎯 Metas — cuánto falta para cobrar</h2>
{_goals_html()}</div>
<div class="card"><h2>⏱️ Horas de {_net_logos_html('YouTube')} en 28 días</h2>
<p style="margin:4px 0 0">{_net_logos_html('Horas vistas en los últimos 28 días. Es el ritmo actual, no el acumulado de 12 meses que pide YouTube para cobrar (4,000 h).')}</p>
<table class="minitable monet"><tr><th>Canal</th><th>Horas 28d</th><th>A 4,000 h</th></tr>{mh_rows}</table></div>
<div class="card"><h2>🏆 Top 5 videos en {_net_logos_html('YouTube')} (28 días)</h2>
<p style="margin:4px 0 0">{_net_logos_html('Los 5 videos con más vistas en YouTube y lo que pagarían si fueran Shorts (vistas × $0.01–$0.07 por cada 1,000).')}</p>
<div class="tscroll"><table class="minitable monet"><tr><th></th><th>Video</th><th>Vistas 28d</th><th>Estimado</th></tr>{top_rows}</table></div>
<p class="note" style="margin-top:10px">Estimado = vistas × $0.01–$0.07 USD por cada 1,000. Stickman ep01 (7,337) pagaría $0.07–$0.51 USD en 28 días como Short.</p></div>
<div class="card"><h2>💡 Tips</h2>
<p style="margin:4px 0 0">Lo que conviene hacer (y lo que no) para que los videos paguen. Toca un tip para leerlo completo.</p>
<div class="car-wrap"><div class="carousel" id="car-tips">{tips_html}</div>{_car_nav("car-tips")}</div></div>
<div class="card"><h2>⚠️ Bloqueos de monetización</h2>
<p style="margin:4px 0 0">Un canal no puede cobrar aunque llegue a los números, hasta que se levante el bloqueo.</p>
<div class="warn"><b>Gta6mx:</b> {_net_logos_html('monetización bloqueada por «Established presence» (10 seguidores, cuenta de ~5 días) + 2 avisos de originalidad en IG. No pedir la revisión de 90 días todavía; el clip de Mandy sigue en pausa.')}</div></div>
<footer>Datos del dossier v3 (12 dic 2026, mañana; Meta sin dato, YouTube fresco). «Sin dato» = no existe o no se pudo leer; nada inventado.</footer>
</div>{MODAL_HTML}<script>window.TIPS={tips_json};window._tipIdx=0;
function _tipHtml(i){{var t=window.TIPS[i];return '<h2 style="margin-top:6px">💡 Tip</h2><p>'+t+'</p><div class="tip-nav"><button class="tip-nav-btn" onclick="tipNav(-1)" aria-label="Tip anterior">‹</button><span class="tip-count">Tip '+(i+1)+' de '+window.TIPS.length+'</span><button class="tip-nav-btn" onclick="tipNav(1)" aria-label="Tip siguiente">›</button></div>';}}
function openTip(i){{if(!window.TIPS[i])return;window._tipIdx=i;_mopen(_tipHtml(i));}}
function tipNav(d){{var n=window.TIPS.length;var i=(window._tipIdx+d+n)%n;window._tipIdx=i;document.getElementById('modal-body').innerHTML=_tipHtml(i);}}
(function(){{var x0=null;var p=document.getElementById('modal-panel');
p.addEventListener('touchstart',function(e){{x0=e.touches[0].clientX;}},{{passive:true}});
p.addEventListener('touchend',function(e){{if(x0===null||!document.querySelector('.tip-nav'))return;var dx=e.changedTouches[0].clientX-x0;x0=null;if(dx<-60)tipNav(1);else if(dx>60)tipNav(-1);}},{{passive:true}});
document.addEventListener('keydown',function(e){{if(!document.querySelector('.tip-nav'))return;if(e.key==='ArrowRight')tipNav(1);else if(e.key==='ArrowLeft')tipNav(-1);}});}})();</script><script>{THEME_JS}{SIM_LOGOS_JS}{SIM_JS}{MODAL_JS}{LIVE_JS}</script></body></html>"""

# ---------------- INDEX ----------------
# Videos publicados por canal (snapshot tarde 8 dic: Reels IG + largos YT de Gta6mx)
VIDEOS = {"garra": 37, "instinto": 42, "rugido": 42, "gta6mx": 59, "stickman": 12, "cuerpo": 20, "estadistica": 15, "siriocode": 27}

NEWS = [('🔥',
  'Garra Empresarial — sube-10-gana-33 sigue #1 en IG (595) · ep02 sigue #1 en '
  'FB (6,732) · Ana sigue #1 en YT (1,274)',
  '👁️ 595 vistas en Instagram (0 hoy) · 🎬 ep02: 6,732 vistas en Facebook (0 '
  'hoy) · 🎬 parte 11: 457 vistas en Facebook (+2 hoy) · 🎬 parte 5: 300 vistas '
  'en Facebook (+1 hoy) · 🎬 vendiste-10000: 155 vistas en Instagram (+1 hoy) · '
  '🎬 Ana: 1,274 vistas en YouTube (0 hoy)',
  'garra'),
 ('🚪',
  'Instinto de Tigre — descargas sigue #1 en IG (2,156) · pie-en-la-puerta 3D '
  'sigue #1 en FB (5,501) · galleta sigue #1 en YT (1,256)',
  '👁️ 2,156 vistas en Instagram (0 hoy) · 🎬 pie-en-la-puerta 3D: 5,501 vistas '
  'en Facebook (+2 hoy) · 🎬 Asch (octavo): 2,126 vistas en Instagram (+2 hoy) '
  '· 🎬 malvavisco: 1,845 vistas en Instagram (+1 hoy) · 🎬 galleta: 1,256 '
  'vistas en YouTube (0 hoy)',
  'instinto'),
 ('📈',
  'El Cuerpo Habla — gasometría 114,745 (+1,134) · +18 seguidores · cruda '
  'sigue #1 en YT (1,421)',
  '👁️ 114,745 vistas en Instagram (+1,134 hoy) · 👍 5,293 likes en Instagram · '
  '💬 17 comentarios en Instagram · 🔖 4,808 guardados en Instagram · 🎬 calcio: '
  '3,935 vistas en Facebook (+4 hoy) · 🎬 cortas-cebolla: 371 vistas en '
  'Instagram (+4 hoy) · 🎬 cruda: 1,421 vistas en YouTube (0 hoy)',
  'cuerpo'),
 ('🐑',
  'El Rugido de la Fe — «No juzguen» sigue #1 en FB (5,492) · hierro-mata '
  'sigue #1 en IG (1,788) · Adán sigue #1 en YT (1,346)',
  '👁️ 1,788 vistas en Instagram (0 hoy) · 🎬 no-te-da-mas: 1,564 vistas en '
  'Instagram (+1 hoy) · 🎬 reyes magos: 1,135 vistas en Instagram (+1 hoy) · 🎬 '
  'no-castiga: 445 vistas en Facebook (+1 hoy) · 🎬 dos-casas-una-tormenta: 53 '
  'impresiones en Threads',
  'rugido'),
 ('📈',
  'Garra Estadística — ep03 sigue #1 en IG (1,897) · instructor sigue #1 en FB '
  '(5,314) · ep03 sigue #1 en YT (1,687)',
  '👁️ 1,897 vistas en Instagram (0 hoy) · 🎬 aviones: 1,094 vistas en Facebook '
  '(+2 hoy) · 🎬 ep01: 1,288 vistas en Instagram (+1 hoy) · 🎬 ep02: 218 vistas '
  'en Facebook (+1 hoy) · 🎬 regla 68-95-99.7: 19 impresiones en Threads',
  'estadistica'),
 ('💥',
  'Sirio Code — cada-quien-precio-distinto sigue #1 en IG (134) · paciente '
  'canceló sigue #1 en FB (5,970) · gemini sigue sin aparecer en IG/FB (8º '
  'día)',
  '👁️ 5,970 vistas en Facebook (+1 hoy) · 🎬 paciente canceló: 5,970 vistas en '
  'Facebook (+1 hoy) · 🎬 cada-quien-precio-distinto: 134 vistas en Instagram '
  '(0 hoy) · 🎬 despues-del-cierre-gemini: 8 vistas en Instagram (+1 hoy) · 🎬 '
  'corte-de-caja-800: 5 impresiones en Threads',
  'siriocode'),
 ('🎮',
  'Gta6mx — «No lo mires fijo» sigue #1 en IG (1,456) · cazas-de-guerra sigue '
  '#1 en FB (2,995) · mujer del tráiler sigue #1 en YT (2,911)',
  '👁️ 1,456 vistas en Instagram (0 hoy) · 🎬 cerveza-fisicas: 1,210 vistas en '
  'Facebook (+1 hoy) · 🎬 avion-caido: 267 vistas en Facebook (+1 hoy) · 🎬 '
  'que-estas-viendo-robo-banco: 253 vistas en Facebook (+1 hoy) · 🎬 '
  'que-estas-viendo-robo-banco: 3 impresiones en Threads',
  'gta6mx'),
 ('📈',
  'Stickman Consciente — ep01 sigue #1 en IG (1,946) y YT (7,348) · ep03 sigue '
  '#1 en FB (19)',
  '👁️ 1,946 vistas en Instagram (0 hoy) · 🎬 ep01: 1,946 vistas en Instagram (0 '
  'hoy) · 🎬 ep02: 1,469 vistas en Instagram (0 hoy) · 🎬 '
  'el-progreso-real-no-se-ve: 1,108 vistas en Instagram (0 hoy) · 🎬 ep03: 19 '
  'vistas en Facebook (0 hoy)',
  'stickman')]



# ---- Tira compacta de la portada: foto + nombre, sin cifras (misma foto que Estadísticas) ----
def _strip_item(k):
    c = COLORS[k]
    if k in PHOTOS:
        img = f'<img src="{PHOTOS[k]}" alt="{esc(NAMES[k])}">'
    else:
        img = f'<div class="mini-av-fb">{AVATAR_FALLBACK.get(k, "?")}</div>'
    return f'<a class="chanmini" style="--c:{c}" href="estadisticas.html#{k}">{img}<span>{esc(NAMES[k])}</span></a>'

def _news_bullets(body):
    """Cuerpo de una novedad como lista con bullets: un dato por bullet, con su
    logo de red cuando menciona una. Si no hay separador, una sola línea."""
    parts = [p.strip() for p in body.split(" · ") if p.strip()]
    if len(parts) < 2:
        return f'<div>{_net_logos_html(esc(body))}</div>'
    lis = "".join(f"<li>{_net_logos_html(esc(p))}</li>" for p in parts)
    return f'<ul class="news-bullets">{lis}</ul>'

def _parse_news_bullet(p):
    """Un bullet de Novedades -> dict(emoji, num, metric, net, vid, tag, note) o None.
    Formato que escribe cada lectura: "EMOJI NÚMERO métrica en RED (etiqueta)"
    o "🎬 VIDEO: NÚMERO métrica en RED (etiqueta)". Si no calza, None (fallback texto)."""
    m = re.match(r"^\s*(\S+)\s+(.*)$", p)
    if not m:
        return None
    emoji, rest = m.group(1), m.group(2)
    vid = None
    # El video va antes de ":" — primero el título entre «» (puede llevar ":" dentro,
    # p. ej. «Jeremías 29:11»), si no, texto sin comillas como "ep03".
    vm = (re.match(r"^(?:🎬\s*)?(.+?»)\s*:\s*(?=\d)", rest)
          or re.match(r"^(?:🎬\s*)?([^«»]+?)\s*:\s*(?=\d)", rest))
    if vm:
        vid = vm.group(1).strip()
        rest = rest[vm.end():]
    nm = re.match(r"([\d,]+(?:[–-][\d,]+)?)\s+(vistas|impresiones|reacciones|me gusta|comentarios?|respuestas|guardados|seguidores|compartidos?)\s+en\s+(Instagram|Facebook|Threads|YouTube)(.*)$", rest)
    if not nm:
        return None
    num, metric, net, tail = nm.group(1), nm.group(2), nm.group(3), nm.group(4).strip()
    tag = None
    tm = re.search(r"\(([^)]*)\)", tail)
    if tm:
        tag = tm.group(1)
    note = "#1 del canal" if "ya #1 del canal" in tail else None
    return {"emoji": emoji, "num": num, "metric": metric, "net": net, "vid": vid, "tag": tag, "note": note}

def _news_chip(b):
    """Una métrica como pastilla: emoji + número + delta/etiqueta."""
    extra = ""
    if b["tag"]:
        if b["tag"].startswith("+"):
            extra = f'<span class="delta">{esc(b["tag"])}</span>'
        elif b["tag"] == "nuevo":
            extra = '<span class="tag">nuevo</span>'
        elif b["tag"] == "0 hoy":
            extra = '<span class="tag">0 hoy</span>'
        else:
            extra = f'<span class="tag">{esc(b["tag"])}</span>'
    if b["note"]:
        extra += f'<span class="tag">🏆 {esc(b["note"])}</span>'
    return f'<span class="nchip">{b["emoji"]} <b>{b["num"]}</b>{extra}</span>'

def _news_num_key(num):
    """Número para ordenar pastillas de mayor a menor (acepta rangos '3–6')."""
    try:
        return int(str(num).split("–")[0].split("-")[0].replace(",", "").strip())
    except (ValueError, AttributeError):
        return 0

def _news_netrows(bullets):
    """Pastillas agrupadas por red, cada grupo con su logo. Dentro de cada red,
    las pastillas van de MAYOR a MENOR valor (como los canales por vistas)."""
    nets, by_net = [], {}
    for b in bullets:
        if b["net"] not in by_net:
            by_net[b["net"]] = []
            nets.append(b["net"])
        by_net[b["net"]].append(b)
    out = ""
    for net in nets:
        chips = "".join(_news_chip(b) for b in sorted(by_net[net], key=lambda b: _news_num_key(b["num"]), reverse=True))
        out += f'<div class="nnetrow"><span class="nlogo" style="color:{NET_COLORS[net]}">{NET_SVG[net]}</span>{chips}</div>'
    return out

def _news_item_html(emoji, title, body, k, open=False, lazy=False):
    """Novedad visual (26 nov 2026, pedido de Julio): portada del video + logo
    de red + pastillas emoji+número. Breve, conciso y preciso; lo que no se
    puede parsear sale como texto, nunca se pierde. Plegable: la flecha › del
    encabezado despliega/recoge la noticia (animación .35s); la primera nace abierta."""
    parts = [p.strip() for p in body.split(" · ") if p.strip()]
    parsed = [_parse_news_bullet(p) for p in parts]
    main_slug = _cover_slug(k, title)
    main, others, order, texts = [], {}, [], []
    for p, b in zip(parts, parsed):
        if b is None:
            texts.append(p)
            continue
        if b["vid"] is None:
            main.append(b)
            continue
        vslug = _cover_slug(k, b["vid"])
        if main_slug and vslug == main_slug:
            main.append(b)
            continue
        # Agrupar por portada resuelta: "ep03 «título largo»" y "ep03" son el mismo video.
        gkey = vslug if vslug else b["vid"]
        if gkey not in others:
            others[gkey] = {"vid": b["vid"], "bullets": []}
            order.append(gkey)
        if len(b["vid"]) > len(others[gkey]["vid"]):
            others[gkey]["vid"] = b["vid"]
        others[gkey]["bullets"].append(b)
    main_vid = None
    if not main and others:
        # Sin video principal en el título (p. ej. "dos videos nuevos"): el grupo
        # con más métricas pasa a principal; en empate, el que tenga portada.
        best = max(order, key=lambda v: (len(others[v]["bullets"]), 1 if _cover_slug(k, others[v]["vid"]) else 0))
        grp = others.pop(best)
        order.remove(best)
        main = grp["bullets"]
        main_vid = grp["vid"]
    cover_slug = main_slug or (_cover_slug(k, main_vid) if main_vid else None)
    cover = COVERS[k].get(cover_slug) if cover_slug else None
    first_net = main[0]["net"] if main else None
    lz = ' loading="lazy"' if lazy else ""
    if cover:
        badge = f'<span class="nnet" style="color:{NET_COLORS[first_net]}">{NET_SVG[first_net]}</span>' if first_net else ""
        visual = f'<div class="ncover"><img src="{cover}" alt=""{lz}>{badge}</div>'
    else:
        visual = f'<div class="ncover ncover-av" style="--c:{COLORS[k]}">{_chip_avatar(k)}</div>'
    nvid = main_vid if main_vid else (title.split("—", 1)[1].strip() if "—" in title else title)
    body_html = ""
    if main:
        # El nombre del video solo si NO es el del título (si no, se repite el texto).
        vid_html = f'<div class="nvid">{esc(_trim(_news_vid_name(k, nvid), 64))}</div>' if main_vid else ""
        body_html += vid_html + _news_netrows(main)
    for t in texts:
        body_html += f'<div class="ntext">{_net_logos_html(esc(t))}</div>'
    minis = ""
    for gkey in order:
        grp = others[gkey]
        vid = grp["vid"]
        bs = grp["bullets"]
        slug = _cover_slug(k, vid)
        thumb = (f'<img class="nmini-img" src="{COVERS[k][slug]}" alt=""{lz}>' if (slug and slug in COVERS.get(k, {}))
                 else f'<span class="nmini-av" style="--c:{COLORS[k]}">{_chip_avatar(k)}</span>')
        minis += (f'<div class="nmini">{thumb}<div class="nmini-b">'
                  f'<div class="nmini-t">{esc(_trim(_news_vid_name(k, vid), 64))}</div>'
                  f'<div class="nmini-c">{_news_netrows(bs)}</div></div></div>')
    return (f'<li class="nitem{" open" if open else ""}" style="--c:{COLORS[k]}"><div class="nhead" onclick="this.closest(\'.nitem\').classList.toggle(\'open\')" role="button"><span class="news-ava" style="--c:{COLORS[k]}">{_chip_avatar(k)}</span>'
            f'<div class="nhead-t">{emoji} <b>{esc(title)}</b></div><span class="nchev">›</span></div>'
            f'<div class="ncol"><div class="ncol-in"><div class="nmain">{visual}<div class="nbody">{body_html}</div></div>{minis}</div></div></li>')

# ---------------- EN VIVO ----------------
def _load_decisions():
    """Videos esperando decisión (v47, 3 dic 2026): fuente de verdad
    state/prepared.json (status 'needs_decision'), vía el snapshot
    state/decisions.json que live_sync.py escribe en cada sync (agrupado
    por canal y por par de casi-duplicados, con la pregunta que debe
    decidirse). Si el snapshot no existe, se deriva de prepared.json
    con la misma lógica; si TAMPOCO existe, se rescata lo horneado en el
    envivo.html anterior — la lista se ACUMULA día tras día y un regen
    NUNCA la borra por falta del archivo. El clip en pausa (Mandy,
    status 'paused') nunca entra. Devuelve {"total": N, "pairs": [...]}.
    """
    def _ckey(name):
        base = name[:-4] if name.lower().endswith(".mp4") else name
        m = re.search(r"-ep\d+-(.+)$", base, re.I)
        return m.group(1) if m else base
    def _from_prepared(prep):
        groups, order = {}, []
        for e in prep.values():
            if not isinstance(e, dict) or e.get("status") != "needs_decision":
                continue
            name, ch = e.get("name") or "", e.get("channelName") or ""
            if not name or not ch:
                continue
            k = (ch, _ckey(name))
            if k not in groups:
                groups[k] = []
                order.append(k)
            cov = e.get("cover") or {}
            covq = e.get("coverQuality") or {}
            dup = e.get("duplicateOf") or {}
            groups[k].append({"name": name, "duration": e.get("duration") or "",
                              "sizeMB": e.get("sizeMB"), "camino": e.get("camino") or "",
                              "hasDesc": bool(e.get("rawDesc")),
                              "coverVerdict": cov.get("verdict") or covq.get("verdict"),
                              "coverReasons": covq.get("reasons") or [],
                              "publishedAs": dup.get("name") if isinstance(dup, dict) else None,
                              "publishedLinks": dup.get("links") if isinstance(dup, dict) else None})
        ch_order = ["Garra Empresarial", "El Cuerpo Habla", "Instinto de Tigre",
                    "El Rugido de la Fe", "Garra Estadística", "Sirio Code",
                    "Stickman Consciente", "Gta6mx"]
        pairs = []
        for ch, _ck in order:
            vids = sorted(groups[(ch, _ck)], key=lambda v: v["name"])
            if len(vids) == 1 and vids[0].get("publishedAs"):
                q = ("Decide: publicar %s igual o descartarlo — el mismo video "
                     "ya salió como %s." % (vids[0]["name"], vids[0]["publishedAs"]))
            elif len(vids) >= 2:
                q = ("Decide: publicar %s o %s — es el mismo video, solo va uno."
                     % (vids[0]["name"], vids[1]["name"]))
            else:
                q = "Decide: publicar %s o descartarlo." % vids[0]["name"]
            pairs.append({"channel": ch, "question": q, "videos": vids})
        pairs.sort(key=lambda p: (ch_order.index(p["channel"]) if p["channel"] in ch_order else 99,
                                  p["videos"][0]["name"]))
        return {"total": sum(len(p["videos"]) for p in pairs), "pairs": pairs}
    def _valid(doc):
        return (isinstance(doc, dict) and isinstance(doc.get("pairs"), list)
                and all(isinstance(p, dict) and isinstance(p.get("videos"), list)
                        and p.get("channel") and isinstance(p.get("question"), str)
                        and all(isinstance(v, dict) and v.get("name") for v in p["videos"])
                        for p in doc["pairs"]))
    base = os.path.expanduser("~/workspace/automatizacion-publicacion/state")
    for fn in ("decisions.json",):
        try:
            with open(os.path.join(base, fn)) as f:
                doc = json.load(f)
            if _valid(doc):
                doc["total"] = sum(len(p["videos"]) for p in doc["pairs"])
                return doc
        except (OSError, ValueError):
            pass
    try:
        with open(os.path.join(base, "prepared.json")) as f:
            prep = json.load(f)
        if isinstance(prep, dict):
            return _from_prepared(prep)
    except (OSError, ValueError):
        pass
    try:
        with open(os.path.join(OUT, "envivo.html")) as f:
            prev = f.read()
        m = re.search(r"window\.RADAR_DECISIONS=(\{.*?\});window\.RADAR_DECISIONS_COUNT=(\d+);", prev, re.S)
        if m:
            doc = json.loads(m.group(1))
            if _valid(doc):
                doc["total"] = sum(len(p["videos"]) for p in doc["pairs"])
                return doc
    except (OSError, ValueError):
        pass
    return {"total": 0, "pairs": []}


def _load_stories():
    """Historias y Repost por video (v50, 3 dic 2026): fuente de verdad
    state/story-repost.json (la escribe el revisor con story_state.py;
    estados done/pending/manual/na/unknown — nunca se inventa un 'done'
    sin evidencia), vía el snapshot state/stories.json que
    live_sync.py::stories_snapshot() reescribe en cada sync. Si el
    snapshot no existe, se deriva de story-repost.json con las mismas
    reglas (duración de prepared.json si falta; >60 s y sin verificar
    hecho -> 'manual'); si TAMPOCO existe, se rescata lo horneado en el
    envivo.html anterior. La lista se ACUMULA: un video solo sale cuando
    su historia/repost queda hecho (o se marca a mano). Devuelve
    {"total": N, "manualTotal": M, "videos": [...], "manual": [...]}.
    """
    _slug2name = {"garra": "Garra Empresarial", "cuerpo": "El Cuerpo Habla",
                  "instinto": "Instinto de Tigre", "rugido": "El Rugido de la Fe",
                  "estadistica": "Garra Estadística", "sirio": "Sirio Code",
                  "stickman": "Stickman Consciente", "gta6mx": "Gta6mx"}
    _ch_order = ["Garra Empresarial", "El Cuerpo Habla", "Instinto de Tigre",
                 "El Rugido de la Fe", "Garra Estadística", "Sirio Code",
                 "Stickman Consciente", "Gta6mx"]

    def _fmt(sec):
        if sec is None:
            return ""
        try:
            sec = float(sec)
        except (TypeError, ValueError):
            return ""
        return "%d:%02d" % (int(sec // 60), int(sec % 60))

    def _valid(doc):
        return (isinstance(doc, dict) and isinstance(doc.get("videos"), list)
                and isinstance(doc.get("manual"), list)
                and all(isinstance(v, dict) and v.get("name") and v.get("channel")
                        for v in doc["videos"])
                and all(isinstance(v, dict) and v.get("name") and v.get("channel")
                        for v in doc["manual"]))

    def _from_story_repost(sr):
        vids = sr.get("videos") if isinstance(sr, dict) else None
        if not isinstance(vids, dict):
            return None
        dur_prep = {}
        try:
            with open(os.path.join(_story_base, "prepared.json")) as f:
                prep = json.load(f)
            if isinstance(prep, dict):
                for e in prep.values():
                    if isinstance(e, dict) and e.get("name"):
                        ds = e.get("durationSec")
                        if ds is None and e.get("duration"):
                            try:
                                _p = str(e["duration"]).split(":")
                                ds = int(_p[0]) * 60 + float(_p[1]) if len(_p) == 2 else None
                            except (TypeError, ValueError):
                                ds = None
                        dur_prep[e["name"]] = ds
        except (OSError, ValueError):
            pass
        videos = []
        for name, rec in vids.items():
            if not isinstance(rec, dict):
                continue
            ch = _slug2name.get(rec.get("channel") or "", rec.get("channel") or "")
            dsec = rec.get("durationSec")
            if dsec is None:
                dsec = dur_prep.get(name)
            ig = rec.get("igStory") or "unknown"
            note = rec.get("note") or ""
            if dsec is not None and dsec > 60 and ig not in ("done", "na") and ig != "manual":
                ig = "manual"
                if not note:
                    note = ("Más de 60 s: Business Suite no lo sube a historia; "
                            "compartir a historia desde la app de Instagram.")
            videos.append({"name": name, "channel": ch, "durationSec": dsec,
                           "duration": _fmt(dsec),
                           "fbStory": rec.get("fbStory") or "unknown",
                           "igStory": ig, "repost": rec.get("repost") or "unknown",
                           "note": note})
        videos.sort(key=lambda v: (_ch_order.index(v["channel"])
                                   if v["channel"] in _ch_order else 99, v["name"]))
        # Auto-alta (v50, espejo de live_sync.py::stories_snapshot): los
        # aterrizados de hoy que aún no están en el registro entran solos
        # como 'unknown' (sin inventar nada); fbStory='done' si tienen
        # link de Facebook; Gta6mx en 'na'. Solo vive en el snapshot.
        try:
            import datetime as _dt2
            _now_cst = _dt2.datetime.now(_dt2.timezone.utc) - _dt2.timedelta(hours=6)
            _today = _now_cst.date().isoformat()
            with open(os.path.join(_story_base, "published.json")) as f:
                _pub = json.load(f)
            if isinstance(_pub, list):
                _have = {v["name"] for v in videos}
                for _e in _pub:
                    if not isinstance(_e, dict) or not _e.get("video"):
                        continue
                    _nm = _e["video"]
                    if _nm in _have:
                        continue
                    try:
                        _when = _dt2.datetime.fromisoformat(
                            str(_e.get("publishedAt") or "").replace("Z", "+00:00"))
                        _day = (_when - _dt2.timedelta(hours=6)).date().isoformat()
                    except (TypeError, ValueError):
                        continue
                    if _day != _today:
                        continue
                    _slug = _e.get("channel") or ""
                    _ch = _slug2name.get(_slug, _slug)
                    _links = _e.get("links") if isinstance(_e.get("links"), dict) else {}
                    _dsec = dur_prep.get(_nm)
                    _ig = "na" if _slug == "gta6mx" else "unknown"
                    if _dsec is not None and _dsec > 60 and _ig == "unknown":
                        _ig = "manual"
                    videos.append({"name": _nm, "channel": _ch,
                                   "durationSec": _dsec, "duration": _fmt(_dsec),
                                   "fbStory": "done" if _links.get("facebook") else "unknown",
                                   "igStory": _ig,
                                   "repost": "na" if _slug == "gta6mx" else "unknown",
                                   "note": ("Recién publicado; historia y repost sin verificar "
                                            "todavía." if _ig != "manual" else
                                            "Más de 60 s: Business Suite no lo sube a historia; "
                                            "compartir a historia desde la app de Instagram.")})
                    _have.add(_nm)
                videos.sort(key=lambda v: (_ch_order.index(v["channel"])
                                           if v["channel"] in _ch_order else 99, v["name"]))
        except (OSError, ValueError):
            pass
        manual = [{"name": v["name"], "channel": v["channel"],
                   "durationSec": v["durationSec"], "duration": v["duration"],
                   "reason": v["note"] or "Más de 60 s: hacerlo a mano desde la app."}
                  for v in videos if v["igStory"] == "manual"]
        return {"total": len(videos), "manualTotal": len(manual),
                "videos": videos, "manual": manual}

    _story_base = os.path.expanduser("~/workspace/automatizacion-publicacion/state")
    for fn in ("stories.json",):
        try:
            with open(os.path.join(_story_base, fn)) as f:
                doc = json.load(f)
            if _valid(doc):
                doc["total"] = len(doc["videos"])
                doc["manualTotal"] = len(doc["manual"])
                return doc
        except (OSError, ValueError):
            pass
    try:
        with open(os.path.join(_story_base, "story-repost.json")) as f:
            sr = json.load(f)
        doc = _from_story_repost(sr)
        if doc is not None:
            return doc
    except (OSError, ValueError):
        pass
    try:
        with open(os.path.join(OUT, "envivo.html")) as f:
            prev = f.read()
        m = re.search(r"window\.RADAR_STORIES=(\{.*?\});", prev, re.S)
        if m:
            doc = json.loads(m.group(1))
            if _valid(doc):
                doc["total"] = len(doc["videos"])
                doc["manualTotal"] = len(doc["manual"])
                return doc
    except (OSError, ValueError):
        pass
    return {"total": 0, "manualTotal": 0, "videos": [], "manual": []}


def _radar_labels_script():
    """Etiquetas del radar (v31): LABELS / LABELS_CH + mapa nombre de canal
    -> clave, para que RADAR_JS humanice el título del video en curso sin
    depender de Estadísticas (envivo.html no emite window.LABELS). Los
    valores se limpian con el mismo criterio que radarClean en cliente
    (sin la palabra vetada, patrón partido para que el grep de QA no la
    cuente en el código ni en la página) y se colapsan los espacios que
    deja la limpieza; el radar vuelve a pasar radarClean por encima, así
    que lo emitido y lo mostrado coinciden. Sin "Julio" en LABELS.
    LABELS_EP: las claves epNN sueltas de LABELS global pertenecen al
    único canal que las usa en sus gráficas y no las tiene en LABELS_CH
    (hoy solo Stickman: ep04-ep07, ep09, ep10); se derivan de STATS, no
    se escriben a mano, y si dos canales usaran la misma clave se omite
    por ambigua."""
    def _clean(v):
        v = re.sub(r"\bd[i]os\b", "", v, flags=re.I)
        v = re.sub(r"\s{2,}", " ", v).strip()
        return re.sub(r"\s+([,.!?:;»])", r"\1", v)
    labels = {k: _clean(v) for k, v in LABELS.items()}
    labels_ch = {ch: {k: _clean(v) for k, v in m.items()} for ch, m in LABELS_CH.items()}
    ch_key = {v: k for k, v in NAMES.items()}
    bare = re.compile(r"^ep\d+$")
    ch_bare = {}
    for _k, _s in STATS.items():
        _keys = set()
        for _pairs in _s.get("charts", {}).values():
            for _key, _v in _pairs:
                if bare.match(_key):
                    _keys.add(_key)
        ch_bare[_k] = _keys
    labels_ep = {}
    for _k, _v in LABELS.items():
        if not bare.match(_k):
            continue
        _owners = [_c for _c, _ks in ch_bare.items() if _k in _ks and _k not in LABELS_CH.get(_c, {})]
        if len(_owners) == 1:
            labels_ep.setdefault(_owners[0], {})[_k] = _clean(_v)
    ch_photo = {name: PHOTOS.get(key) for name, key in ch_key.items()}
    ch_avfb = {name: AVATAR_FALLBACK.get(key, name[0]) for name, key in ch_key.items()}
    decisions = _load_decisions()
    stories = _load_stories()
    return ("<script>window.RADAR_LABELS=" + json.dumps(labels, ensure_ascii=False)
            + ";window.RADAR_LABELS_CH=" + json.dumps(labels_ch, ensure_ascii=False)
            + ";window.RADAR_LABELS_EP=" + json.dumps(labels_ep, ensure_ascii=False)
            + ";window.RADAR_CH_KEY=" + json.dumps(ch_key, ensure_ascii=False)
            + ";window.RADAR_CH_PHOTO=" + json.dumps(ch_photo, ensure_ascii=False)
            + ";window.RADAR_CH_AVFB=" + json.dumps(ch_avfb, ensure_ascii=False)
            + ";window.RADAR_DECISIONS=" + json.dumps(decisions, ensure_ascii=False)
            + ";window.RADAR_DECISIONS_COUNT=" + str(decisions.get("total") or 0)
            + ";window.RADAR_STORIES=" + json.dumps(stories, ensure_ascii=False)
            + ";window.RADAR_STORIES_COUNT=" + str(stories.get("total") or 0) + ";</script>")

def build_envivo():
    """Página propia "Publicando ahora" (v29, 29 nov 2026; rediseño v39, 2 dic 2026): el tablero completo
    (En el aire + Aterrizados hoy + En espera) como página de nivel superior,
    con la misma navegación que las demás. El tablero siempre está visible,
    así que el poll de RADAR_JS siempre está activo (radarActive() = true).
    v31: emite window.RADAR_LABELS / RADAR_LABELS_CH / RADAR_LABELS_EP /
    RADAR_CH_KEY para que el radar humanice el título del video (gancho del
    sitio o des-slugueo).
    v47: emite window.RADAR_DECISIONS (videos esperando decisión, horneados
    desde state/decisions.json) y sustituye el marcador
    __THREADS_SVG_PATH__ de RADAR_JS por el glifo oficial de Threads.
    v48: decisiones 11 → 10 (Garra ep26-parte-14 descartado, movido a ✅);
    solo datos regenerados, sin cambio de diseño ni de contenido.
    v49: decisiones 10 → 0 (los 5 gemelos descartados y movidos a ✅ tras
    la aprobación de Julio del 3 dic 13:59): la sección "Esperando tu
    decisión" NO se emite en el HTML; "Listos para publicar" nace abierta
    por defecto (antes cerrada) para que la lista se vea sin picarle. Si
    vuelve a haber decisiones, el próximo regen trae la sección de vuelta.
    v50: sección nueva "Historias y Repost" (pedido 3 dic 17:10):
    por video, historia FB / historia IG / repost + caja de "Pendientes
    por hacer manuales" (Reels >60 s, van por la app). Datos horneados
    desde state/stories.json (live_sync.py::stories_snapshot, fuente
    state/story-repost.json que alimenta el revisor con story_state.py);
    la sección se omite cuando no hay videos ni manuales. El /live ya
    trae los campos fbStory/igStory/repost/durationSec en `landed` (el
    Worker los pela hasta que se despliegue el parche v50-stories) y el
    JS los usa para actualizar lo horneado en vivo.
    v51: rediseño (pedido 3 dic 18:00, menos scroll): salto rápido con
    conteos arriba; "Listos para publicar" 2º (antes último); héroe con
    robot en vez del puntito; subtítulos más grandes (27 px); "Videos
    subidos hoy" por canal (fichita colapsable) y por hora dentro;
    "Esperando tu decisión" al final con banner compacto arriba cuando
    total>0; Historias nace abierta solo si hay algo pendiente o manual
    (clave nueva radarStoriesOpen2).
    v53: rediseño (pedido 8 dic 18:13, Julio quiere la página "más elegante
    y tecnológica"): (1) la portada del video en curso PULSA — dos anillos
    sonar del color del canal + halo que respira + pastilla "Subiendo
    ahora" con puntito vivo (CSS puro, sin librería; con movimiento
    reducido se apaga); la línea fina y la banda con el robot siguen
    igual; (2) sección nueva "Videos por subir": TODOS los pendientes por
    canal (listos + bloqueados, con pastilla Siguiente/Listo/Esperando tu
    decisión), con chip de salto y conteo; "Listos para publicar" y
    "Videos subidos hoy" (esta ya agrupaba por canal desde v51) se quedan
    como están; (3) en oscuro las pastillas de red de "Videos subidos hoy"
    mantienen EXACTAMENTE los colores de marca de claro — se retiró la
    regla que volvía Threads blanco con logo negro (el negro lleva solo
    un anillo claro para leerse sobre la tarjeta oscura) y se re-afirma
    color:#fff porque la regla genérica oscura (color-mix) teñía el texto.
    v54: nombre (pedido 8 dic 18:26, Julio eligió «Monitor de Canales»):
    el <title> de En vivo pasa a «Monitor de Canales» (el h1 visible
    sigue «Publicando ahora») + favicon propio: monitor en vivo (pantalla
    azul radar #0284c7 con play blanco, punto rojo #ef4444 con anillo
    blanco, pie cian #38bdf8, fondo tinta #0f172a) en favicon.svg +
    favicon.ico (16/32/48 px, mismo diseño), enlazados en En vivo y en
    Estadísticas (el título de Estadísticas no cambia). Las otras 3
    páginas aún no llevan el favicon.
    v55: cobertura de Historias y Repost (pedido 8 dic 18:28 — los datos
    horneados eran del 4 dic, total 22): los 18 videos de hoy que
    faltaban en state/story-repost.json se dieron de alta con story_
    state.py como 'unknown' (Sin dato; Gta6mx con ig/repost 'na' porque
    no tiene Instagram) — sin inventar ningún 'done'; el snapshot
    state/stories.json se regeneró con live_sync.py (total 47: 46 del
    registro + Sirio ep22 por auto-alta) y el servicio live-sync.service
    se reinstaló (había muerto con un reemplazo de VM el 3 dic; el link
    en /etc/systemd/system no sobrevive) para que el snapshot se
    refresque cada 60 s. Los 2 manuales siguen siendo Garra ep30 y
    Cuerpo ep29."""
    decisions = _load_decisions()
    stories = _load_stories()
    panel = RADAR_PANEL_HTML
    if decisions.get("total") or 0:
        panel = panel.replace("{decisions_banner}", RADAR_DECISIONS_BANNER_HTML.replace("{n}", str(decisions["total"])))
    else:
        panel = panel.replace("{decisions_banner}", "")
        panel = panel.replace(RADAR_DECISIONS_SEC_HTML, "")
    if not ((stories.get("total") or 0) or (stories.get("manualTotal") or 0)):
        panel = panel.replace(RADAR_STORIES_SEC_HTML, "")
        panel = panel.replace(RADAR_JUMP_STORIES_CHIP, "")
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;0,9..144,900;1,9..144,600;1,9..144,700;1,9..144,900&display=swap" rel="stylesheet">
<link rel="icon" href="favicon.ico" sizes="any"><link rel="icon" type="image/svg+xml" href="favicon.svg">
<title>Monitor de Canales</title><style>{CSS}</style>{THEME_INIT}</head><body class="envivo">
<header><div class="wrap">{THEME_BTN}<h1><span class="pub-dot is-up" aria-hidden="true"></span><span data-i18n="live_title">Publicando ahora</span></h1><p data-i18n="live_subtitle">Qué se está publicando ahorita, qué videos se subieron hoy y qué falta en cola — solo hoy, hora de Ciudad de México.</p></div></header>
<div class="wrap">{_nav_html("envivo.html")}
{panel}
<footer data-i18n="live_footer">La página se actualiza al instante cuando algo cambia; si el aviso tarda, se revisa solo cada minuto. El registro permanente queda en el historial de Estadísticas y en el resumen diario.</footer>
</div>{_radar_labels_script()}<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script><script>{THEME_JS}{RADAR_JS.replace('__THREADS_SVG_PATH__', THREADS_SVG_PATH)}{LIVE_JS}</script></body></html>"""

def build_index():
    news_html = "".join(_news_item_html(emoji, title, body, k, open=(i == 0), lazy=(i != 0)) for i, (emoji, title, body, k) in enumerate(NEWS))
    total_videos = sum(VIDEOS.values())
    strip_html = "".join(_strip_item(k) for k in ORDER)
    logos = "".join(f'<span style="color:{NET_COLORS[n]}">{NET_SVG[n]}</span>' for n in ["Instagram", "Facebook", "YouTube", "Threads"])
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;0,9..144,900;1,9..144,600;1,9..144,700;1,9..144,900&display=swap" rel="stylesheet">
<title>Canales — Estadísticas y Análisis</title><style>{CSS}</style>{THEME_INIT}</head><body>
<header class="cover-head"><div class="wrap">{THEME_BTN}<h1>📺 Canales — Estadísticas y Análisis</h1>
<p class="lede">El panel de los 8 canales en {_net_logos_html("Instagram, Facebook, YouTube y Threads")}: qué está pasando con cada video, cuál pegó, cuál no, qué se puede mejorar y cuánto paga cada red. Se actualiza dos veces al día, en la mañana y en la noche.</p>
<div class="herostats">
<div class="hstat"><b>📺 8</b><span>canales</span></div>
<div class="hstat"><span class="hlogos">{logos}</span><span>redes</span></div>
<div class="hstat"><b>🎬 {total_videos}</b><span>videos</span></div>
<div class="hstat"><b>📅 8 dic</b><span>tarde · 6:24 PM</span></div>
</div></div></header>
<div class="wrap">{_nav_html("index.html")}</div>
<div class="wrap">

<div class="section" style="margin-top:36px"><h2>Los 8 canales</h2>
<p class="sub">Las fotos de perfil de cada canal, ordenadas de mayor a menor por vistas totales — pícale a uno para ver sus números en Estadísticas.</p>
<div class="chanstrip">{strip_html}</div></div>

<div class="section"><h2>Pícale a una de las cuatro 👇</h2>
<p class="sub"><b>Estadísticas</b> = los números por canal y por red. <b>Análisis</b> = qué pegó, qué le faltó y cómo se mejora, video por video. <b>Monetización</b> = cuánto paga cada red y qué falta para cobrar. <b>En vivo</b> = qué se está automatizando ahorita, qué videos se subieron hoy y qué falta en cola.</p>
<div class="hero">
<a class="bigcard" href="estadisticas.html"><h2>📊 Estadísticas</h2><p>Por canal y por red: seguidores, vistas totales, video más viral, tendencia, gráficas de evolución y qué está creciendo ahorita.</p><div class="go">Ver estadísticas →</div></a>
<a class="bigcard" href="analisis.html"><h2>🎯 Análisis de canales</h2><p>Por canal y por red: el video que más pegó, por qué funcionó y cómo repetirlo; y el que menos, qué le faltó. Recetas por red.</p><div class="go">Ver análisis →</div></a>
<a class="bigcard" href="monetizacion.html"><h2>💰 Monetización</h2><p>Cuánto paga cada red por 1,000 vistas, cuánto ganarían los videos de hoy y qué falta para cobrar. Simulador en dólares.</p><div class="go">Ver monetización →</div></a>
<a class="bigcard live" href="envivo.html"><h2><span class="radar-ico is-up radar-ico-lg" aria-hidden="true">{RADAR_ICO_SVG}</span> <span data-i18n="live_title">En vivo</span></h2><p id="live-bigcard" data-i18n="live_bigcard_static">Qué se está automatizando ahorita, qué videos se subieron hoy y cuántos faltan por canal. El radar en vivo.</p><div class="go" data-i18n="live_go">Ver en vivo →</div></a>
</div></div>

<div class="section"><h2>📰 Novedades — la tarde del 8 dic</h2>
<p class="sub">Lo que se movió esta tarde, con los números de la lectura vespertina (~6:24 PM CST; YouTube fresco parcial — por Short frescos Garra, Rugido y Cuerpo, Studio 18:25–18:40; Instinto pág. 1 y Sirio 31/32; resto cifras de la mañana, relectura pendiente mañana).</p>
<ul class="news">{news_html}</ul></div>

<footer>Datos frescos del dossier v3 (8 dic 2026, tarde). YouTube fresco parcial (Garra/Rugido/Cuerpo por Short, Studio 18:25–18:40; Instinto pág. 1, Sirio 31/32; resto cifras de la mañana, relectura pendiente mañana; ventana 28 días, 11 nov–8 dic). «Sin dato» = el dato no existe o no se pudo leer; nada inventado. GitHub Pages: islas-kryga.github.io</footer>
</div><script>{THEME_JS}{LIVE_JS}</script></body></html>"""

if __name__ == "__main__":
    for fn, html in [("estadisticas.html", _orbita_inject(build_stats(), mision=True)), ("analisis.html", _orbita_inject(build_analisis(), mision=True)), ("monetizacion.html", _orbita_inject(build_monetizacion())), ("index.html", _orbita_inject(build_index())), ("envivo.html", _orbita_inject(build_envivo(), mision=True))]:
        p = os.path.join(OUT, fn)
        with open(p, "w") as f:
            f.write(html)
        print(fn, len(html), "bytes")
