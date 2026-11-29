"""Reproducible synthetic end-to-end example; contains no personal source data."""
import json
from pathlib import Path
import sqlite3
import tempfile
from .core import Graph
from .code import local_repo, sqlite_schema
from .sessions import harvest_sessions
from .wiki import build_bundle


def build_demo(output):
    with tempfile.TemporaryDirectory(prefix='ontology-bridge-synthetic-') as temporary:
        root=Path(temporary).resolve();repo=root/'example-project';repo.mkdir()
        (repo/'README.md').write_text('# Household security\n\n## Person and Device are different identities\n\nA grant binds a principal to one authenticated session.\n')
        (repo/'policy.py').write_text('class AuthorizationGrant:\n    """A scoped permission, not device ownership."""\n    pass\n')
        codex=root/'codex.jsonl';codex.write_text(json.dumps({'type':'response_item','payload':{'type':'message','role':'user','content':[{'type':'input_text','text':'For https://github.com/example/household-demo distinguish Person, Device, Session and Grant. A child must not inherit an adult session.'}]}})+'\n')
        claude=root/'claude.jsonl';claude.write_text(json.dumps({'type':'assistant','message':{'content':[{'type':'text','text':'Proposed model: TrafficObservation references a device; person attribution requires session evidence.'}]}})+'\n')
        db=root/'inventory.sqlite';conn=sqlite3.connect(db);conn.executescript('CREATE TABLE person(id TEXT PRIMARY KEY); CREATE TABLE device(id TEXT PRIMARY KEY); CREATE TABLE auth_session(id TEXT PRIMARY KEY, person_id TEXT REFERENCES person(id), device_id TEXT REFERENCES device(id));');conn.close()
        graph=Graph();local_repo(graph,repo,100,100000);sqlite_schema(graph,db)
        harvest_sessions(graph,{'provider':'codex','path':str(codex)},10,100000);harvest_sessions(graph,{'provider':'claude','path':str(claude)},10,100000)
        data=graph.export()
        # Only this synthetic demo can be bundled in the public site. Normalize machine paths.
        encoded=json.dumps(data).replace(root.as_uri(),'https://example.org/synthetic').replace(str(root),'/synthetic')
        data=json.loads(encoded);data['synthetic']=True
        build_bundle(Path(output),data,{'scope':'Synthetic public demonstration only','okf_version':'0.3','tool_version':'0.2.0'})
        return {'records':len(data['nodes']),'relationships':len(data['edges']),'output':str(output)}
