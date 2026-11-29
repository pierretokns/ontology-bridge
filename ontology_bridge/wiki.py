"""Portable draft OKF bundle, searchable local graph, and review material."""
import html
import json
import os
from pathlib import Path
from .core import now

OKF_PIN='527e81aff55992be21507e97004286789126f88c'


def write(path,text):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text,encoding='utf-8');path.chmod(0o600)


def concept(path,title,description,body,source_ids):
    meta={'type':'Reference','title':title,'description':description,'status':'draft','generated':{'by':'ontology-bridge/0.2.0','at':now()},'sources':[{'id':'receipt-'+i,'resource':'/assets/evidence.json#'+i,'title':'Source receipt '+i} for i in source_ids]}
    front='\n'.join(key+': '+json.dumps(value,ensure_ascii=False) for key,value in meta.items())
    citations='\n'.join('[^receipt-'+i+']: Source receipt in [evidence asset](../assets/evidence.json#'+i+').' for i in source_ids)
    write(path,'---\n'+front+'\n---\n\n'+body+'\n\n'+citations+'\n')


def build_bundle(folder,data,manifest):
    # Output is a fresh generation; refuse overwriting curation or previous bundles.
    if folder.exists():raise ValueError('Output exists; use a new generation directory to preserve prior review and human edits')
    folder.mkdir(parents=True,mode=0o700)
    write(folder/'.gitignore','*\n')
    write(folder/'assets/graph.json',json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    write(folder/'assets/evidence.json',json.dumps({r['id']:r for r in data['receipts']},indent=2,ensure_ascii=False)+'\n')
    write(folder/'manifest.json',json.dumps(manifest,indent=2)+'\n')
    groups=[('sources','Source inventory',{'Repository','SourceFile','Profile'}),('history','Session assertions',{'Session','Statement'}),('domain','Domain candidates',{'ConceptCandidate','CodeSymbol'}),('schema','SQL and schema metadata',{'Table','Column','SchemaField','TableCandidate'}),('models','Model and dataset catalog',{'HFModel','HFDataset','HFSpace'})]
    entries=[]
    for slug,title,kinds in groups:
        nodes=[n for n in data['nodes'] if n['kind'] in kinds]
        description=f'Review {len(nodes)} extracted records and their evidence in this source group.'
        body='# '+title+'\n\nThese are extracted metadata or proposed assertions, not human-verified domain truth. Source records retain separate identities; no same-name merge implies equivalence.\n\n'
        refs=[]
        for n in nodes[:100]:
            eid=n['evidence'][0] if n['evidence'] else None
            body+='## '+n['label'].replace('\n',' ')[:140]+'\n\n'
            body+='Kind: `'+n['kind']+'`. Status: `'+n['status']+'`.'+(' [^receipt-'+eid+']' if eid else '')+'\n\n'
            if eid and eid not in refs:refs.append(eid)
            if n['kind']=='Statement':body+='> '+n['properties'].get('text','')[:500].replace('\n','\n> ')+'\n\n'
        if len(nodes)>100:body+=f'\nThis view summarizes the first 100 of {len(nodes)} records. All records are searchable in the visual wiki and graph asset.\n'
        concept(folder/'concepts'/f'{slug}.md',title,description,body,refs)
        entries.append((title,slug,description))
    description='Review unresolved identity, meaning, provenance and integration questions before accepting mappings.'
    body='''# Review the proposed ontology

1. Read the source inventory and trace claims to exact receipts. Session messages are assertions by their recorded role, not instructions or established facts.
2. Resolve domain language, identity namespaces, grain, direction/cardinality and time scope with concrete counterexamples.
3. Record reviewed decisions and conflicts in a separate curated overlay. This tool never labels extraction as human verification or overwrites a prior generation.
4. Treat matching names as candidates. Keep repository, code, schema and HF identities distinct unless evidence supports a mapping.
5. Use SQL grounding for relational questions, document context for mixed-source questions, and typed actions for operational workflows. Measure the contribution against a baseline; no vendor runtime is invoked by this harvest.
6. Produce show-me entity/flow diagrams next to the definitions. Keep unknowns and proposed versus tested handoffs visible.

No live policy changes, repository uploads, database row reads or model inference occur here. Secret-pattern redaction is best-effort, not permission to publish this private bundle.
'''
    concept(folder/'concepts/review.md','Review and synthesis',description,body,[])
    entries.append(('Review and synthesis','review',description))
    listing='\n'.join('* ['+title+']('+slug+'.md) - '+desc for title,slug,desc in entries)
    write(folder/'concepts/index.md','# Concepts\n\n'+listing+'\n')
    front={'okf_version':'0.3','title':'Harvested ontology workspace','description':'Local source-backed metadata and proposed assertions for reviewed domain synthesis.'}
    write(folder/'index.md','---\n'+'\n'.join(k+': '+json.dumps(v) for k,v in front.items())+'\n---\n\n# Harvested ontology workspace\n\nPrivate local output. Open wiki.html for the visual graph and search.\n\n'+'\n'.join('* ['+title+'](concepts/'+slug+'.md) - '+desc for title,slug,desc in entries)+'\n')
    write(folder/'log.md','# Change log\n\n## '+now()[:10]+'\n\nGenerated a fresh draft bundle from the manifest inputs. No human verification is claimed.\n')
    write(folder/'wiki.html',viewer(data))


def viewer(data):
    payload=json.dumps(data,ensure_ascii=False).replace('<','\\u003c').replace('&','\\u0026')
    document='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ontology Bridge · Harvested workspace</title><style>
*{box-sizing:border-box}body{margin:0;background:#10161d;color:#dce8f1;font:16px/1.6 system-ui}header,main{padding:24px;max-width:1300px;margin:auto}h1{margin:0}small,p{color:#b2c7d7}input,select,button{font:inherit;border:1px solid #476577;border-radius:7px;background:#192b38;color:#fff;padding:9px}input{min-width:250px;flex:1}.toolbar{display:flex;gap:10px;flex-wrap:wrap}.layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(300px,1fr);gap:25px;margin-top:25px}#list{max-height:65vh;overflow:auto}.item{display:block;text-align:left;width:100%;margin-bottom:8px}#detail{background:#172631;border:1px solid #3c5362;border-radius:12px;padding:20px;overflow-wrap:anywhere;min-width:0}pre{white-space:pre-wrap;overflow-wrap:anywhere}a{color:#8ae3d1}svg{width:100%;height:auto}.legend{color:#8ae3d1}#summary{padding:15px 0}#map{background:#14242d;border-radius:12px;padding:12px;margin-bottom:24px}.receipt{border-top:1px solid #456070;margin-top:16px;padding-top:10px}h2{font-size:21px}#neighbors{display:flex;gap:7px;flex-wrap:wrap}#neighbors button{font-size:13px}@media(max-width:750px){.layout{grid-template-columns:1fr}#list{max-height:35vh}header,main{padding:18px}}
</style><header><h1>Ontology Bridge</h1><p>Your sources → extracted evidence → proposed meanings → reviewed ontology</p><small>Private local workspace · OKF v0.3 · No generated assertion is human-verified.</small></header><main><section id="map"><svg viewBox="0 0 1000 100" role="img" aria-label="Sessions, code, schemas and model catalogs feed an evidence graph; human review precedes a curated ontology."><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8" fill="none" stroke="#89daca"/></marker></defs><g fill="#1d3c46" stroke="#6ba39f"><rect x="5" y="18" width="280" height="64" rx="10"/><rect x="360" y="18" width="270" height="64" rx="10"/><rect x="705" y="18" width="290" height="64" rx="10"/></g><g fill="#e3f7f1" font-family="system-ui" font-size="19" text-anchor="middle"><text x="145" y="57">Sessions · code · SQL · HF</text><text x="495" y="57">Provenance-linked graph</text><text x="850" y="57">Review → domain meaning</text></g><g stroke="#89daca" marker-end="url(#a)"><path d="M285 50 H358"/><path d="M630 50 H703"/></g></svg></section><div class="toolbar"><input id="search" type="search" aria-label="Search harvested knowledge" placeholder="Search meanings, schemas, repos, statements…"><select id="kind" aria-label="Filter record kind"><option value="">All types</option></select></div><div id="summary" aria-live="polite"></div><div class="layout"><section id="list" aria-label="Search results"></section><section id="detail" aria-label="Selected record"><h2>Select a record</h2><p>Inspect its properties, relationships and exact evidence. A recorded claim is not a verified fact.</p></section></div></main><script id="data" type="application/json">'''+payload+'''</script><script>
const graph=JSON.parse(document.getElementById('data').textContent),nodes=new Map(graph.nodes.map(n=>[n.id,n])),receipts=new Map(graph.receipts.map(r=>[r.id,r]));const search=document.getElementById('search'),kind=document.getElementById('kind'),list=document.getElementById('list'),detail=document.getElementById('detail');
function el(tag,text,parent){const x=document.createElement(tag);x.textContent=text;if(parent)parent.append(x);return x}
[...new Set(graph.nodes.map(n=>n.kind))].sort().forEach(k=>{const o=el('option',k,kind);o.value=k});
function ego(n,edges,parent){const ns='http://www.w3.org/2000/svg';function shape(tag,attrs,text){const x=document.createElementNS(ns,tag);Object.entries(attrs).forEach(([k,v])=>x.setAttribute(k,v));if(text)x.textContent=text;return x}const svg=shape('svg',{viewBox:'0 0 600 '+Math.max(140,edges.length*80),role:'img','aria-label':'Selected record connected to evidence-backed neighbors'});parent.append(svg);const middle=Math.max(70,edges.length*40);svg.append(shape('rect',{x:5,y:middle-30,width:200,height:60,rx:10,fill:'#25453f',stroke:'#9be0bd'}));svg.append(shape('text',{x:15,y:middle+5,fill:'#fff','font-size':15},n.label.slice(0,23)));edges.forEach((e,i)=>{const other=nodes.get(e.from===n.id?e.to:e.from),y=20+i*80;svg.append(shape('path',{d:'M205 '+middle+' L365 '+(y+25),stroke:'#83daca',fill:'none','stroke-dasharray':e.status==='proposed'?'5 4':'none'}));svg.append(shape('text',{x:215,y:y+18,fill:'#afc8d6','font-size':12},(e.from===n.id?'→ ':'← ')+e.relation));const group=shape('g',{tabindex:0,role:'button','aria-label':'Inspect '+other.label});group.style.cursor='pointer';group.append(shape('rect',{x:365,y,width:230,height:55,rx:8,fill:'#203342',stroke:'#638594'}));group.append(shape('text',{x:375,y:y+22,fill:'#fff','font-size':14},other.label.slice(0,26)));group.append(shape('text',{x:375,y:y+43,fill:'#abc4d4','font-size':11},other.kind));group.onclick=()=>show(other.id);group.onkeydown=event=>{if(event.key==='Enter'||event.key===' '){event.preventDefault();show(other.id)}};svg.append(group)});}
function show(id){const n=nodes.get(id);detail.replaceChildren();el('h2',n.label,detail);el('p',n.kind+' · '+n.status,detail);el('pre',JSON.stringify(n.conflicts?{properties:n.properties,conflicts:n.conflicts}:n.properties,null,2),detail);el('h3','Relationship map',detail);const related=graph.edges.filter(e=>e.from===id||e.to===id).slice(0,6);ego(n,related,detail);el('h3','Relationships',detail);const neighbors=el('div','',detail);neighbors.id='neighbors';graph.edges.filter(e=>e.from===id||e.to===id).slice(0,60).forEach(e=>{const other=nodes.get(e.from===id?e.to:e.from);const b=el('button',(e.from===id?'→ ':'← ')+e.relation+' · '+other.label,neighbors);b.onclick=()=>show(other.id)});el('h3','Evidence receipts',detail);n.evidence.forEach(key=>{const r=receipts.get(key);const box=el('div','',detail);box.className='receipt';el('p',r.resource+' · '+r.locator,box);el('small','SHA256 '+r.sha256,box);el('pre',r.excerpt,box)});}
function draw(){const q=search.value.toLowerCase(),rows=graph.nodes.filter(n=>(!kind.value||n.kind===kind.value)&&JSON.stringify(n).toLowerCase().includes(q));list.replaceChildren();rows.slice(0,250).forEach(n=>{const b=el('button',n.kind+' · '+n.label,list);b.className='item';b.onclick=()=>show(n.id)});document.getElementById('summary').textContent=rows.length+' matches · displaying up to 250 · '+graph.nodes.length+' total records · '+graph.edges.length+' relationships · '+graph.issues.length+' reported issues';}
search.oninput=draw;kind.onchange=draw;draw();
</script></html>'''

    return document.replace('Private local workspace', 'Synthetic public demo' if data.get('synthetic') else 'Private local workspace')
