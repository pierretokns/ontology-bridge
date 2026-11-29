"""Provenance graph and bounded, explicit source processing."""
import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

MAX_BYTES = 2_000_000
EXCLUDED = {'.git','.hg','.svn','node_modules','target','dist','build','.venv','venv','__pycache__','.ontology-bridge','site'}
SECRET_NAMES = re.compile(r'(^\.env($|\.)|(^|[-_.])(credentials?|secrets?|tokens?|id_rsa|id_ed25519)([-_.]|$)|\.(pem|key|p12|pfx)$)',re.I)
TOKEN = re.compile(r'(?i)\b(?:sk-[a-z0-9_-]{12,}|gh[pousr]_[a-z0-9_]{12,}|github_pat_[a-z0-9_]+|hf_[a-z0-9]{15,}|AIza[a-z0-9_-]{20,}|AKIA[A-Z0-9]{16})\b')
ASSIGNMENT = re.compile(r'(?im)((?:api[_-]?key|access[_-]?token|password|secret)\s*[=:]\s*)[^\s,;]+')


def now():return datetime.now(timezone.utc).isoformat()
def digest(data):return hashlib.sha256(data if isinstance(data,bytes) else data.encode()).hexdigest()
def clean(text):
    text=TOKEN.sub('[REDACTED]',str(text))
    text=ASSIGNMENT.sub(r'\1[REDACTED]',text)
    text=re.sub(r'-----BEGIN [^-]*PRIVATE KEY-----.*?-----END [^-]*PRIVATE KEY-----','[REDACTED PRIVATE KEY]',text,flags=re.S)
    return text


def canonical_url(value):
    value=value.strip()
    m=re.fullmatch(r'git@([A-Za-z0-9.-]+):([^\s]+)',value)
    if m:value='https://'+m[1]+'/'+m[2]
    p=urlsplit(value)
    if p.scheme!='https' or not p.hostname:raise ValueError('Only HTTPS repository URLs are supported')
    path=p.path.removesuffix('.git').rstrip('/')
    if not path or any(x in ('.','..') for x in path.split('/')):raise ValueError('Invalid repository path')
    return urlunsplit(('https',p.hostname.lower()+(':'+str(p.port) if p.port else ''),path,'',''))


def command(args,cwd=None,timeout=45):
    # Never use a shell or forward command stderr (which may contain auth material).
    env=dict(os.environ,GIT_TERMINAL_PROMPT='0',GIT_CONFIG_NOSYSTEM='1')
    try:
        result=subprocess.run(args,cwd=cwd,env=env,capture_output=True,timeout=timeout)
    except subprocess.TimeoutExpired:
        raise ValueError(f'{Path(args[0]).name} exceeded its read timeout') from None
    if result.returncode:raise ValueError(f'{Path(args[0]).name} failed (exit {result.returncode}); check local access')
    return result.stdout.decode('utf-8',errors='replace')


class Graph:
    def __init__(self):self.nodes={};self.edges=[];self.receipts={};self.issues=[];self.stats={};self._edges_seen=set()
    def source(self,uri,content,locator='',excerpt='',content_hash=None):
        sha=content_hash or digest(content);key=digest(uri+'\0'+locator+'\0'+sha)[:24]
        self.receipts[key]={'id':key,'resource':uri,'sha256':sha,'locator':locator,'excerpt':clean(excerpt)[:1200]}
        return key
    def node(self,kind,key,label,evidence,**props):
        id='urn:ontology-bridge:'+kind.lower()+':'+digest(key)[:24]
        current=self.nodes.setdefault(id,{'id':id,'kind':kind,'label':clean(label),'properties':{},'evidence':[],'status':'extracted'})
        for name,value in props.items():
            if name in current['properties'] and current['properties'][name]!=value:
                conflict={'property':name,'previous':current['properties'][name],'observed':value,'evidence':evidence}
                if conflict not in current.setdefault('conflicts',[]):current['conflicts'].append(conflict)
                current['status']='proposed'
            else:current['properties'][name]=value
        if evidence and evidence not in current['evidence']:current['evidence'].append(evidence)
        return id
    def edge(self,source,relation,target,evidence,status='extracted'):
        value={'from':source,'relation':relation,'to':target,'evidence':[evidence] if evidence else [],'status':status}
        key=(source,relation,target,evidence,status)
        if key not in self._edges_seen:
            self._edges_seen.add(key);self.edges.append(value)
    def issue(self,source,message):self.issues.append({'source':clean(str(source)),'message':message})
    def export(self):
        return {'graph_version':'0.2','generated_at':now(),'okf_version':'0.3','nodes':sorted(self.nodes.values(),key=lambda n:n['id']),'edges':self.edges,'receipts':list(self.receipts.values()),'issues':self.issues,'trust':'Extraction is not human verification; mappings and session claims remain proposals.'}


def files(root,suffixes,limit):
    root=Path(root).expanduser().resolve()
    if not root.exists():return
    if root.is_file():
        if root.suffix.lower() in suffixes and not SECRET_NAMES.search(root.name):yield root
        return
    count=0
    for base,dirs,names in os.walk(root,followlinks=False):
        dirs[:]=sorted(d for d in dirs if d not in EXCLUDED and not (Path(base)/d).is_symlink())
        for name in sorted(names):
            p=Path(base)/name
            if p.is_symlink() or p.suffix.lower() not in suffixes or SECRET_NAMES.search(name):continue
            yield p;count+=1
            if count>=limit:return


def bounded_read(path,limit=MAX_BYTES):
    if path.is_symlink():raise ValueError('Symlink source is not followed')
    if path.stat().st_size>limit:raise ValueError('Source exceeds configured byte limit')
    return path.read_bytes()
