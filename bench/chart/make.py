"""Writes index.html, which draws results/ in the format of blood-lang.org's benchmark chart. See ../README.md."""
import html, json, statistics
from pathlib import Path
HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / 'results'
res = json.loads((RESULTS / 'two-cores.json').read_text())
LABELS = {'/api/json': 'JSON', '/api/users/500': 'one user', '/api/users': '50 users', '/page': 'HTML page, session'}
med = lambda f, r: statistics.median(x['rps'] for x in res[f]['routes'][r])
def time(ms):
    return f'{ms/1000:.2f} s' if ms >= 1000 else f'{ms:.0f} ms' if ms >= 100 else f'{ms:.1f} ms'
def verdict(r):
    x = max(r['b'], r['r']) / min(r['b'], r['r'])
    return 'about even' if x < 1.03 else f"{word(x)}× {r['bad'] if r['b'] > r['r'] else r['good']}"
def word(n): return f'{n:.0f}' if n >= 10 else f'{n:.2f}'
def deck(rows, head, rival):
    data = json.dumps([dict(frac=min(1, r['b'] / r['r']), loss=int(r['b'] > r['r']), mark=min(1, r['r'] / r['b'])) for r in rows])
    cells = ''.join(f'''<div class="bs-row-text" style="top:{i*46}px"><span class="bs-lbl">{r['label']}</span><span></span>
<span class="r {'muted' if r['b'] > r['r'] else 'gain'}">{verdict(r)}</span>
<span class="r val-blood">{r['bt']}</span><span class="r val-rival">{r['rt']}</span></div>''' for i, r in enumerate(rows))
    return f'''<div class="bs-charts"><div class="bs-col-head"><span>{head}</span><span class="red">Blood</span><span></span><span class="r">Blood</span><span class="r">{rival}</span></div>
<div class="bs-stage" style="height:{len(rows)*46}px"><div class="bs-bar-anchor"><div></div><div><canvas data-rows='{html.escape(data, quote=True)}' style="height:{len(rows)*46}px"></canvas></div></div>{cells}</div></div>'''
def band(title, stamp, text, body, note='', lost=False):
    return f'<section class="bs-band"><div class="bs-rail"><h2>{title}</h2><p><b class="bs-stamp{" lost" if lost else ""}">{stamp}</b> {text}</p>{f"<p class=note>{note}</p>" if note else ""}</div><div>{body}</div></section>'
def speed(rival, name):
    rows = []
    for r, label in LABELS.items():
        b, o = 1e6 / med('blood', r), 1e6 / med(rival, r)
        rows.append(dict(label=label, b=b, r=o, bt=time(b), rt=time(o), good='faster', bad='slower'))
    return rows, deck(rows, '1,000 requests', name)
php, d1 = speed('php', 'PHP-FPM'); octane, d2 = speed('octane', 'Octane'); rust, d3 = speed('rust', 'Rust')
g = lambda rows, i: word(max(rows[i]['b'], rows[i]['r']) / min(rows[i]['b'], rows[i]['r']))
# Measured by hand: a label, Blood's and Rust's numbers, how to write them, and the words for better and worse.
foot = json.loads((RESULTS / 'footprint.json').read_text())
frows = [dict(label=l, b=b, r=r, bt=bt, rt=rt, good=w, bad=x) for l, b, r, bt, rt, w, x in foot]
body = ''.join([
    band('vs PHP Laravel', g(php, 1) + '×', 'faster than Laravel 13 on PHP-FPM at loading one user and answering with JSON.', d1),
    band('vs Laravel Octane', g(octane, 1) + '×', "faster than Octane on FrankenPHP, which keeps the PHP app in memory, at the same request.", d2),
    band('vs Laravel for Rust', g(rust, 1) + '×', 'slower than the Rust original at the same request.', d3, 'grey means Blood is slower. the line is where Rust finished.', True),
    band('lighter to ship', word(frows[0]['r'] / frows[0]['b']) + '×', 'smaller program than the Rust build. the port leaves out some features, such as S3 and AI, which helps.', deck(frows, 'cost', 'Rust')),
])
(HERE / 'index.html').write_text((HERE / 'page.html').read_text().replace('{{body}}', body).replace('{{cores}}', 'two cores'))
