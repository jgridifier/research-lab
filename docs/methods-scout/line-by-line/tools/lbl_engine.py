"""Authoring + build for the Line-by-line compliance method cards.
  python3 lbl_engine.py author   -> writes ../cards/<slug>/{card.json,math,applied,robust,sauce,questions}.html from lbl_content_*.py
  python3 lbl_engine.py build    -> reads ../cards/<slug>/ and writes ../m/<slug>.html plus ../methods-grid.html fragment data
Numbers in worked examples are resolved from ../cards/_toys/toys_output.json (toys.py) via «path» placeholders."""
import json, re, sys, html
from pathlib import Path
HERE = Path(__file__).resolve().parent; LBL = HERE.parent; CARDS = LBL / 'cards'; OUT = LBL / 'm'
TOYS = json.loads((CARDS / '_toys' / 'toys_output.json').read_text())
e = html.escape

def _get(path):
    cur = TOYS
    for part in path.split('.'):
        cur = cur[int(part)] if isinstance(cur, list) else cur[part]
    return cur

def fmt(v, mode):
    if mode == 'list': return ', '.join(fmt(x, '') for x in v)
    if mode == 'pct': return f'{100 * v:.0f}%'
    if mode == 'row': return '[' + ', '.join(fmt(x, '') for x in v) + ']'
    if isinstance(v, float): return f'{v:g}'
    if isinstance(v, (list, tuple)): return '[' + ', '.join(fmt(x, '') for x in v) + ']'
    return str(v)

def sub(text):
    def r(m):
        p, _, mode = m.group(1).partition('|'); return fmt(_get(p), mode)
    return re.sub(r'«([^»]+)»', r, text)

TABS = [('math', 'The math'), ('applied', 'Working with any judge'), ('robust', 'What the paper found'), ('sauce', 'Secret sauce'), ('questions', 'How we would know')]

def table(rows, head):
    h = ''.join(f'<th>{c}</th>' for c in head)
    b = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return f'<div class="table-wrap"><table><tr>{h}</tr>{b}</table></div>'

def ul(items): return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'

def author():
    sys.path.insert(0, str(HERE))
    mods = [__import__(m) for m in ('lbl_content_a', 'lbl_content_b', 'lbl_content_c', 'lbl_content_d', 'lbl_content_e')]
    allm = [m for mod in mods for m in mod.M]
    assert len(allm) == 27, len(allm)
    for m in allm:
        d = CARDS / m['slug']; d.mkdir(parents=True, exist_ok=True)
        g = lambda k: sub(m[k]) if isinstance(m[k], str) else m[k]
        card = {k: (sub(v) if isinstance(v, str) else v) for k, v in m.items()
                if k in ('n', 'slug', 'name', 'title', 'field', 'role', 'score', 'status', 'status_note', 'what', 'verdict', 'data', 'why', 'one', 'related', 'cites')}
        card['one'] = sub(m['one'])
        (d / 'card.json').write_text(json.dumps(card, indent=1, ensure_ascii=False))
        math = ('<h4>Notation</h4>' + table(m['notation'], ['Symbol', 'Meaning', 'In line-by-line compliance']) +
                '<h4>Assumptions</h4>' + ul(m['assumptions']) +
                '<h4>The estimator / statistic</h4>' + m['formula'] +
                '<h4>Why it works, step by step</h4>' + ''.join(f'<div class="step">{s}</div>' for s in m['steps']) +
                '<h4>The null or inference</h4><p>' + m['inference'] + '</p>' +
                '<h4>A tiny worked toy (numbers from <code>cards/_toys/toys.py</code>)</h4><div class="toy">' + m['toy'] + '</div>' +
                '<h4>How it differs from the standard tool</h4><div class="diff"><p>' + m['diff'] + '</p></div>' +
                '<p class="cite">' + m['cite_eq'] + '</p>')
        applied = ('<div class="plain"><p><b>Judge-agnostic interface.</b> This method takes outputs from <b>any judge</b>: an LLM, an NLI model, keyword or rule checks, or human reviewers. It needs only the judge\'s scores or verdicts, not the model behind them. The LLM case is used below as <i>one example</i>, not a requirement; a wrapper package can plug an LLM in later.</p></div>' +
                   '<h4>A judge on its own</h4><p>' + m['judge_problem'] + '</p>' +
                   '<h4>Where this method plugs in</h4><div class="plain"><p>' + m['plug'] + '</p></div>' +
                   '<h4>Worked example: ' + m['ex_title'] + '</h4>' + m['example'] +
                   '<h4>What any judge gains</h4>' + ul(m['gains']) +
                   '<h4>Where it breaks</h4>' + ul(m['breaks']) +
                   '<h4>Inputs we need from the judge</h4><p>' + m['inputs'] + '</p>')
        cites = ''.join(f'<p class="cite">{c[0]} <a href="{c[1]}">{e(c[1])}</a> <span class="small">[{c[2]}]</span></p>' for c in m['cites'])
        robust = ('<h4>Setup of the original work</h4><p>' + m['paper_setup'] + '</p><h4>What it found</h4>' + ul(m['found']) +
                  '<h4>Limitations the authors or later work note</h4>' + ul(m['limits']) +
                  '<h4>Home-field standing</h4><p>' + m['standing'] + '</p><h4>Citations (verified Dec 10, 2026)</h4>' + cites +
                  '<p class="small">“Read” tags: <i>abstract read</i> = we read the abstract on the arXiv/publisher page; <i>full text partly read</i> = we read sections; <i>title and venue verified</i> = only the existence, title, venue and year were checked (Crossref or the publisher page). Section and equation numbers were not checked against the papers.</p>')
        sauce = '<h4>Optimisation and secret-sauce angle</h4>' + ul(m['sauce']) + '<p class="small">' + m['sauce_note'] + '</p>'
        questions = ('<h4>Null</h4><p>' + m['null'] + '</p><h4>Pass bar (to be pre-registered before any run)</h4>' + ul(m['criteria']) +
                     '<h4>We drop it if</h4><p>' + m['drop'] + '</p><h4>Open questions</h4>' + ul(m['questions']))
        for k, v in (('math', math), ('applied', applied), ('robust', robust), ('sauce', sauce), ('questions', questions)):
            (d / f'{k}.html').write_text(sub(v))
    print('authored', len(allm))

def build():
    head = (HERE / 'page_head.html').read_text()
    cards = []
    for d in sorted(CARDS.iterdir()):
        if d.name.startswith('_') or not (d / 'card.json').exists(): continue
        c = json.loads((d / 'card.json').read_text()); c['dir'] = d; cards.append(c)
    cards.sort(key=lambda c: c['n'])
    for c in cards:
        d = c['dir']; tabs = {k: (d / f'{k}.html').read_text() for k, _ in TABS}
        radios = ''.join(f'<input type="radio" name="tab" id="t{i}"{" checked" if i == 1 else ""}>' for i in range(1, 6))
        labels = ''.join(f'<label for="t{i}">{l}</label>' for i, (_, l) in enumerate(TABS, 1))
        panels = ''.join(f'<div class="panel p{i}" id="{k}">{tabs[k]}</div>' for i, (k, _) in enumerate(TABS, 1))
        stcls = 'st-done' if c['status'].startswith('Run') else ('st-refine' if c['status'].startswith('Tried') or c['status'].startswith('Used') else 'st-proposed')
        rel = ' · '.join(f'<a href="{x["slug"]}.html">#{x["n"]} {e(x["name"])}</a>' for x in [y for y in cards if y['n'] in c['related']])
        cites = ''.join(f'<li>{x[0]} <a href="{x[1]}">link</a></li>' for x in c['cites'])
        page = f'''{head.replace('@@TITLE@@', e(c["name"]) + ' · line-by-line compliance method')}
<p class="crumb"><a href="../index.html">← Line-by-line compliance</a> · <a href="../index.html#methods">All {len(cards)} methods</a></p>
<div class="chips"><span class="chip q">Method #{c["n"]}</span><span class="chip {stcls}">{e(c["status"])}</span><span class="chip v-int">Score {c["score"]}/5</span><span class="chip">{e(c["role"])}</span></div>
<section class="hero" style="padding-top:.5rem"><p class="kicker">{e(c["name"])} · from {e(c["field"])}</p><h1>{e(c["title"])}</h1></section>
{((d / 'visual.html').read_text() + chr(10)) if (d / 'visual.html').exists() else ''}<div class="sum">
<div class="row"><span class="k">What it is</span><span class="v">{c["what"]}</span></div>
<div class="row"><span class="k">Role</span><span class="v"><b>{e(c["role"])}.</b> {c["verdict"]} <i>Takes outputs from any judge (LLM, NLI, rules, humans); an LLM is one example.</i></span></div>
<div class="row"><span class="k">Status</span><span class="v">{e(c["status"])}{(' · ' + c["status_note"]) if c.get("status_note") else ''}</span></div>
<div class="row"><span class="k">Data</span><span class="v">{c["data"]}</span></div>
</div>
<h4 class="why-h">Why this paper</h4><div class="plain"><p>{c["why"]}</p></div>
<div class="tabs">{radios}<div class="tabbar">{labels}</div><div class="panels">{panels}</div></div>
<h4>Related methods</h4><p>{rel}</p>
<h4>Citations</h4><ul class="small">{cites}</ul>
<script>(function(){{var m={{"math":1,"applied":2,"robust":3,"sauce":4,"questions":5}};var h=location.hash.slice(1);var i=m[h]||0;if(i)document.getElementById("t"+i).checked=true;}})();</script>
{(HERE / 'page_foot.html').read_text()}'''
        (OUT / f'{c["slug"]}.html').write_text(page)
    (LBL / 'methods.json').write_text(json.dumps([{k: c[k] for k in ('n', 'slug', 'name', 'field', 'role', 'score', 'status', 'one')} for c in cards], indent=1, ensure_ascii=False))
    print('built', len(cards))

if __name__ == '__main__':
    {'author': author, 'build': build}[sys.argv[1]]()
