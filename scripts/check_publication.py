#!/usr/bin/env python3
"""Fail closed on identity-bearing paths, credentials, and private harvest artifacts."""
import argparse,json,re,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EMAIL=re.compile(r'\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b')
HOME=re.compile(r'(?:/Users|/home|[A-Za-z]:\\Users)[/\\][^\s/\\]+',re.I)
TOKEN=re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{30,}|sk-[A-Za-z0-9]{24,}|AKIA[A-Z0-9]{16})\b')
PRIVATE_NAMES={'ontology.sqlite','cases.json','evaluation.json','hf-catalog.json','session-inventory.json','validation-summary.json','.DS_Store'}

def findings(name,text,owner=''):
    errors=[];path=Path(name)
    if path.name in PRIVATE_NAMES or path.name.endswith(('.local.json','.jsonl','.sqlite','.sqlite3','.db')) or 'private-wiki' in path.parts:errors.append('private artifact filename')
    if HOME.search(text):errors.append('identity-bearing home path')
    if any(not (m[1] in ('example.com','example.org','example.net') or m[1].endswith(('.invalid','.test','.example','users.noreply.github.com'))) for m in EMAIL.finditer(text)):errors.append('non-example email address')
    if TOKEN.search(text):errors.append('credential-shaped token')
    if owner:
        public_links=re.sub(r'https://(?:github\.com/'+re.escape(owner)+r'/ontology-bridge(?![A-Za-z0-9_-])(?:[^\s<>\)"\']*)|'+re.escape(owner)+r'\.github\.io/ontology-bridge(?![A-Za-z0-9_-])(?:[^\s<>\)"\']*))','',text,flags=re.I)
        if re.search(r'\b'+re.escape(owner)+r'\b',public_links,re.I):errors.append('repository owner outside canonical project links')
    return errors

def check():
    parser=argparse.ArgumentParser();parser.add_argument('--site',action='store_true');args=parser.parse_args()
    remote=subprocess.check_output(['git','remote','get-url','origin'],cwd=ROOT,text=True).strip();match=re.search(r'github\.com[:/]([^/]+)/',remote);owner=match[1] if match else ''
    names=subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'],cwd=ROOT).decode().split('\0');paths={ROOT/n for n in names if n and (ROOT/n).is_file()}
    if args.site:
        from build_site import PAGES
        allowed={slug+'.html' for slug,_ in PAGES}|{'harvest-demo.html','.nojekyll'}
        site=ROOT/'site'
        if not site.is_dir():raise SystemExit('Build the site before checking its publication output')
        for p in site.rglob('*'):
            if p.is_file():
                if str(p.relative_to(site)) not in allowed:raise SystemExit('Unexpected publication artifact; refusing publication')
                paths.add(p)
    failures=[]
    for p in sorted(paths):
        try:text=p.read_text()
        except UnicodeError:failures.append({'file':str(p.relative_to(ROOT)),'issues':['unreviewed binary file']});continue
        errors=findings(str(p.relative_to(ROOT)),text,owner)
        if errors:failures.append({'file':str(p.relative_to(ROOT)),'issues':errors})
    print(json.dumps({'files_checked':len(paths),'findings':failures,'scope':'Tracked/unignored source and optional allowlisted Pages output; GitHub ownership and historical commits are separate metadata.'},indent=2))
    return bool(failures)
if __name__=='__main__':raise SystemExit(check())
