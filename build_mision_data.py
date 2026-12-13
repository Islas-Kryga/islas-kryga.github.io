#!/usr/bin/env python3
"""Genera mision-data.js con datos reales, sin inventar cifras.

Fuentes:
- state/published.json: registro de publicaciones (146 entradas, 29 nov–13 dic;
  huecos 4–7 y 9–12 dic: el registro no es completo esos días).
- Endpoint /live?lite=1: aterrizados de hoy + conteos de cola (sin nombres).
- history.py TOTALS: última lectura no nula por canal/red para el mapa de calor.
"""
from __future__ import annotations
import collections, importlib.util, json, re, subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NAMES = {'garra':'Garra Empresarial','cuerpo':'El Cuerpo Habla','instinto':'Instinto de Tigre',
         'rugido':'El Rugido de la Fe','estadistica':'Garra Estadística','sirio':'Sirio Code',
         'stickman':'Stickman Consciente','gta6mx':'Gta6mx'}
ORDER = ['Garra Empresarial','El Cuerpo Habla','Instinto de Tigre','El Rugido de la Fe',
         'Garra Estadística','Sirio Code','Stickman Consciente','Gta6mx']
MX = timezone(timedelta(hours=-6))

pub = json.loads((Path.home()/'workspace/automatizacion-publicacion/state/published.json').read_text())
by_day = collections.defaultdict(lambda: collections.defaultdict(list))
hours = collections.Counter()
for it in pub:
    dt = datetime.fromisoformat(it['publishedAt'].replace('Z','+00:00')).astimezone(MX)
    ch = NAMES.get(it['channel'], it['channel'])
    links = it.get('links') or {}
    m = re.search(r'(?:shorts/|youtu\.be/|v=)([\w-]{6,})', links.get('youtube') or '')
    thumb = f'https://i.ytimg.com/vi/{m.group(1)}/mqdefault.jpg' if m else None
    by_day[str(dt.date())][ch].append({'video': it['video'], 'time': dt.strftime('%H:%M'),
                                      'links': links, 'thumb': thumb})
    hours[(dt.weekday(), dt.hour)] += 1

live = {}
try:
    out = subprocess.run(['curl','-s','--max-time','15','https://drive.sirioglobal.com/live?lite=1'],
                         capture_output=True, text=True, timeout=20)
    live = json.loads(out.stdout)
except Exception:
    live = {}

spec = importlib.util.spec_from_file_location('history', ROOT/'history.py')
hist = importlib.util.module_from_spec(spec); spec.loader.exec_module(hist)
heat = {}
for slug, nets in hist.TOTALS.items():
    heat[NAMES.get(slug, slug)] = {}
    for net, series in nets.items():
        vals = [v for v in series if v is not None]
        heat[NAMES.get(slug, slug)][net] = vals[-1] if vals else None

data = {
    'generatedAt': datetime.now(MX).isoformat(timespec='seconds'),
    'goalPerDay': 5,
    'channels': ORDER,
    'byDay': {d: dict(c) for d, c in sorted(by_day.items())},
    'liveSnapshot': {'date': live.get('date'), 'landed': live.get('landed') or [],
                     'queue': {k: (v or {}).get('count', 0) for k, v in (live.get('queue') or {}).items()},
                     'current': live.get('current')},
    'hoursHeat': [[hours.get((d, h), 0) for h in range(24)] for d in range(7)],
    'channelNetHeat': heat,
    'sourceNote': 'Registro published.json (29 nov–13 dic, huecos 4–7 y 9–12 dic) + endpoint en vivo de hoy.',
}
(ROOT/'mision-data.js').write_text(
    'window.MISION_DATA = ' + json.dumps(data, ensure_ascii=False) + ';\n', encoding='utf-8')
print('días:', sorted(by_day), 'landed hoy:', len(data['liveSnapshot']['landed']),
      'cola:', data['liveSnapshot']['queue'])
