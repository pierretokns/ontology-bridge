"""Complete streaming source scans with explicit coverage, not pilot caps."""
import hashlib,json,os,re,shutil,subprocess,tarfile,time
from pathlib import Path
from urllib.parse import quote,urlsplit
from .core import clean,canonical_url,digest,now,SECRET_NAMES,EXCLUDED
from .sessions import messages
from .code import extract,sqlite_schema,sql_creates
from .full_store import FullStore

TEXT_EXT={'.md','.rst','.txt','.csv','.tsv','.py','.rs','.go','.ts','.tsx','.js','.jsx','.svelte','.vue','.java','.kt','.swift','.c','.cpp','.h','.hpp','.cs','.rb','.php','.proto','.graphql','.sql','.json','.prisma','.toml','.yaml','.yml','.tf','.dbml','.sh','.bash','.zsh','.fish','.ps1','.ex','.exs','.erl','.hs','.scala','.lua','.r','.jl','.ipynb','.bend'}
SKIP_DIRS=EXCLUDED|{'.next','.turbo','.mypy_cache','.pytest_cache','coverage','.ruff_cache','vendor','Pods','.gradle','Carthage'}
SKIP_FILES={'package-lock.json','pnpm-lock.yaml','yarn.lock','Cargo.lock','uv.lock','poetry.lock','bun.lockb','bun.lock'}

def progress(folder,store,stage,**extra):
    value={'at':now(),'stage':stage,**extra,**store.summary()};p=folder/'progress.json';tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(value,indent=2));tmp.replace(p);print(json.dumps({'stage':stage,**extra,'records':value['nodes'],'documents':value['documents'],'coverage':value['coverage_status']}),flush=True)

def excluded_header(prefix,provider):
    """Read only structural root/payload fields; quoted content cannot spoof a type."""
    text=prefix.decode('utf-8',errors='replace');decoder=json.JSONDecoder();fields={}
    def whitespace(i):
        while i<len(text) and text[i].isspace():i+=1
        return i
    def value(i,path):
        i=whitespace(i)
        if i>=len(text):raise ValueError('Incomplete header')
        if text[i]=='{':
            i=whitespace(i+1)
            if i<len(text) and text[i]=='}':return i+1
            while True:
                key,j=decoder.raw_decode(text,i)
                if not isinstance(key,str):raise ValueError('Invalid key')
                j=whitespace(j)
                if j>=len(text) or text[j]!=':':raise ValueError('Incomplete object')
                if key=='content' and path in ((),('payload',),('message',)):raise StopIteration
                i=value(j+1,path+(key,));i=whitespace(i)
                if i>=len(text):raise ValueError('Incomplete object')
                if text[i]=='}':return i+1
                if text[i]!=',':raise ValueError('Invalid object')
                i=whitespace(i+1)
        if text[i]=='[':
            i=whitespace(i+1)
            if i<len(text) and text[i]==']':return i+1
            while True:
                i=value(i,path+('*',));i=whitespace(i)
                if i>=len(text):raise ValueError('Incomplete array')
                if text[i]==']':return i+1
                if text[i]!=',':raise ValueError('Invalid array')
                i=whitespace(i+1)
        item,end=decoder.raw_decode(text,i)
        if path in (('type',),('payload','type'),('payload','role'),('payload','channel')):fields[path]=item
        return end
    try:value(0,())
    except (ValueError,StopIteration,RecursionError):pass
    root=fields.get(('type',));kind=fields.get(('payload','type'));role=fields.get(('payload','role'));channel=fields.get(('payload','channel'))
    if provider=='codex':
        return root in ('event_msg','turn_context') or (root=='response_item' and (kind in ('function_call_output','function_call') or role in ('system','developer') or (role=='assistant' and channel=='analysis')))
    return provider=='claude' and root in ('progress','system','attachment','queue-operation')


def session_scan(store,path,provider):
    uri=path.resolve().as_uri()
    stat=path.stat();initial=stat.st_size;version=str(initial)+'@'+str(stat.st_mtime_ns)
    if store.done(uri):
        previous=store.db.execute('SELECT details FROM coverage WHERE source=?',(uri,)).fetchone()
        meta=json.loads(previous[0]) if previous else {}
        if meta.get('snapshot_version')==version:return
    source=store.begin_source(uri,'session',{'provider':provider,'initial_size':initial},version=version)
    e=store.receipt(source,'file',provider+' session');session=store.node('Session',uri+'@'+version,path.stem,e,provider=provider)
    h=hashlib.sha256();size=0;line_no=0;accepted=0;excluded=0;malformed=0;project='';large_excluded=0
    with path.open('rb') as stream:
        while size<initial:
            first=stream.readline(min(2*1024*1024,initial-size))
            if not first:break
            size+=len(first);h.update(first);line_no+=1;data=first
            # Tool output/analysis records may be gigabytes. Stream past them, without a giant allocation.
            if not first.endswith(b'\n') and size<initial:
                prefix=first[:16384]
                definitely_excluded=excluded_header(prefix,provider)
                parts=[] if definitely_excluded else [first]
                while size<initial:
                    chunk=stream.readline(min(2*1024*1024,initial-size));size+=len(chunk);h.update(chunk)
                    if not definitely_excluded:parts.append(chunk)
                    if chunk.endswith(b'\n') or not chunk:break
                if definitely_excluded:large_excluded+=1;excluded+=1;continue
                data=b''.join(parts)
            try:r=json.loads(data)
            except (ValueError,UnicodeError):malformed+=1;continue
            if not isinstance(r,dict):malformed+=1;continue
            if r.get('type')=='session_meta':
                cwd=r.get('payload',{}).get('cwd')
                if isinstance(cwd,str):
                    project=cwd;pid=store.node('Project',cwd,Path(cwd).name,e,path=cwd);store.edge(session,'worked_in',pid,e)
            elif provider=='claude' and isinstance(r.get('cwd'),str):
                project=r['cwd']
            parsed=messages(r,provider)
            if not parsed:excluded+=1
            for index,(role,text) in enumerate(parsed):
                if not text.strip():continue
                receipt=store.receipt(source,f'line:{line_no};message:{index}',text)
                node=store.node('Statement',uri+'@'+version+f':{line_no}:{index}',text[:120],receipt,role=role,recorded_at=r.get('timestamp'),project=project)
                store.document(text[:120],text,role,receipt,project,node);store.edge(session,'contains',node,receipt,'proposed');accepted+=1
                for url in set(re.findall(r'https://(?:github\.com|gitlab\.com)/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',text)):
                    url=url.removesuffix('.git');repo=store.node('Repository',url,url.rsplit('/',2)[-2]+'/'+url.rsplit('/',1)[-1],receipt,url=url);store.edge(node,'mentions',repo,receipt,'proposed')
    meta={'provider':provider,'snapshot_version':version,'bytes_scanned':size,'initial_bytes':initial,'records_scanned':line_no,'messages_imported':accepted,'excluded_nonmessage_records':excluded,'large_nonmessage_records_streamed':large_excluded,'malformed_records':malformed,'grew_during_scan':path.stat().st_size!=initial}
    store.end_source(source,h.hexdigest(),size,meta)
    if malformed:store.issue(uri,f'{malformed} malformed/partial records; see source coverage')
    store.covered(uri,'session','partial' if malformed else 'complete',meta)

def chosen(path):
    return (path.suffix.lower() in TEXT_EXT or path.name in ('Makefile','Dockerfile','Justfile','Procfile','LICENSE')) and path.name not in SKIP_FILES and not SECRET_NAMES.search(path.name) and not any(p in SKIP_DIRS for p in path.parts)

def chunks(text,limit=6000):
    # Index complete text, in contextual windows; long messages are not silently clipped.
    for start in range(0,len(text),limit):yield start,text[start:start+limit]

def ingest_file(store,repo,uri,data,name,project):
    text=data.decode('utf-8',errors='replace')
    if '\x00' in text[:4096]:return False
    if Path(name).suffix.lower()=='.ipynb':
        notebook=json.loads(text) if text.strip() else {'cells':[]};text='\n\n'.join(''.join(cell.get('source',[])) if isinstance(cell.get('source'),list) else str(cell.get('source','')) for cell in notebook.get('cells',[]) if cell.get('cell_type') in ('code','markdown'))
        e=store.source(uri,data,'notebook code/markdown only',text[:200]);file_id=store.node('SourceFile',uri,name,e);store.edge(repo,'contains',file_id,e)
    else:extract(store,repo,uri,data,name)
    source=store.begin_source(uri,'code');h=digest(data);store.end_source(source,h,len(data),{'project':project,'path':name})
    line=1
    for start,body in chunks(text):
        receipt=store.receipt(source,f'line:{line};offset:{start}',body)
        store.document(project+' / '+name,body,'source-code',receipt,project,repo)
        line+=body.count('\n')
    if Path(name).suffix.lower()=='.sql':sql_schema(store,repo,uri,text,source,project)
    if Path(name).suffix.lower()=='.prisma':
        for m in re.finditer(r'(?m)^\s*model\s+(\w+)\s*\{([^}]+)\}',text):
            e=store.receipt(source,'line:'+str(text.count('\n',0,m.start())+1),m.group(0));table=store.node('ORMModel',uri+'#'+m[1],m[1],e,project=project);store.edge(repo,'declares',table,e)
            for line in m[2].splitlines():
                p=line.strip().split()
                if len(p)>=2 and not p[0].startswith(('//','@@')):
                    col=store.node('ORMField',uri+'#'+m[1]+'.'+p[0],p[0],e,data_type=p[1],project=project);store.edge(table,'has_field',col,e)
    return True

def sql_schema(store,repo,uri,text,source,project):
    try:import sqlglot;from sqlglot import exp
    except ImportError:store.issue(uri,'SQLGlot unavailable; only conservative DDL candidates extracted');return
    # Limit parsing to DDL statements; do not load/execute SQL or import INSERT row data.
    suffix=Path(urlsplit(uri).path).suffix.lower();blocks=[('',text)]
    if suffix=='.py':
        import ast
        try:
            tree=ast.parse(text)
            blocks=[('python-line:'+str(n.lineno)+':',n.value) for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str) and re.search(r'(?i)\bCREATE\s+TABLE\b',n.value)]
        except SyntaxError:store.issue(uri,'Python source cannot be parsed for embedded DDL; text retained');return
    elif suffix in ('.rs','.ts'):
        store.issue(uri,'Embedded DDL in this source language remains text-only; export a SQL schema for structured extraction');return
    creates=[]
    for locator,block in blocks:
        parsed_creates,issues=sql_creates(block)
        for message in issues:store.issue(uri,message)
        creates.extend((locator+str(ordinal),offset,ddl,parsed) for ordinal,offset,ddl,parsed in parsed_creates)
    for i,offset,ddl,parsed in creates:
        schema=parsed.this
        if not isinstance(schema,exp.Schema):continue
        table_name=schema.this.sql();e=store.receipt(source,'ddl:'+str(i),ddl)
        table=store.node('TableDefinition',uri+'#'+table_name,table_name,e,project=project,scope='Source declaration at this file/revision; not an applied production schema')
        store.edge(repo,'declares',table,e)
        for column in schema.expressions:
            if isinstance(column,exp.ColumnDef):
                col=store.node('ColumnDefinition',uri+'#'+table_name+'.'+column.name,column.name,e,data_type=column.args.get('kind').sql() if column.args.get('kind') else None,project=project);store.edge(table,'has_column',col,e)

def local_scan(store,spec):
    path=Path(spec['path']);uri=path.as_uri()
    if store.done(uri):
        prior=store.db.execute('SELECT details FROM coverage WHERE source=?',(uri,)).fetchone()
        if prior and json.loads(prior[0]).get('selection_version')=='full-v2':return
    if not spec.get('revision') and not spec.get('remote'):
        store.covered(uri,'local-repository','excluded',{'reason':'Build/cache .git marker, not a valid repository checkout','selection_version':'full-v2'});return
    remote=spec.get('canonical_remote');key=remote or uri;e=store.source(uri,json.dumps(spec),'checkout','Local checkout metadata')
    repo=store.node('Repository',key,path.name,e,url=remote,revision=spec.get('revision'),project=key);count=0;excluded=0;dbs=0;bytes_read=0;failures=0
    from .core import command
    tracked=command(['git','-C',str(path),'ls-files','-z','--cached','--others','--exclude-standard'],timeout=90).split('\0')
    for name in sorted(set(tracked)):
        if not name:continue
        p=path/name
        if not p.is_file() or p.is_symlink() or not chosen(Path(name)):
            excluded+=1;continue
        try:
            data=p.read_bytes();bytes_read+=len(data)
            if ingest_file(store,repo,p.as_uri(),data,name,key):count+=1
            else:excluded+=1
        except Exception as error:store.issue(p,'Code read/parse failed: '+type(error).__name__);failures+=1
    for base,dirs,names in os.walk(path,followlinks=False):
        dirs[:]=[d for d in dirs if d not in SKIP_DIRS and not d.startswith('.') and not (Path(base)/d).is_symlink() and not ((Path(base)/d/'.git').exists())]
        for name in names:
            p=Path(base)/name
            if p.is_symlink() or p.suffix.lower() not in ('.db','.sqlite','.sqlite3'):continue
            try:sqlite_schema(store,p);dbs+=1
            except Exception as error:store.issue(p,'SQLite metadata unavailable: '+type(error).__name__);failures+=1
    store.covered(uri,'local-repository','partial' if failures else 'complete',{'selection_version':'full-v2','files_read':count,'bytes':bytes_read,'excluded_generated_binary_secret_or_dependency_files':excluded,'sqlite_databases':dbs,'failures':failures,'remote':remote,'revision':spec.get('revision')})

def is_data_artifact(full,name,size):
    path=Path(name);suffix=path.suffix.lower();lower=path.name.lower()
    if suffix not in ('.txt','.json','.csv','.tsv'):return False
    if any(word in lower for word in ('config','schema','manifest','package','setting','metadata')):return False
    if suffix=='.json' and re.fullmatch(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\.json',lower):return True
    return size>2_000_000 or ('blocklist' in full.lower() and lower not in ('requirements.txt','dev.requirements.txt')) or any(p.lower() in ('data','datasets','raw_data','raw','processed') for p in path.parts[:-1])


def expanded_tree(full,revision,store,data_collection_paths=()):
    from .core import command
    pending=[('',revision)];entries=[];collections=[]
    while pending:
        prefix,sha=pending.pop()
        if prefix:
            recursive=json.loads(command(['gh','api','repos/'+full+'/git/trees/'+sha+'?recursive=1'],timeout=90))
            if not recursive.get('truncated'):
                entries.extend(dict(item,path=prefix+item['path']) for item in recursive.get('tree',[]) if item['type']!='tree')
                continue
        part=json.loads(command(['gh','api','repos/'+full+'/git/trees/'+sha],timeout=90))
        for item in part.get('tree',[]):
            name=prefix+item['path'];value=dict(item,path=name)
            if item['type']=='tree':
                if item['path'].lower() in ('data','datasets','raw_data','raw','processed') or item['path'] in SKIP_DIRS or name in data_collection_paths:
                    collections.append(value);continue
                pending.append((name+'/',item['sha']))
            else:entries.append(value)
    for item in collections:
        uri='https://github.com/'+full+'/tree/'+revision+'/'+quote(item['path']);e=store.source(uri,json.dumps(item),'data collection tree','Raw data directory inventoried by Git tree SHA; not ingested as source-code rows')
        store.node('DataCollection',uri,item['path'],e,git_tree=item['sha'],scope='Raw data collection, not source code or SQL schema')
    return {'tree':entries,'truncated':False,'data_collections':len(collections)}


def source_blobs(full,selected,blobs):
    """Batch small UTF-8 blobs; verify Git hashes and fall back to binary-safe REST."""
    import base64
    from concurrent.futures import ThreadPoolExecutor
    from collections import deque
    from .core import command
    names=sorted(selected);owner,name=full.split('/',1)
    def fetch(batch):
        fields=' '.join('b'+str(i)+':object(oid:'+json.dumps(blobs[n]['sha'])+'){... on Blob{text isTruncated}}' for i,n in enumerate(batch))
        query='{repository(owner:'+json.dumps(owner)+',name:'+json.dumps(name)+'){'+fields+'}}'
        try:return (json.loads(command(['gh','api','graphql','-f','query='+query],timeout=90)).get('data') or {}).get('repository') or {}
        except (ValueError,TypeError):return {}
    batches=iter(names[offset:offset+32] for offset in range(0,len(names),32))
    # Workers only read network data. All SQLite mutations stay on the calling thread.
    with ThreadPoolExecutor(max_workers=4) as executor:
        pending=deque()
        for _ in range(4):
            batch=next(batches,None)
            if batch:pending.append((batch,executor.submit(fetch,batch)))
        while pending:
            batch,future=pending.popleft();values=future.result()
            following=next(batches,None)
            if following:pending.append((following,executor.submit(fetch,following)))
            for i,n in enumerate(batch):
                try:
                    value=values.get('b'+str(i)) or {};text=value.get('text');data=text.encode('utf-8') if isinstance(text,str) else None
                    if data is None or value.get('isTruncated') or hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=blobs[n]['sha']:
                        payload=json.loads(command(['gh','api','repos/'+full+'/git/blobs/'+blobs[n]['sha']],timeout=90));data=base64.b64decode(payload['content'])
                    if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=blobs[n]['sha']:raise ValueError('Git blob hash mismatch')
                    yield n,data,None
                except Exception as error:yield n,None,type(error).__name__


def github_scan(store,row):
    full=row['full_name'];url=row['html_url'];key='github:'+full
    if store.done(key):
        prior=store.db.execute('SELECT details FROM coverage WHERE source=?',(key,)).fetchone()
        if prior and json.loads(prior[0]).get('selection_version')=='full-v2':return
    if not row.get('size') or not row.get('default_branch'):
        e=store.source(url,'empty','repository','Empty repository');store.node('Repository',url,full,e,url=url);store.covered(key,'github-repository','empty',{'selection_version':'full-v2'});return
    from .core import command
    revision=json.loads(command(['gh','api','repos/'+full+'/commits/'+quote(row['default_branch'],safe='')]))['sha']
    tree=json.loads(command(['gh','api','repos/'+full+'/git/trees/'+revision+'?recursive=1'],timeout=90))
    if tree.get('truncated'):tree=expanded_tree(full,revision,store,row.get('data_collection_paths',()))
    blobs={n['path']:n for n in tree.get('tree',[]) if n['type']=='blob'}
    selected={name for name in blobs if blobs[name].get('mode')!='120000' and chosen(Path(name))}
    artifacts={name for name in selected if is_data_artifact(full,name,blobs[name].get('size',0))}
    selected-=artifacts
    e=store.source(url,revision,'git revision',full);repo=store.node('Repository',url,full,e,url=url,revision=revision,project=url)
    count=0;bytes_read=0;found=set();failures=0
    for name in artifacts:
        item=blobs[name];ref=url+'/blob/'+revision+'/'+quote(name);receipt=store.source(ref,json.dumps(item),'git blob metadata','Large data artifact; inventoried, not imported as rows')
        artifact=store.node('DataArtifact',ref,name,receipt,bytes=item.get('size'),git_blob=item['sha'],scope='Data artifact metadata; code/schema harvest does not import raw dataset rows');store.edge(repo,'contains',artifact,receipt)
    if row.get('size',0)>500000:
        for name,data,error in source_blobs(full,selected,blobs):
            try:
                if error:raise ValueError(error)
                found.add(name);bytes_read+=len(data)
                if ingest_file(store,repo,url+'/blob/'+revision+'/'+quote(name),data,name,url):count+=1
            except Exception as error:store.issue(url+'/'+name,'Git blob read/parse failed: '+type(error).__name__);failures+=1
        store.covered(key,'github-repository','partial' if failures or tree.get('truncated') else 'complete',{'selection_version':'full-v2','revision':revision,'selected_files':len(selected),'files_read':count,'bytes':bytes_read,'large_data_artifacts_inventoried':len(artifacts),'parse_failures':failures,'all_tree_entries':len(blobs),'method':'Selected source blobs, no multi-gigabyte dataset archive'})
        return
    # gh follows the authenticated archive redirect; no token is printed or copied.
    process=subprocess.Popen(['gh','api','repos/'+full+'/tarball/'+revision],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    try:
        with tarfile.open(fileobj=process.stdout,mode='r|gz') as archive:
            for item in archive:
                if not selected or found==selected:break
                parts=item.name.split('/',1)
                if len(parts)<2:continue
                name=parts[1]
                if name not in selected or not item.isfile():continue
                stream=archive.extractfile(item)
                if not stream:continue
                data=stream.read();found.add(name);bytes_read+=len(data)
                try:
                    if ingest_file(store,repo,url+'/blob/'+revision+'/'+quote(name),data,name,url):count+=1
                except Exception as error:store.issue(url+'/'+name,'Remote parse failed: '+type(error).__name__);failures+=1
        missing=sorted(selected-found)
        if missing:store.issue(url,f'{len(missing)} selected archive files unavailable')
        store.covered(key,'github-repository','partial' if missing or failures or tree.get('truncated') else 'complete',{'selection_version':'full-v2','revision':revision,'selected_files':len(selected),'files_read':count,'bytes':bytes_read,'missing':missing[:100],'parse_failures':failures,'all_tree_entries':len(tree.get('tree',[]))})
    finally:
        process.stdout.close()
        try:process.wait(timeout=2)
        except subprocess.TimeoutExpired:process.terminate();process.wait(timeout=10)

def run(config_path,output):
    config=json.loads(Path(config_path).read_text());folder=Path(output).resolve();folder.mkdir(parents=True,exist_ok=True,mode=0o700);(folder/'.gitignore').write_text('*\n')
    store=FullStore(folder/'ontology.sqlite');started=now()
    for provider,root in config['session_roots'].items():
        paths=sorted(Path(root).rglob('*.jsonl'))
        progress(folder,store,'sessions',provider=provider,total_files=len(paths))
        for i,path in enumerate(paths):
            try:session_scan(store,path,provider.split('-')[0])
            except Exception as error:store.issue(path,'Session failure: '+type(error).__name__);store.covered(str(path),'session','failed',{'error':type(error).__name__})
            if i%20==0:progress(folder,store,'sessions',provider=provider,files_completed=i+1,total_files=len(paths))
    for i,spec in enumerate(config['local_checkouts']):
        try:local_scan(store,spec)
        except Exception as error:store.issue(spec['path'],'Local repository failure: '+type(error).__name__);store.covered(Path(spec['path']).as_uri(),'local-repository','failed',{'error':type(error).__name__})
        if i%5==0:progress(folder,store,'local-repositories',completed=i+1,total=len(config['local_checkouts']))
    for i,row in enumerate(config['github_repositories']):
        try:github_scan(store,row)
        except Exception as error:store.issue(row['html_url'],'GitHub read failure: '+type(error).__name__);store.covered('github:'+row['full_name'],'github-repository','failed',{'error':type(error).__name__})
        progress(folder,store,'github-repositories',completed=i+1,total=len(config['github_repositories']))
        if shutil.disk_usage(folder).free<2_000_000_000:raise RuntimeError('Disk reserve reached; resume after space is available')
    hf=config.get('hf_catalog')
    if hf:
        data=json.loads(Path(hf).read_text());owner=data['owner']
        for kind,rows in data['assets'].items():
            for asset in rows:
                url=asset['url'];e=store.source(url,json.dumps(asset),'catalog metadata',asset.get('card_excerpt',''))
                n=store.node(kind,url,asset['id'],e,**{k:v for k,v in asset.items() if k not in ('id','card_excerpt')})
                store.document(asset['id'],json.dumps(asset,ensure_ascii=False),'hf-card',e,'hf:'+owner,n)
        store.covered('hf:'+owner,'hugging-face','complete',{'assets':{k:len(v) for k,v in data['assets'].items()},'scope':'Authenticated owned catalog and cards; no model weights'})
    progress(folder,store,'building-index');store.index();progress(folder,store,'harvest-complete',started_at=started)
    report={'started_at':started,'completed_at':now(),**store.summary()};(folder/'harvest-report.json').write_text(json.dumps(report,indent=2));store.close()
