"""Single CLI for discovery, harvesting, lexical retrieval and human review overlays."""
import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import re
import sys
from . import __version__
from .core import Graph, now
from .connectors import discover, harvest_hf
from .sessions import harvest_sessions
from .code import local_repo, remote_repo, sqlite_schema
from .wiki import build_bundle, OKF_PIN


def dump(path,value):
    path=Path(path).expanduser();path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():raise ValueError('Refusing to replace existing file: '+str(path))
    path.write_text(json.dumps(value,indent=2)+'\n');path.chmod(0o600)


def config_read(path):
    value=json.loads(Path(path).expanduser().read_text())
    if not isinstance(value,dict):raise ValueError('Configuration must be a JSON object')
    for key in ('sessions','repositories','hf_owners','sqlite'):
        if not isinstance(value.get(key,[]),list):raise ValueError(key+' must be an array')
    return value


def graph_read(bundle):
    return json.loads((Path(bundle)/'assets/graph.json').read_text())


def check(bundle):
    bundle=Path(bundle);graph=graph_read(bundle);ids={n['id'] for n in graph['nodes']};evidence={r['id'] for r in graph['receipts']}
    errors=[]
    if len(ids)!=len(graph['nodes']):errors.append('Duplicate graph IDs')
    for n in graph['nodes']:
        if not n.get('evidence') or not set(n['evidence'])<=evidence:errors.append('Missing evidence for '+n['id'])
    for e in graph['edges']:
        if e['from'] not in ids or e['to'] not in ids or not set(e['evidence'])<=evidence:errors.append('Dangling edge or evidence')
    for file in (bundle/'concepts').glob('*.md'):
        if file.name=='index.md':continue
        text=file.read_text();front=text.split('---\n',2)
        if len(front)<3:errors.append('Missing frontmatter '+file.name);continue
        meta={k:json.loads(v) for k,v in (line.split(': ',1) for line in front[1].splitlines() if line)}
        if not meta.get('type') or meta.get('status')!='draft' or 'verified' in meta:errors.append('Unexpected extraction trust state '+file.name)
    return errors


def rank(graph,text,kind=None,limit=10):
    # BM25-like lexical ranking over local metadata/assertions, with extra label weight.
    terms=re.findall(r'\w+',text.casefold());rows=[];documents=[]
    for n in graph['nodes']:
        if kind and n['kind'].casefold()!=kind.casefold():continue
        words=re.findall(r'\w+',(n['label']+' '+n['label']+' '+json.dumps(n['properties'],ensure_ascii=False)).casefold())
        documents.append((n,Counter(words),len(words)))
    avg=sum(d[2] for d in documents)/max(1,len(documents)) or 1
    frequencies={term:sum(term in f for _,f,_ in documents) for term in set(terms)}
    for n,freq,size in documents:
        score=0
        for term in terms:
            df=frequencies[term]
            tf=freq[term];idf=math.log(1+(len(documents)-df+0.5)/(df+0.5))
            score+=idf*(tf*2.2)/(tf+1.2*(0.25+0.75*size/avg)) if tf else 0
        if score:rows.append({'id':n['id'],'kind':n['kind'],'label':n['label'],'status':n['status'],'score':round(score,4),'properties':n['properties'],'evidence':n['evidence']})
    return sorted(rows,key=lambda x:(-x['score'],x['id']))[:limit]


def run_harvest(args):
    config=config_read(args.config);out=Path(args.output).expanduser().resolve()
    if out.exists():raise ValueError('Use a fresh output generation directory; prior curation is never overwritten')
    # Avoid harvesting the output itself or an output cache from a prior generation.
    for repo in config.get('repositories',[]):
        if repo.get('path') and out==Path(repo['path']).expanduser().resolve():raise ValueError('Output cannot replace a source repository')
    graph=Graph();limits=config.get('limits',{});limit=int(limits.get('files_per_source',250));max_bytes=int(limits.get('max_file_bytes',2_000_000))
    if not 1<=limit<=10000 or not 1024<=max_bytes<=100_000_000:raise ValueError('Invalid source bounds')
    for session in config.get('sessions',[]):
        if session.get('provider') not in ('codex','claude','gemini','generic'):raise ValueError('Unsupported session provider')
        harvest_sessions(graph,session,limit,max_bytes,args.project)
    for source in config.get('repositories',[]):
        try:
            if source.get('path'):local_repo(graph,source['path'],limit,max_bytes)
            elif source.get('url'):
                if not args.network:graph.issue(source['url'],'Remote repository skipped; use --network to allow explicit source reads');continue
                # Cache outside the output bundle, never serve cloned source through the wiki.
                cache=Path(config.get('cache','~/.cache/ontology-bridge')).expanduser();cache.mkdir(parents=True,exist_ok=True,mode=0o700)
                remote_repo(graph,source['url'],cache,limit,max_bytes,config.get('allowed_git_hosts',['github.com','gitlab.com']))
        except Exception as error:
            graph.issue(source.get('path',source.get('url','repository')),'Repository read failed: '+type(error).__name__)
    for db in config.get('sqlite',[]):
        try:sqlite_schema(graph,db)
        except Exception as error:graph.issue(str(db),'Schema read failed: '+type(error).__name__)
    for service in config.get('postgres_services',[]):
        try:
            if args.network:
                from .database import postgres_schema
                postgres_schema(graph,service)
            else:graph.issue('PostgreSQL:'+service,'Named service skipped; use --network for database metadata')
        except Exception as error:graph.issue('PostgreSQL:'+service,'Schema read failed: '+type(error).__name__)
    for owner in config.get('hf_owners',[]):
        try:
            if args.network:harvest_hf(graph,owner,limit=min(limit,100))
            else:graph.issue('HF:'+owner,'Catalog skipped; use --network for public metadata')
        except Exception as error:graph.issue('HF:'+owner,'Catalog read failed: '+type(error).__name__)
    data=graph.export()
    manifest={'tool_version':__version__,'generated_at':now(),'okf_version':'0.3','okf_spec_revision':OKF_PIN,'configuration':config,'project_filter':args.project,'network_enabled':args.network,'stats':graph.stats,'node_counts':dict(Counter(n['kind'] for n in data['nodes'])),'issue_count':len(data['issues']),'privacy':'Private local output; no source upload or LLM API call. Secret redaction is best-effort.','limits':{'files_per_source':limit,'max_file_bytes':max_bytes,'messages_per_file':200},'scope':'Schema and metadata extraction plus proposed session assertions; not vendor inference or live authorization.'}
    build_bundle(out,data,manifest)
    errors=check(out)
    print(json.dumps({'output':str(out),'records':len(data['nodes']),'relationships':len(data['edges']),'issues':len(data['issues']),'integrity_errors':errors,'counts':manifest['node_counts']},indent=2))
    return 1 if errors else 0


def main(argv=None):
    parser=argparse.ArgumentParser(prog='ontology-bridge',description=__doc__)
    parser.add_argument('--version',action='version',version=__version__)
    sub=parser.add_subparsers(dest='command',required=True)
    for name in ('init','discover'):
        p=sub.add_parser(name,help='Discover explicit source metadata; never clone or upload')
        p.add_argument('--output',default='ontology-bridge.local.json');p.add_argument('--github',action='store_true');p.add_argument('--gitlab',action='store_true');p.add_argument('--hf-owner');p.add_argument('--repo',action='append',default=[])
    p=sub.add_parser('skill',help='Export the bundled unified skill into a fresh agent skills directory')
    p.add_argument('--output',required=True)
    p=sub.add_parser('demo',help='Generate a synthetic end-to-end example without personal data or network')
    p.add_argument('--output',required=True)
    p=sub.add_parser('language-skill',help='Compile an explicit domain-language profile into a fresh private skill directory')
    p.add_argument('--profile',required=True);p.add_argument('--output',required=True)
    p=sub.add_parser('table-profile',help='Profile local JSON/JSONL/CSV/TSV structure and row provenance without inferring domain meaning')
    p.add_argument('source');p.add_argument('--output',required=True)
    p.add_argument('--max-bytes',type=int,default=2_000_000);p.add_argument('--max-rows',type=int,default=10_000)
    p=sub.add_parser('harvest',help='Generate a fresh private graph and visual OKF bundle')
    p.add_argument('--config',required=True);p.add_argument('--output',required=True);p.add_argument('--network',action='store_true');p.add_argument('--project',help='Filter session cwd or text by this literal substring')
    p=sub.add_parser('full-harvest',help='Stream complete configured source snapshots into a resumable private SQLite index')
    p.add_argument('--config',required=True);p.add_argument('--output',required=True);p.add_argument('--network',action='store_true')
    p=sub.add_parser('query',help='Search local metadata with lexical ranking; no model call')
    p.add_argument('--bundle',required=True);p.add_argument('text');p.add_argument('--kind');p.add_argument('--limit',type=int,default=10)
    p.add_argument('--project',default='',help='Restrict SQLite evidence and citations to this exact project identity')
    p.add_argument('--role',default='',help='Restrict SQLite evidence to a source role, such as source-code or user')
    p=sub.add_parser('check',help='Check graph integrity and generated trust fields; use official validator for full OKF conformance')
    p.add_argument('--bundle',required=True)
    p=sub.add_parser('review',help='Write a separate explicit human review overlay; never rewrite extracted evidence')
    p.add_argument('--bundle',required=True);p.add_argument('--node',required=True);p.add_argument('--actor',required=True);p.add_argument('--decision',choices=['accepted','rejected','needs-evidence'],required=True);p.add_argument('--reason',required=True);p.add_argument('--output',required=True)
    p=sub.add_parser('serve',help='Serve only a generated private bundle on loopback')
    p.add_argument('--bundle',required=True);p.add_argument('--port',type=int,default=8765)
    args=parser.parse_args(argv)
    try:
        if args.command in ('init','discover'):
            config=discover(args.github,args.gitlab,args.hf_owner)
            config['repositories'] += [{'path':str(Path(x).expanduser().resolve())} for x in args.repo]
            config['allowed_git_hosts']=['github.com','gitlab.com'];config['limits']={'files_per_source':250,'max_file_bytes':2_000_000}
            dump(args.output,config);print('Wrote source configuration to '+str(Path(args.output).resolve())+'. Review scopes before harvesting.');return 0
        if args.command=='skill':
            import shutil
            source=Path(sys.prefix)/'share/ontology-bridge/skills/unify-ontologies'
            if not source.is_dir():source=Path(__file__).resolve().parents[1]/'skills/unify-ontologies'
            if not source.is_dir():raise ValueError('Skill data not found; use the repository skill directory')
            target=Path(args.output).expanduser()
            if target.exists():raise ValueError('Skill destination exists; preserve/review it rather than overwrite')
            shutil.copytree(source,target)
            print('Exported unified skill to '+str(target.resolve()));return 0
        if args.command=='demo':
            from .demo import build_demo
            print(json.dumps(build_demo(args.output),indent=2));return 0
        if args.command=='language-skill':
            from .language import generate
            print(json.dumps(generate(json.loads(Path(args.profile).expanduser().read_text()),args.output),indent=2));return 0
        if args.command=='table-profile':
            from .table_profile import profile
            result=profile(args.source,max_bytes=args.max_bytes,max_rows=args.max_rows)
            dump(args.output,result)
            print(json.dumps({'output':str(Path(args.output).expanduser().resolve()),'coverage':result['coverage']},indent=2));return 0
        if args.command=='harvest':return run_harvest(args)
        if args.command=='full-harvest':
            from .full_harvest import run
            config=json.loads(Path(args.config).expanduser().read_text())
            if config.get('github_repositories') and not args.network:raise ValueError('Remote repositories require --network')
            run(Path(args.config).expanduser(),Path(args.output).expanduser());return 0
        if args.command=='query':
            if (Path(args.bundle)/'ontology.sqlite').is_file():
                from .private_wiki import connection,search
                if args.kind:raise ValueError('SQLite evidence search uses source roles/projects in the visual workbench; --kind applies to pilot graph metadata')
                db=connection(Path(args.bundle))
                try:rows=search(db,args.text,project=args.project,role=args.role,limit=max(1,min(args.limit,100)))
                finally:db.close()
            else:rows=rank(graph_read(args.bundle),args.text,args.kind,max(1,min(args.limit,100)))
            print(json.dumps(rows,indent=2));return 0
        if args.command=='check':
            if (Path(args.bundle)/'ontology.sqlite').is_file():
                from .full_store import check_database
                result=check_database(Path(args.bundle)/'ontology.sqlite');print(json.dumps(result,indent=2));return bool(result['errors'])
            errors=check(args.bundle);print(json.dumps({'errors':errors,'scope':'Graph integrity and generated-output trust checks, not the full OKF conformance validator.'},indent=2));return bool(errors)
        if args.command=='review':
            if not re.fullmatch(r'human:[A-Za-z0-9_.@-]+',args.actor):raise ValueError('Supply an explicit human:<id> actor; do not infer one')
            if args.node not in {n['id'] for n in graph_read(args.bundle)['nodes']}:raise ValueError('Unknown node')
            dump(args.output,{'graph':str(Path(args.bundle).resolve()),'node':args.node,'actor':args.actor,'decision':args.decision,'reason':args.reason,'at':now(),'scope':'Review overlay, not a runtime permission or automatic OKF human verification'});return 0
        if args.command=='serve':
            import functools,http.server
            folder=Path(args.bundle).resolve()
            if (folder/'ontology.sqlite').is_file() and (folder/'wiki.html').is_file():
                from .private_wiki import serve
                serve(folder,args.port);return 0
            if not (folder/'manifest.json').is_file() or not (folder/'wiki.html').is_file():raise ValueError('Serve requires a generated bundle')
            class Handler(http.server.SimpleHTTPRequestHandler):
                def list_directory(self,path):self.send_error(403,'Directory listing disabled');return None
                def do_GET(self):
                    if self.path=='/':self.path='/wiki.html'
                    return super().do_GET()
            server=http.server.ThreadingHTTPServer(('127.0.0.1',args.port),functools.partial(Handler,directory=str(folder)))
            print(f'Local wiki: http://127.0.0.1:{args.port}/ (loopback only)',flush=True)
            try:server.serve_forever()
            finally:server.server_close()
    except (OSError,ValueError,TypeError,KeyError) as error:
        print('Error: '+str(error),file=sys.stderr);return 2
    except KeyboardInterrupt:return 130
    return 0
