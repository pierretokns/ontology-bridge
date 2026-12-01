import json,hashlib,sqlite3,tempfile,unittest
from pathlib import Path
from ontology_bridge.full_store import FullStore,check_database
from ontology_bridge.full_harvest import session_scan,excluded_header,ingest_file
from ontology_bridge.private_wiki import search,document
from ontology_bridge.code import sqlite_schema

class FullHarvestTests(unittest.TestCase):
 def setUp(self):self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.store=FullStore(self.root/'graph.sqlite')
 def tearDown(self):self.store.close();self.temp.cleanup()
 def record(self,text,role='user',channel=None):
  payload={'type':'message','role':role,'content':[{'type':'input_text','text':text}]}
  if channel:payload['channel']=channel
  return {'type':'response_item','payload':payload}
 def test_no_200_message_cap(self):
  p=self.root/'history.jsonl';p.write_text('\n'.join(json.dumps(self.record('message '+str(i))) for i in range(350))+'\n');session_scan(self.store,p,'codex')
  self.assertEqual(self.store.db.execute("SELECT count(*) FROM nodes WHERE kind='Statement'").fetchone()[0],350)
 def test_content_cannot_spoof_excluded_record_type(self):
  r=self.record('function_call_output');r['payload']['metadata']={'type':'function_call_output','role':'developer'};r['payload']['content'].append({'type':'input_text','text':'x'*2200000})
  p=self.root/'big.jsonl';p.write_text(json.dumps(r)+'\n');session_scan(self.store,p,'codex')
  self.assertEqual(self.store.db.execute('SELECT count(*) FROM documents').fetchone()[0],1)
  self.assertGreater(self.store.db.execute('SELECT length(body) FROM documents').fetchone()[0],2200000)
 def test_excluded_large_analysis_still_hashes_whole_source(self):
  p=self.root/'analysis.jsonl';p.write_text(json.dumps(self.record('private-internal-sentinel'*120000,'assistant','analysis'))+'\n'+json.dumps(self.record('Public user intent'))+'\n');session_scan(self.store,p,'codex')
  self.assertEqual(self.store.db.execute('SELECT count(*) FROM documents').fetchone()[0],1)
  self.assertEqual(self.store.db.execute('SELECT sha256 FROM sources LIMIT 1').fetchone()[0],hashlib.sha256(p.read_bytes()).hexdigest())
 def test_content_versions_keep_immutable_receipt_hashes(self):
  a=self.store.source('https://example.org/source','old','line:1','old');b=self.store.source('https://example.org/source','new','line:1','new')
  self.assertNotEqual(a,b);self.assertEqual(self.store.receipts[a]['sha256'],hashlib.sha256(b'old').hexdigest());self.assertEqual(self.store.receipts[b]['excerpt'],'new')
 def test_property_conflict_retained(self):
  a=self.store.source('https://example.org/a','a');b=self.store.source('https://example.org/b','b');n=self.store.node('ConceptCandidate','id','Device',a,grain='hardware');self.store.node('ConceptCandidate','id','Device',b,grain='account')
  self.assertEqual(len(self.store.nodes[n]['conflicts']),1)
 def test_project_filter_does_not_relabel_other_project_sources(self):
  for name in ('project-A','project-B'):
   e=self.store.source('https://example.org/'+name,'body',excerpt='shared device semantics');n=self.store.node('SourceFile',name,name,e);self.store.document(name+' original title','shared device semantics','source-code',e,name,n)
  self.store.index();rows=search(self.store.db,'device','project-B');self.assertEqual(len(rows),1);self.assertIn('project-B',rows[0]['title']);self.assertTrue(all(r['project']=='project-B' for r in rows[0]['sources']))
  detail=document(self.store.db,rows[0]['id'],'project-B');self.assertTrue(all(r['project']=='project-B' for r in detail['sources']))
 def test_changed_session_gets_new_snapshot_and_preserves_old_hash(self):
  p=self.root/'append.jsonl';p.write_text(json.dumps(self.record('first'))+'\n');session_scan(self.store,p,'codex');old_sha=hashlib.sha256(p.read_bytes()).hexdigest()
  with p.open('a') as f:f.write(json.dumps(self.record('second'))+'\n')
  session_scan(self.store,p,'codex');self.assertEqual(self.store.db.execute('SELECT count(*) FROM documents').fetchone()[0],2)
  self.assertIn(old_sha,[r[0] for r in self.store.db.execute('SELECT sha256 FROM sources')])
 def test_integrity_check_rejects_broken_provenance_links(self):
  e=self.store.source('https://example.org/source','text');n=self.store.node('SourceFile','file','file',e);self.store.db.commit()
  self.assertEqual(check_database(self.store.path)['errors'],[])
  self.store.edge(n,'references','missing-node',e);self.store.db.commit()
  self.assertEqual(check_database(self.store.path)['counts']['dangling_edges'],1)
 def test_sqlite_views_indexes_and_triggers_without_reading_rows(self):
  path=self.root/'source.sqlite';db=sqlite3.connect(path)
  db.executescript('CREATE TABLE readings(id INTEGER, value TEXT); CREATE VIEW recent AS SELECT id FROM readings; CREATE INDEX readings_id ON readings(id); CREATE TRIGGER keep_reading AFTER INSERT ON readings BEGIN SELECT 1; END; INSERT INTO readings VALUES(1,"never-import-this-row");');db.close();before=path.read_bytes()
  sqlite_schema(self.store,path)
  self.assertEqual(path.read_bytes(),before)
  self.assertTrue({'View','Index','Trigger','Table','Column'} <= set(self.store.summary()['kinds']))
  self.assertNotIn('never-import-this-row',' '.join(r[0] for r in self.store.db.execute('SELECT body FROM documents')))
 def test_empty_notebook_preserves_source_without_parse_failure(self):
  e=self.store.source('https://example.org/repo','repo');repo=self.store.node('Repository','repo','repo',e)
  uri='https://example.org/repo/empty.ipynb'
  self.assertTrue(ingest_file(self.store,repo,uri,b'','empty.ipynb','repo'))
  self.assertEqual(self.store.db.execute('SELECT sha256 FROM sources WHERE uri=?',(uri,)).fetchone()[0],hashlib.sha256(b'').hexdigest())
  self.assertEqual(self.store.db.execute('SELECT count(*) FROM documents').fetchone()[0],0)

if __name__=='__main__':unittest.main()
