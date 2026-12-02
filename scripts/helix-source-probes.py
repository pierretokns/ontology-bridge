#!/usr/bin/env python3
"""Run Helix's local source/contract tests and synthetic Ontology Bridge probes.
Public modules may be downloaded by Go. No Docker, model or user service calls.
"""
import argparse, collections, json, os, pathlib, subprocess

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--upstream',type=pathlib.Path,required=True)
    parser.add_argument('--fixtures',type=pathlib.Path,required=True)
    parser.add_argument('--output',type=pathlib.Path,required=True)
    parser.add_argument('--go',default='go')
    args=parser.parse_args()
    template=pathlib.Path(__file__).with_name('ontology_bridge_synthetic_probe_test.go').read_bytes()
    target=args.upstream/'backend/document/read/ontology_bridge_synthetic_probe_test.go'
    created=not target.exists()
    if not created and target.read_bytes()!=template:
        raise SystemExit(f'Refusing to replace an existing test: {target}')
    args.output.mkdir(parents=True,exist_ok=False)
    target.write_bytes(template)
    env=dict(os.environ,ONTOLOGY_BRIDGE_FIXTURES=str(args.fixtures.resolve()))
    command=[args.go,'test','./document/read','./ontologyagent','./reviewcards','./reviewadvice','-count=1','-json']
    (args.output/'command.json').write_text(json.dumps(command,indent=2)+'\n')
    try:
        with (args.output/'tests.jsonl').open('w') as stdout, (args.output/'tests.stderr').open('w') as stderr:
            result=subprocess.run(command,cwd=args.upstream/'backend',env=env,stdout=stdout,stderr=stderr)
    finally:
        if created: target.unlink()
    counts=collections.defaultdict(collections.Counter); packages={}; probes=[]; skips=[]
    for line in (args.output/'tests.jsonl').read_text().splitlines():
        event=json.loads(line); action=event['Action']; package=event['Package']
        if action in ('pass','fail','skip'):
            if 'Test' in event: counts[package][action]+=1
            else: packages[package]=action
        if action=='skip': skips.append(event)
        if event.get('Test')=='TestOntologyBridgeSyntheticProbe':
            message=event.get('Output',''); start=message.find('{')
            if start>=0:
                try: probes.append(json.loads(message[start:]))
                except ValueError: pass
    summary=dict(returncode=result.returncode,packages=packages,named_tests=counts,skips=skips,probe_files=len(probes))
    (args.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (args.output/'synthetic-probe-results.json').write_text(json.dumps(probes,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
    raise SystemExit(result.returncode)

if __name__=='__main__': main()
