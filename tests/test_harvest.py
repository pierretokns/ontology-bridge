import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from ontology_bridge.core import Graph, canonical_url, clean, files
from ontology_bridge.sessions import harvest_sessions
from ontology_bridge.code import local_repo, sqlite_schema
from ontology_bridge.wiki import build_bundle, viewer
from ontology_bridge.cli import check, main, rank

class HarvestTests(unittest.TestCase):
    def setUp(self):self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
    def tearDown(self):self.temp.cleanup()
    def test_codex_roles_and_redaction(self):
        rows=[{'type':'response_item','payload':{'type':'message','role':'system','content':[{'type':'text','text':'SYSTEM_ONLY'}]}},{'type':'response_item','payload':{'type':'function_call_output','output':'TOOL_ONLY'}},{'type':'response_item','payload':{'type':'message','role':'user','content':[{'type':'input_text','text':'Map Device to Person. api_key=sk-'+'abcdefghijklmnopqrstuvwxyz https://github.com/example/project'}]}}]
        p=self.root/'session.jsonl';p.write_text('\n'.join(json.dumps(r) for r in rows));g=Graph();harvest_sessions(g,{'provider':'codex','path':str(p)},10,100000)
        out=json.dumps(g.export());self.assertNotIn('SYSTEM_ONLY',out);self.assertNotIn('TOOL_ONLY',out);self.assertNotIn('sk-'+'abcdefghijklmnopqrstuvwxyz',out)
        self.assertEqual(sum(n['kind']=='Statement' for n in g.nodes.values()),1);self.assertEqual(g.edges[-1]['status'],'proposed')
    def test_missing_sources_are_reported(self):
        g=Graph();harvest_sessions(g,{'provider':'codex','path':str(self.root/'missing')},2,10000)
        self.assertEqual(len(g.issues),1)
        with self.assertRaises(ValueError):local_repo(g,self.root/'missing',2,10000)
        self.assertFalse(any(n['kind']=='Repository' for n in g.nodes.values()))
    def test_generic_message_bound_and_scanned_file_notice(self):
        p=self.root/'messages.json';p.write_text(json.dumps({'messages':[{'role':'user','content':'statement '+str(i)} for i in range(250)]}))
        g=Graph();harvest_sessions(g,{'provider':'generic','path':str(p)},10,100000)
        self.assertEqual(sum(n['kind']=='Statement' for n in g.nodes.values()),200)
        self.assertTrue(any('Message limit' in i['message'] for i in g.issues))
        g=Graph();harvest_sessions(g,{'provider':'generic','path':str(p)},1,100000,'no match for this string')
        self.assertEqual(len(g.nodes),0);self.assertTrue(any('file limit' in i['message'] for i in g.issues))
    def test_codex_internal_channels_not_ingested(self):
        from ontology_bridge.sessions import messages
        record={'type':'response_item','payload':{'type':'message','role':'assistant','channel':'analysis','content':[{'type':'output_text','text':'internal scratchpad'}]}}
        self.assertEqual(messages(record,'codex'),[])
    def test_conflicting_observations_are_not_silently_overwritten(self):
        g=Graph();a=g.source('https://example.org/a','a');b=g.source('https://example.org/b','b')
        node=g.node('ConceptCandidate','same-id','Device',a,grain='physical item');g.node('ConceptCandidate','same-id','Device',b,grain='account session')
        value=g.nodes[node];self.assertEqual(value['properties']['grain'],'physical item');self.assertEqual(value['conflicts'][0]['observed'],'account session');self.assertEqual(value['status'],'proposed')
    def test_claude_and_gemini(self):
        for provider,record in [('claude',{'type':'assistant','message':{'content':[{'type':'text','text':'A device is physical hardware.'},{'type':'tool_use','input':{'secret':'tool-only'}}]}}),('gemini',{'messages':[{'type':'user','content':'Model the inventory.'}]})]:
            p=self.root/(provider+'.json');p.write_text(json.dumps(record));g=Graph();harvest_sessions(g,{'provider':provider,'path':str(p)},10,100000)
            self.assertEqual(sum(n['kind']=='Statement' for n in g.nodes.values()),1);self.assertNotIn('tool-only',json.dumps(g.export()))
    def test_equal_names_in_different_repos_do_not_merge(self):
        g=Graph()
        for name in ('repo-a','repo-b'):
            root=self.root/name;root.mkdir();(root/'model.py').write_text('class Device:\n    """Physical endpoint."""\n    pass\n');local_repo(g,root,10,10000)
        self.assertEqual(sum(n['kind']=='CodeSymbol' for n in g.nodes.values()),2)
    def test_secret_files_and_symlinks_excluded(self):
        (self.root/'.env.json').write_text('SECRET');(self.root/'credentials.json').write_text('SECRET');(self.root/'valid.md').write_text('# Device');(self.root/'link.md').symlink_to(self.root/'valid.md')
        found=list(files(self.root,{'.md','.json'},10));self.assertEqual([x.name for x in found],['valid.md'])
    def test_sqlite_schema_only_and_unchanged(self):
        p=self.root/'demo.sqlite';db=sqlite3.connect(p);db.executescript('CREATE TABLE devices(id INTEGER PRIMARY KEY); CREATE TABLE flows(device_id INTEGER REFERENCES devices(id)); INSERT INTO devices VALUES(123987);');db.close();before=p.read_bytes();g=Graph();sqlite_schema(g,p)
        self.assertEqual(before,p.read_bytes());self.assertNotIn('123987',json.dumps(g.export()));self.assertTrue(any(e['relation']=='references' for e in g.edges));self.assertEqual(sum(n['kind']=='Column' for n in g.nodes.values()),2)
    def test_ddl_is_never_executed(self):
        (self.root/'schema.sql').write_text('CREATE TABLE devices(id int); DROP DATABASE production;');g=Graph();local_repo(g,self.root,10,10000)
        self.assertEqual(sum(n['kind']=='TableCandidate' for n in g.nodes.values()),1)
    def test_fresh_bundle_integrity_and_no_overwrite(self):
        g=Graph();e=g.source('https://example.org/schema','contents','line:1','Device');g.node('ConceptCandidate','device','Device',e)
        out=self.root/'bundle';build_bundle(out,g.export(),{'scope':'synthetic'});self.assertEqual(check(out),[]);self.assertTrue((out/'wiki.html').exists());self.assertEqual((out.stat().st_mode&0o777),0o700)
        with self.assertRaises(ValueError):build_bundle(out,g.export(),{})
    def test_html_cannot_close_data_script(self):
        g=Graph();e=g.source('https://example.org/','bytes',excerpt='</script><script>alert(1)</script>');g.node('Statement','id','</script><img src=x onerror=alert(1)>',e)
        page=viewer(g.export());self.assertNotIn('</script><script>alert(1)',page);self.assertIn('\\u003c',page)
    def test_search_returns_provenance_and_does_not_answer(self):
        g=Graph();e=g.source('https://example.org/','data');g.node('Table','devices','Physical devices',e,description='Device inventory')
        rows=rank(g.export(),'device inventory');self.assertEqual(len(rows),1);self.assertEqual(rows[0]['evidence'],[e])
    def test_remote_identity_strips_credentials(self):self.assertEqual(canonical_url('https://user:secret@example.org/example/project.git?token=secret'),'https://example.org/example/project')
    def test_offline_config_reports_skips(self):
        cfg=self.root/'config.json';cfg.write_text(json.dumps({'repositories':[{'url':'https://github.com/example/project'}],'hf_owners':['example']}));out=self.root/'bundle'
        self.assertEqual(main(['harvest','--config',str(cfg),'--output',str(out)]),0);self.assertEqual(len(json.loads((out/'assets/graph.json').read_text())['issues']),2)
    def test_postgres_metadata_namespaces_and_nullable_fields(self):
        from ontology_bridge.database import import_columns
        g=Graph();rows=[dict(table_catalog='db',table_schema=s,table_name='device',column_name='id',data_type='text',is_nullable='NO',ordinal_position=1) for s in ('public','archive')]
        import_columns(g,'metadata',rows)
        self.assertEqual(sum(n['kind']=='Table' for n in g.nodes.values()),2)
        self.assertTrue(all(not n['properties']['nullable'] for n in g.nodes.values() if n['kind']=='Column'))

    def test_invalid_review_cannot_claim_generated_human_verification(self):
        g=Graph();e=g.source('https://example.org/','data');node=g.node('Table','id','devices',e);out=self.root/'bundle';build_bundle(out,g.export(),{})
        self.assertEqual(main(['review','--bundle',str(out),'--node',node,'--actor','inferred-user','--decision','accepted','--reason','test','--output',str(self.root/'review.json')]),2)
        self.assertEqual(check(out),[])
        self.assertFalse((self.root/'review.json').exists())

if __name__=='__main__':unittest.main()
