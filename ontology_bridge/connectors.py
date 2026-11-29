"""Opt-in read-only account discovery and Hugging Face catalog metadata."""
import json
import re
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from .core import canonical_url, command


def discover(github=False,gitlab=False,hf_owner=None):
    result={'sessions':[],'repositories':[],'hf_owners':[],'sqlite':[],'discovery_notes':[]}
    from pathlib import Path
    for provider,path in [('codex','~/.codex/sessions'),('claude','~/.claude/projects'),('gemini','~/.gemini/tmp')]:
        if Path(path).expanduser().is_dir():result['sessions'].append({'provider':provider,'path':str(Path(path).expanduser())})
    if github:
        # Cap discovery at 1,000 repos and record that bound; never clone on discovery.
        for page in range(1,11):
            rows=json.loads(command(['gh','api',f'user/repos?per_page=100&sort=updated&page={page}']))
            for row in rows:result['repositories'].append({'url':canonical_url(row['html_url']),'visibility':row.get('visibility','unknown')})
            if len(rows)<100:break
        else:result['discovery_notes'].append('GitHub discovery capped at 1,000 repositories')
    if gitlab:
        for page in range(1,11):
            rows=json.loads(command(['glab','api',f'projects?membership=true&per_page=100&page={page}']))
            for row in rows:result['repositories'].append({'url':canonical_url(row['web_url']),'visibility':row.get('visibility','unknown')})
            if len(rows)<100:break
        else:result['discovery_notes'].append('GitLab discovery capped at 1,000 projects')
    if hf_owner:
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,95}',hf_owner):raise ValueError('Invalid Hugging Face owner')
        result['hf_owners'].append(hf_owner)
    return result


def fetch_json(url,max_bytes=2_000_000):
    req=Request(url,headers={'User-Agent':'ontology-bridge/0.2 (public metadata)'})
    with urlopen(req,timeout=30) as response:
        raw=response.read(max_bytes+1)
        if len(raw)>max_bytes:raise ValueError('Remote catalog response exceeds size limit')
        return json.loads(raw),raw,response.headers.get('Link','')


def harvest_hf(graph,owner,limit=100):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,95}',owner):raise ValueError('Invalid Hugging Face owner')
    found=0
    for plural,kind in [('models','HFModel'),('datasets','HFDataset'),('spaces','HFSpace')]:
        url='https://huggingface.co/api/'+plural+'?'+urlencode({'author':owner,'limit':min(limit,100),'full':'false'})
        rows,raw,links=fetch_json(url)
        e=graph.source(url,raw,'public catalog',owner+' '+plural)
        for row in rows[:limit]:
            id=row.get('id',row.get('modelId',''))
            if not id or not id.casefold().startswith(owner.casefold()+'/'):continue
            found+=1
            canonical_owner=id.split('/')[0]
            profile=graph.node('Profile','https://huggingface.co/'+canonical_owner,canonical_owner,e,url='https://huggingface.co/'+canonical_owner)
            prefix='' if plural=='models' else plural+'/'
            resource='https://huggingface.co/'+prefix+quote(id,safe='/')
            node=graph.node(kind,resource,id,e,url=resource,revision=row.get('sha'),tags=row.get('tags',[]),evidence_scope='Public catalog metadata only; no weights or private/gated content')
            graph.edge(profile,'publishes',node,e)
        if links:graph.issue(url,'Catalog pagination available; this run uses the configured bounded first page')

    if not found:graph.issue('HF:'+owner,'No public assets returned for this exact owner; check canonical spelling/case. Absence does not verify profile existence or ownership.')
