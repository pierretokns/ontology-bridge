#!/usr/bin/env python3
"""Build the public wiki without third-party runtime dependencies."""
import html
import json
import re
from visuals import visual, CSS as VISUAL_CSS, JS as VISUAL_JS
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = [('index','Overview'),('tool','Harvesting tool'),('language','Domain language'),('exercises','Failure exercises'),('helix','Helix evaluation'),('household','Household sandbox example'),('best-of-breed','Capabilities & evidence'),('show-me','Visual method'),('comparison','Tool comparison'),('workflow','Unified workflow'),('model','Canonical model'),('validation','Validation'),('skill','Agent skill'),('sources','Sources')]

def inline(text):
    escaped = html.escape(text)
    escaped = re.sub(r'`([^`]+)`', r'<code>\1</code>', escaped)
    escaped = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', escaped)
    def link(match):
        label, url = match.groups()
        # All source files are controlled; still refuse script or local-file links.
        if not (url.startswith('https://') or re.fullmatch(r'[A-Za-z0-9_-]+\.(html|md)', url)):
            raise ValueError(f'unsupported link: {url}')
        url = re.sub(r'\.md$', '.html', url) if not url.startswith('https://') else url
        return f'<a href="{url}">{label}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, escaped)

def render(source):
    out=[]; paragraph=[]; code=None; listing=False
    def flush():
        if paragraph:
            out.append('<p>'+inline(' '.join(paragraph))+'</p>');paragraph.clear()
    for line in source.splitlines():
        if line.startswith('```'):
            flush()
            if listing: out.append('</ul>');listing=False
            if code is None: code=[]
            else: out.append('<pre><code>'+html.escape('\n'.join(code))+'</code></pre>');code=None
            continue
        if code is not None: code.append(line);continue
        if not line.strip():
            flush()
            if listing:out.append('</ul>');listing=False
        elif line.startswith('#'):
            flush()
            if listing:out.append('</ul>');listing=False
            level=len(line)-len(line.lstrip('#'));out.append(f'<h{level}>'+inline(line[level:].strip())+f'</h{level}>')
        elif line.startswith('- '):
            flush()
            if not listing:out.append('<ul>');listing=True
            out.append('<li>'+inline(line[2:])+'</li>')
        else:paragraph.append(line)
    flush()
    if listing:out.append('</ul>')
    if code is not None:raise ValueError('unterminated code block')
    return '\n'.join(out)

CSS='''*{box-sizing:border-box}body{margin:0;background:#10161d;color:#dde6ef;font:17px/1.7 system-ui,sans-serif}a{color:#84dbcb;text-underline-offset:3px}header{padding:24px 5vw;border-bottom:1px solid #344351;display:flex;justify-content:space-between;gap:24px}header strong{color:#fff;letter-spacing:.02em}header span{color:#a9bbcd}.layout{display:grid;grid-template-columns:230px minmax(0,850px);gap:54px;max-width:1220px;margin:auto;padding:42px 28px}nav{position:sticky;top:22px;align-self:start}nav a{display:block;padding:9px 14px;border-radius:8px;text-decoration:none;color:#becddc}nav a[aria-current]{background:#213b40;color:#9cf2df}nav input{width:100%;background:#18232e;color:#fff;border:1px solid #526476;border-radius:7px;padding:10px;margin-bottom:18px}h1{font-size:clamp(32px,4vw,49px);line-height:1.16;letter-spacing:-.035em;color:#fff;margin:0 0 26px}h2{font-size:25px;color:#fff;margin-top:38px}p{margin:0 0 20px}li{margin:10px 0}pre{overflow:auto;background:#080e14;border:1px solid #334454;border-radius:10px;padding:21px;font-size:14px;line-height:1.6}code{font-size:.88em;background:#1d2b37;padding:2px 5px;border-radius:4px}pre code{background:none;padding:0}footer{border-top:1px solid #334454;padding-top:20px;margin-top:45px;color:#9cb1c4;font-size:14px}.badge{display:inline-block;background:#213b40;color:#9cf2df;border-radius:20px;padding:3px 12px;font-size:13px;margin-bottom:22px}@media(max-width:760px){header span{display:none}.layout{display:block;padding:25px 21px}nav{position:static;display:flex;flex-wrap:wrap;gap:3px;margin-bottom:35px}nav a{padding:5px 9px;font-size:14px}nav input{flex-basis:100%}}'''

def main():
    target=ROOT/'site';target.mkdir(exist_ok=True)
    # Only a clean-room synthetic generator can supply this public demo.
    import sys, tempfile
    sys.path.insert(0,str(ROOT))
    from ontology_bridge.demo import build_demo
    with tempfile.TemporaryDirectory(prefix='ontology-public-demo-') as temporary:
        demo=Path(temporary)/'bundle'
        build_demo(demo)
        (target/'harvest-demo.html').write_text((demo/'wiki.html').read_text())
    nav=''.join(f'<a href="{slug}.html" data-title="{label.lower()}" {{current_{slug}}}>{label}</a>' for slug,label in PAGES)
    for slug,label in PAGES:
        navigation=nav
        for other,_ in PAGES:navigation=navigation.replace('{current_'+other+'}', 'aria-current="page"' if slug==other else '')
        source=(ROOT/'docs'/f'{slug}.md').read_text()
        heading, _, body = render(source).partition('</h1>')
        article = heading + '</h1>' + visual(slug) + body
        page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="A reviewed bridge between domain modeling, semantic layers and formal ontologies."><title>{label} · Ontology Bridge</title><style>{CSS}{VISUAL_CSS}</style></head><body><header><strong>Ontology Bridge</strong><span>Meaning → mappings → evidence</span><a href="https://github.com/pierretokns/ontology-bridge">GitHub ↗</a></header><div class="layout"><nav aria-label="Wiki"><input aria-label="Filter navigation" placeholder="Find a topic…" oninput="document.querySelectorAll('nav a').forEach(a=>a.hidden=!a.dataset.title.includes(this.value.toLowerCase()))">{navigation}</nav><main><span class="badge">Ontology Bridge · v0.2.0</span>{article}<footer>Public research synthesis · <a href="sources.html">Primary sources</a> · <a href="https://github.com/pierretokns/ontology-bridge/blob/main/docs/{slug}.md">Edit this page</a><br>Source extraction and local artifacts tested. Live vendor inference remains unintegrated.</footer></main></div><script>{VISUAL_JS}</script></body></html>'''
        (target/f'{slug}.html').write_text(page)
    (target/'.nojekyll').touch()
    print(f'Built {len(PAGES)} pages into {target}')

if __name__=='__main__':main()
