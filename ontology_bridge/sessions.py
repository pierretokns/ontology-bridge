"""Provider-specific message extraction; tools/system prompts are never imported."""
import json
import re
from pathlib import Path
from .core import bounded_read, files, clean


def text_parts(content):
    if isinstance(content,str):return content
    if isinstance(content,list):return '\n'.join(x.get('text','') for x in content if isinstance(x,dict) and x.get('type') in ('text','input_text','output_text'))
    return ''


def messages(record,provider):
    if provider=='codex':
        p=record.get('payload',{})
        if p.get('role')=='assistant' and p.get('channel') not in (None,'final'):return []
        if record.get('type')=='response_item' and p.get('type')=='message' and p.get('role') in ('user','assistant'):
            return [(p['role'],text_parts(p.get('content',[])))]
    elif provider=='claude':
        p=record.get('message',{})
        if record.get('type') in ('user','assistant') and isinstance(p,dict):
            return [(record['type'],text_parts(p.get('content',[])))]
    elif provider in ('gemini','generic'):
        rows=record.get('messages',[record])
        result=[]
        for p in rows:
            role=p.get('role',p.get('type',''))
            if role in ('user','assistant','gemini','model'):
                result.append(('user' if role=='user' else 'assistant',text_parts(p.get('content',p.get('text','')))))
        return result
    return []


def harvest_sessions(graph,source,limit,max_bytes,project_filter=None):
    provider=source['provider'];root=Path(source['path']).expanduser().resolve();count=0;scanned=0
    if not root.exists():
        graph.issue(str(root),'Session source does not exist');return
    for path in files(root,{'.jsonl','.json'},limit):
        scanned+=1
        try:
            data=bounded_read(path,max_bytes);uri=path.as_uri()
            if path.suffix=='.json':records=[(1,json.loads(data))]
            else:
                records=[]
                for line_no,line in enumerate(data.decode('utf-8',errors='replace').splitlines(),1):
                    try:records.append((line_no,json.loads(line)))
                    except (ValueError,TypeError):graph.issue(uri,f'Malformed JSON at line {line_no}')
            records=[(n,r) for n,r in records if isinstance(r,dict)]
            # Match actual session cwd where available; otherwise explicit text filter.
            cwd=next((r.get('payload',{}).get('cwd') for _,r in records if r.get('type')=='session_meta'),None)
            if project_filter and not ((cwd and project_filter.casefold() in cwd.casefold()) or project_filter.casefold() in data.decode('utf-8',errors='replace').casefold()):continue
            receipt=graph.source(uri,data,'file',provider+' session')
            session=graph.node('Session',uri,path.stem,receipt,provider=provider,cwd=cwd)
            imported=0;message_cap_hit=False
            for line_no,record in records:
                for index,(role,text) in enumerate(messages(record,provider)):
                    if not text.strip():continue
                    if imported>=200:
                        message_cap_hit=True;break
                    imported+=1
                    evidence=graph.source(uri,data,f'line:{line_no};message:{index}',text,content_hash=graph.receipts[receipt]['sha256'])
                    message=graph.node('Statement',uri+f':{line_no}:{index}',text[:100],evidence,role=role,recorded_at=record.get('timestamp'),timestamp_scope='Source record timestamp if supplied; not inferred validity time',text=clean(text[:4000]))
                    graph.nodes[message]['status']='proposed'
                    graph.edge(session,'contains',message,evidence)
                    # Mentions are hypotheses, never ownership/identity assertions.
                    for url in re.findall(r'https://(?:github\.com|gitlab\.com)/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',text):
                        url=url.removesuffix('.git');repo=graph.node('Repository',url,url.rsplit('/',2)[-2]+'/'+url.rsplit('/',1)[-1],evidence,url=url)
                        graph.edge(message,'mentions',repo,evidence,'proposed')
                if message_cap_hit:break
            if message_cap_hit:graph.issue(uri,'Message limit reached (200 per file); refine scope or split exports')
            count+=1
        except (OSError,ValueError,TypeError,AttributeError) as e:graph.issue(str(path),f'Session skipped: {type(e).__name__}')
    if scanned>=limit:graph.issue(str(root),'Session file limit reached; coverage is bounded')
    graph.stats[provider+'_sessions']=count
