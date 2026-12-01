"""Read-only repository extraction: docs, symbols and conservative DDL candidates."""
import ast
import json
import re
import sqlite3
from pathlib import Path
from urllib.parse import quote
from .core import bounded_read, canonical_url, command, files, SECRET_NAMES, EXCLUDED

SUFFIXES={'.md','.rst','.py','.rs','.go','.ts','.tsx','.sql','.json','.prisma'}


def sql_creates(text):
    """Read actual CREATE TABLE statements; token boundaries exclude quoted semicolons."""
    import sqlglot
    from sqlglot import exp
    from sqlglot.tokens import TokenType
    tokens=None
    for dialect in ('postgres','sqlite','mysql','tsql',None):
        try:tokens=sqlglot.tokenize(text,read=dialect);break
        except Exception:pass
    if tokens is None:return [],['SQL tokenization failed; source text retained']
    groups=[];current=[]
    for token in tokens:
        current.append(token)
        if token.token_type==TokenType.SEMICOLON:groups.append(current);current=[]
    if current:groups.append(current)
    creates=[];issues=[]
    for ordinal,group in enumerate(groups):
        if group[0].text.upper() in ('ALTER','DROP','RENAME'):
            issues.append('Schema-changing statement '+str(ordinal)+' retained as source; migration replay is not implemented')
        if group[0].token_type!=TokenType.CREATE or not any(t.token_type==TokenType.TABLE for t in group[:5]):continue
        ddl=text[group[0].start:group[-1].end+1];parsed=None
        for dialect in ('postgres','sqlite','mysql','tsql',None):
            try:
                candidate=sqlglot.parse_one(ddl,read=dialect)
                if isinstance(candidate,exp.Create) and candidate.args.get('kind')=='TABLE':parsed=candidate;break
            except Exception:pass
        if parsed is None:issues.append('Unsupported CREATE TABLE statement '+str(ordinal));continue
        creates.append((ordinal,group[0].start,ddl,parsed))
    return creates,issues


def extract(graph,repo,uri,data,name):
    text=data.decode('utf-8',errors='replace')
    evidence=graph.source(uri,data,'file',text[:200])
    file_id=graph.node('SourceFile',uri,name,evidence)
    graph.edge(repo,'contains',file_id,evidence)
    suffix=Path(name).suffix.lower()
    if suffix=='.py':
        try:
            tree=ast.parse(text)
            for item in ast.walk(tree):
                if isinstance(item,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
                    e=graph.source(uri,data,f'line:{item.lineno}',ast.get_docstring(item) or item.name)
                    node=graph.node('CodeSymbol',uri+':'+str(item.lineno),item.name,e,symbol_type=type(item).__name__)
                    graph.edge(file_id,'defines',node,e)
        except SyntaxError:graph.issue(uri,'Python syntax unsupported; file retained as source')
    elif suffix in ('.rs','.go','.ts','.tsx'):
        pattern=r'^\s*(?:pub(?:\([^)]*\))?\s+|export\s+)?(?:struct|enum|trait|interface|class|type|fn|function)\s+(\w+)'
        for m in re.finditer(pattern,text,re.M):
            e=graph.source(uri,data,'line:'+str(text[:m.start()].count('\n')+1),m.group(0))
            node=graph.node('CodeSymbol',uri+':'+str(m.start()),m[1],e,symbol_type='declaration-candidate')
            graph.edge(file_id,'defines',node,e)
    elif suffix in ('.md','.rst'):
        for m in re.finditer(r'^#{1,3}\s+(.+)$',text,re.M):
            e=graph.source(uri,data,'line:'+str(text[:m.start()].count('\n')+1),m[1])
            node=graph.node('ConceptCandidate',uri+':'+str(m.start()),m[1],e)
            graph.nodes[node]['status']='proposed';graph.edge(file_id,'describes',node,e,'proposed')
    elif suffix=='.sql':
        # DDL candidates only. Never execute a dump, SQL statement or source code.
        try:
            from sqlglot import exp
            statements,_=sql_creates(text)
            names=[(offset,ddl,create.this.this.sql() if isinstance(create.this,exp.Schema) else create.this.sql()) for _,offset,ddl,create in statements]
        except ImportError:
            names=[(m.start(),m.group(0),m[1]) for m in re.finditer(r'\bCREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([\w."`\[\]-]+)',text,re.I)]
        for offset,ddl,label in names:
            e=graph.source(uri,data,'line:'+str(text[:offset].count('\n')+1),ddl)
            node=graph.node('TableCandidate',uri+':'+label,label,e,extraction='Source DDL candidate; not an applied schema')
            graph.nodes[node]['status']='proposed';graph.edge(file_id,'declares',node,e,'proposed')
    elif suffix=='.json':
        try:
            obj=json.loads(text)
            if isinstance(obj,dict) and isinstance(obj.get('properties'),dict):
                for field,definition in obj['properties'].items():
                    pointer=field.replace('~','~0').replace('/','~1')
                    e=graph.source(uri,data,'json-pointer:/properties/'+pointer,field)
                    node=graph.node('SchemaField',uri+'#/properties/'+field,field,e,declared_type=definition.get('type') if isinstance(definition,dict) else None)
                    graph.edge(file_id,'declares',node,e)
        except ValueError:graph.issue(uri,'Malformed JSON; raw source text retained')


def local_repo(graph,path,limit,max_bytes):
    path=Path(path).expanduser().resolve()
    if not path.is_dir():raise ValueError('Repository source directory does not exist')
    try:
        revision=command(['git','-C',str(path),'rev-parse','HEAD']).strip()
        try:remote=canonical_url(command(['git','-C',str(path),'remote','get-url','origin']).strip())
        except ValueError:remote=None
    except ValueError:revision=None;remote=None
    key=remote or path.as_uri();e=graph.source(path.as_uri(),key+'\n'+str(revision),'repository metadata',path.name)
    repo=graph.node('Repository',key,path.name,e,url=remote,revision=revision,local_path=str(path),working_tree='Source receipts reflect file bytes, which may differ from HEAD')
    scanned=0
    for p in files(path,SUFFIXES,limit):
        scanned+=1
        try:extract(graph,repo,p.as_uri(),bounded_read(p,max_bytes),str(p.relative_to(path)))
        except (OSError,ValueError) as e:graph.issue(str(p),f'Source skipped: {type(e).__name__}')
    if scanned>=limit:graph.issue(str(path),"Source file limit reached; coverage is bounded")
    return repo


def remote_repo(graph,url,cache,limit,max_bytes,allowed_hosts):
    url=canonical_url(url)
    from urllib.parse import urlsplit
    if urlsplit(url).hostname not in allowed_hosts:raise ValueError('Git host is not on allowed_git_hosts')
    from .core import digest
    folder=cache/digest(url)[:20]
    if not folder.exists():command(['git','-c','core.hooksPath=/dev/null','clone','--bare','--depth','1','--',url,str(folder)],timeout=120)
    else:command(['git','-C',str(folder),'-c','core.hooksPath=/dev/null','fetch','--depth','1','origin'],timeout=120)
    revision=command(['git','-C',str(folder),'rev-parse','FETCH_HEAD' if (folder/'FETCH_HEAD').exists() else 'HEAD']).strip()
    e=graph.source(url,revision,'git revision',url);repo=graph.node('Repository',url,url.rsplit('/',1)[-1],e,url=url,revision=revision)
    paths=command(['git','-C',str(folder),'ls-tree','-rlz',revision]).split('\0');count=0
    for row in paths:
        if not row or '\t' not in row:continue
        metadata,name=row.split('\t',1);parts=metadata.split()
        if len(parts)<4 or parts[1]!='blob' or parts[0]=='120000' or any(p in EXCLUDED for p in Path(name).parts) or SECRET_NAMES.search(Path(name).name) or Path(name).suffix.lower() not in SUFFIXES:continue
        if int(parts[3])>max_bytes:continue
        if count>=limit:graph.issue(url,'Repository file limit reached');break
        data=command(['git','-C',str(folder),'show',revision+':'+name]).encode()
        uri=url+'/blob/'+revision+'/'+quote(name)
        extract(graph,repo,uri,data,name);count+=1


def sqlite_schema(graph,path):
    path=Path(path).expanduser().resolve()
    # mode=ro and query_only; never SELECT table data, execute triggers, or load extensions.
    db=sqlite3.connect('file:'+quote(str(path),safe='/')+'?mode=ro',uri=True)
    try:
        db.execute('PRAGMA query_only=ON');db.execute('PRAGMA trusted_schema=OFF')
        db.execute('BEGIN')
        schema=db.execute("SELECT type,name,tbl_name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
        for kind,name,owner,ddl in schema:
            raw=json.dumps([kind,name,owner,ddl]);e=graph.source(path.as_uri(),raw,'sqlite_schema:'+kind+':'+name,ddl or name)
            if hasattr(graph,'document'):
                graph.document(path.name+' / '+kind+' '+name,ddl or name,'sqlite-schema',e,path.as_uri())
            if kind!='table':
                graph.node({'view':'View','index':'Index','trigger':'Trigger'}.get(kind,'SchemaObject'),path.as_uri()+'#'+kind+':'+name,name,e,database=path.name,owner=owner,definition=ddl)
                continue
            table=graph.node('Table',path.as_uri()+'#'+name,name,e,database=path.name)
            quoted='"'+name.replace('"','""')+'"'
            for row in db.execute('PRAGMA table_info('+quoted+')'):
                col=graph.node('Column',path.as_uri()+'#'+name+'.'+row[1],row[1],e,data_type=row[2],not_null=bool(row[3]),primary_key=bool(row[5]))
                graph.edge(table,'has_column',col,e)
            for fk in db.execute('PRAGMA foreign_key_list('+quoted+')'):
                target=graph.node('Table',path.as_uri()+'#'+fk[2],fk[2],e,database=path.name)
                graph.edge(table,'references',target,e)
    finally:db.close()
