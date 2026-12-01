#!/usr/bin/env python3
"""Repeat six synthetic domains through extraction, contracts and language-skill export."""
import argparse,copy,hashlib,importlib.util,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from ontology_bridge.full_store import FullStore,check_database
from ontology_bridge.full_harvest import chosen,ingest_file
from ontology_bridge import language,schema

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path);parser.add_argument('--repeats',type=int,default=3);args=parser.parse_args()
 if not 1<=args.repeats<=10:raise SystemExit('Choose 1–10 repetitions')
 if args.output.exists():raise SystemExit('Use a fresh output directory')
 if not importlib.util.find_spec('sqlglot'):raise SystemExit("Install the schema extra first: pip install -e '.[schema]'")
 args.output.mkdir(parents=True,mode=0o700);(args.output/'.gitignore').write_text('*\n')
 suite=json.loads((ROOT/'examples/domain-exercises.json').read_text());records=[];fingerprints={};failures=[]
 for item in suite['scenarios']:
  key=f"{item['case']}/r{item['round']}"
  for repeat in range(1,args.repeats+1):
   folder=args.output/key/f'repeat-{repeat}';folder.mkdir(parents=True,mode=0o700);checks={};store=FullStore(folder/'ontology.sqlite')
   base='https://example.org/exercises/'+key;e=store.source(base,'synthetic fixture manifest');repo=store.node('Repository',base,item['case'],e)
   for name,body in item['files'].items():
    if Path(name).name!=name:raise ValueError('Fixture filenames must be simple relative names')
    raw=body.encode();uri=base+'/'+name;checks['selected:'+name]=chosen(Path(name));checks['ingested:'+name]=ingest_file(store,repo,uri,raw,name,item['case'])
    parts=store.db.execute("SELECT d.body,r.locator FROM documents d JOIN occurrences o ON o.document=d.id JOIN receipts r ON r.id=o.receipt JOIN sources s ON s.id=r.source WHERE s.uri=? AND d.role='source-code'",(uri,)).fetchall()
    ordered=sorted(parts,key=lambda r:int(re.search(r'offset:(\d+)',r['locator'])[1]));checks['text_preserved:'+name]=''.join(r['body'] for r in ordered)==body
    checks['hash_preserved:'+name]=all(r[0]==hashlib.sha256(raw).hexdigest() for r in store.db.execute('SELECT sha256 FROM sources WHERE uri=?',(uri,)))
   for kind,count in item['truth'].get('structured_expected',{}).items():checks['declared_extraction:'+kind]=store.summary()['kinds'].get(kind,0)==count
   schema.validate(item['model']);(folder/'proposed-model.ttl').write_text(schema.export(item['model'],allow_proposed=True));checks['supplied_model_contract']=True
   skills={}
   for mode in ('plain','brief','procedure'):
    profile=copy.deepcopy(item['profile']);profile['mode']=mode;result=language.generate(profile,folder/mode);v=json.loads((folder/mode/'vocabulary.json').read_text());checks['proposals_not_promoted:'+mode]=all(t['status']=='accepted' for t in v['accepted_terms']) and result['active_terms']==sum(t['status']=='accepted' for t in profile['terms']);skills[mode]=result['profile_sha256']
   store.index();rows=[tuple(r) for r in store.db.execute('SELECT id,kind,label,status,properties FROM nodes ORDER BY id')];summary=store.summary();store.close();integrity=check_database(folder/'ontology.sqlite');checks['store_integrity']=not integrity['errors']
   fingerprint=hashlib.sha256(json.dumps({'nodes':rows,'skills':skills,'summary':summary},sort_keys=True).encode()).hexdigest();checks['repeat_determinism']=key not in fingerprints or fingerprints[key]==fingerprint;fingerprints.setdefault(key,fingerprint)
   failed=[name for name,ok in checks.items() if not ok];failures.extend({'case':key,'repeat':repeat,'check':name} for name in failed)
   record={'case':item['case'],'round':item['round'],'repeat':repeat,'checks':checks,'summary':summary,'fingerprint':fingerprint,'model_origin':'Manually supplied proposed fixture model, not automatically inferred','language_test_scope':'Actual compiler/export and lifecycle checks; not model output correctness'};records.append(record);(folder/'receipt.json').write_text(json.dumps(record,indent=2))
 report={'domains':len({r['case'] for r in records}),'scenarios':len(suite['scenarios']),'repeats':args.repeats,'pipeline_executions':len(records),'skill_exports':len(records)*3,'failed_checks':failures,'scope':'Synthetic retention/extraction/contract/compiler checks. No live databases, OCR engine, autonomous semantic reconciliation or model accuracy benchmark.','runs':records}
 (args.output/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k!='runs'},indent=2));return bool(failures)
if __name__=='__main__':raise SystemExit(main())
