import html, json, time
from datetime import datetime
from . import APP_NAME, DONATE_URL, VERSION

C = dict(bg='#06090b', panel='#0b1115', panel2='#0f171c', line='#134039', text='#d3efe9', dim='#7ea39b', accent='#00ffcc', warn='#ffb000', bad='#ff5c6c', good='#37d67a')
CH = dict(bg='#000000', panel='#000000', panel2='#0a0a0a', line='#ffffff', text='#ffffff', dim='#e0e0e0', accent='#00ffff', warn='#ffd400', bad='#ff6b6b', good='#5cff9b')
e = html.escape


def ago(ts):
    if not ts:
        return ''
    m = int((time.time() - ts) // 60)
    if m < 1: return 'just now'
    if m < 60: return f'{m} min ago'
    if m < 1440: return f'{m // 60} hr ago'
    return f'{m // 1440} d ago'


def slug(s):
    return ''.join(ch if ch.isalnum() else '-' for ch in s.lower()).strip('-')


def chips(r):
    out = []
    if r['price']: out.append(f'<span class="chip price">\u0024{r["price"]:,.2f}</span>')
    if r['pct']: out.append(f'<span class="chip pct">{r["pct"]}% off</span>')
    if r['code']: out.append(f'<span class="chip code">code {e(r["code"])}</span>')
    if r['ship']: out.append('<span class="chip">free shipping</span>')
    if r['store']: out.append(f'<span class="chip store">{e(r["store"])}</span>')
    return f'<div class="chips">{"".join(out)}</div>' if out else ''


def render(engine):
    s = engine.settings; c = CH if s.get('theme') == 'high' else C
    st = engine.status()
    picks = s['picks']
    upd = datetime.fromtimestamp(st['last_run']).strftime('%a %b %d, %I:%M %p').replace(' 0', ' ') if st['last_run'] else 'not yet'
    secs = max(600, 60 * int(s.get('schedule_minutes', 180)))
    parts = []
    jump = ' '.join(f'<a href="#{slug(p["name"])}">{e(p["name"])}</a>' for p in picks if p.get('enabled', True))
    for p in picks:
        on = p.get('enabled', True)
        kind = 'Category' if p.get('kind') == 'category' else 'Item'
        mp = f' &middot; under \u0024{float(p["max_price"]):,.0f}' if p.get('max_price') else ''
        ctl = (f'<span class="ctl"><button class="mini" data-act="toggle" data-name="{e(p["name"])}">{"Pause" if on else "Resume"}</button> '
               f'<button class="mini" data-act="remove" data-name="{e(p["name"])}">Remove</button></span>')
        if not on:
            parts.append(f'<section id="{slug(p["name"])}" class="off"><h2>{e(p["name"])} <small>{kind} (paused)</small>{ctl}</h2></section>')
            continue
        rows = engine.store.top(p['name'], int(s.get('per_pick', 12)), float(p.get('max_price') or 0))
        cards = []
        for r in rows:
            badge = {'great': '<span class="badge great">GREAT DEAL</span> ', 'good': '<span class="badge good">GOOD DEAL</span> '}.get(r['verdict'], '')
            summ = f'<p class="sum"><span class="ai">AI summary</span> {e(r["summary"])}</p>' if r['summary'] else (f'<p class="sum">{e(r["snippet"][:240])}</p>' if r['snippet'] else '')
            also = f'<p class="also">Also listed by: {e(", ".join(r["also"][:5]))}</p>' if r['also'] else ''
            q = (r['title'] + ' ' + (r['store'] or '') + ' ' + (r['source'] or '') + ' ' + (r['summary'] or '')).lower()
            cards.append(f'<article class="card" data-q="{e(q)}"><h3>{badge}<a href="{e(r["link"])}" target="_blank" rel="noopener noreferrer">{e(r["title"])}</a></h3>'
                         f'{chips(r)}<p class="meta">{e(r["source"] or "")} &middot; {ago(r["published"])}</p>{summ}{also}</article>')
        body = ''.join(cards) or '<p class="empty">No deals yet. They appear after the first update.</p>'
        parts.append(f'<section id="{slug(p["name"])}"><h2>{e(p["name"])} <small>{kind}{mp}</small>{ctl}</h2><div class="grid">{body}</div></section>')
    errs = ''.join(f'<li>{e(x["topic"])}: {e(x["feed"][:90])} &mdash; {e(x["error"])}</li>' for x in st['errors'][:20])
    note = '<div class="note">Offline: showing the last update.</div>' if st['offline'] else ''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="{secs}"><title>{APP_NAME}</title><style>
:root{{color-scheme:dark}}body{{margin:0;background:{c['bg']};color:{c['text']};font:15px/1.45 system-ui,Segoe UI,Ubuntu,sans-serif}}
header{{position:sticky;top:0;background:{c['panel']};border-bottom:1px solid {c['line']};padding:10px 18px;z-index:2}}
h1{{margin:0;font-size:20px;color:{c['accent']}}}.bar{{display:flex;gap:10px;align-items:center;flex-wrap:wrap}}
.status{{color:{c['dim']};font-size:13px}}input,select{{background:{c['panel2']};color:{c['text']};border:1px solid {c['line']};border-radius:6px;padding:6px 10px}}
input{{min-width:200px}}input.p{{min-width:0;width:90px}}
button{{background:{c['accent']};color:#00130f;border:0;border-radius:6px;padding:6px 12px;font-weight:600;cursor:pointer}}
button.mini{{background:{c['panel2']};color:{c['dim']};border:1px solid {c['line']};padding:2px 8px;font-size:12px;font-weight:500}}
nav a{{color:{c['accent']};margin-right:12px;font-size:13px;text-decoration:none}}main{{padding:8px 18px 80px}}
h2{{color:{c['accent']};border-bottom:1px solid {c['line']};padding-bottom:4px;margin-top:26px}}h2 small{{color:{c['dim']};font-size:12px;font-weight:400;margin-left:8px}}.ctl{{float:right}}
section.off h2{{opacity:.6}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px}}
.card{{background:{c['panel']};border:1px solid {c['line']};border-radius:10px;padding:10px 14px}}.card h3{{margin:0 0 4px;font-size:16px}}
.card h3 a{{color:{c['text']};text-decoration:none}}.card h3 a:hover{{color:{c['accent']};text-decoration:underline}}
.chips{{margin:2px 0 4px}}.chip{{display:inline-block;font-size:12px;border:1px solid {c['line']};border-radius:12px;padding:0 8px;margin:0 4px 3px 0;color:{c['dim']}}}
.chip.price{{color:{c['good']};border-color:{c['good']};font-weight:700}}.chip.pct{{color:{c['warn']};border-color:{c['warn']};font-weight:700}}.chip.code{{color:{c['accent']};border-color:{c['accent']}}}
.meta{{margin:0;color:{c['dim']};font-size:12px}}.sum{{margin:6px 0 0}}.ai{{font-size:11px;color:{c['dim']};border:1px solid {c['line']};border-radius:4px;padding:0 4px}}
.also{{margin:6px 0 0;color:{c['dim']};font-size:12px}}.badge{{font-size:11px;border-radius:4px;padding:1px 5px;color:#111}}.great{{background:{c['good']}}}.good{{background:{c['warn']}}}
.note{{background:{c['warn']};color:#111;padding:6px 18px}}details{{color:{c['dim']};font-size:12px;margin-top:30px}}
#donate{{position:fixed;right:16px;bottom:16px;background:{c['warn']};color:#111;font-weight:700;border-radius:8px;padding:8px 14px;text-decoration:none;box-shadow:0 2px 10px #0008;z-index:5}}
</style></head><body><header><div class="bar"><h1>{APP_NAME}</h1><span class="status" id="st">Updated {e(upd)} &middot; {st['stories']} deals</span>
<input id="q" placeholder="Filter deals" oninput="f()"><button onclick="rf()">Refresh</button></div>
<div class="bar" style="margin-top:6px"><span class="status">Add a pick:</span><select id="k"><option value="item">Item</option><option value="category">Category</option></select>
<input id="n" placeholder="e.g. cordless drill, coffee, SSD"><input class="p" id="m" placeholder="max price $" inputmode="decimal"><button onclick="ap()">Add</button></div>
<nav>{jump}</nav></header>{note}
<main>{''.join(parts)}<details><summary>Feed status ({len(st['errors'])} problems)</summary><ul>{errs or '<li>All feeds answered.</li>'}</ul></details>
<p class="status">Savings Finder {VERSION} &middot; free and open source (GPL-3.0) &middot; runs on your computer, no accounts, no paid services. Deals come from free public feeds and can expire or change; check the price at the store. Summaries come from a small local AI and can be wrong.</p></main>
<a id="donate" href="{DONATE_URL}" target="_blank" rel="noopener">&#10084; Donate</a>
<script>
var V={st['version']};function f(){{var q=document.getElementById('q').value.toLowerCase();document.querySelectorAll('.card').forEach(function(c){{c.style.display=c.dataset.q.indexOf(q)<0?'none':''}})}}
function post(u,b){{return fetch(u,{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(b||{{}})}})}}
function rf(){{post('/api/refresh').then(function(){{document.getElementById('st').textContent='Updating...'}})}}
function ap(){{var n=document.getElementById('n').value.trim();if(!n)return;post('/api/picks',{{action:'add',kind:document.getElementById('k').value,name:n,max_price:document.getElementById('m').value}}).then(function(){{location.reload()}})}}
document.querySelectorAll('button.mini').forEach(function(b){{b.onclick=function(){{post('/api/picks',{{action:b.dataset.act,name:b.dataset.name}}).then(function(){{location.reload()}})}}}});
setInterval(function(){{fetch('/api/status').then(function(r){{return r.json()}}).then(function(s){{if(s.version!==V)location.reload();else if(s.busy)document.getElementById('st').textContent=s.message}}).catch(function(){{}})}},5000);
</script></body></html>'''
