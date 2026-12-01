"""Failures discovered by six-domain synthetic exploration; no live services."""
import hashlib,importlib.util,json,tempfile,unittest
from pathlib import Path
from ontology_bridge.full_store import FullStore
from ontology_bridge.full_harvest import ingest_file,chosen,sql_schema
from ontology_bridge.language import validate
ROOT=Path(__file__).resolve().parents[1]
class ExerciseRegressions(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.store=FullStore(self.root/'test.sqlite');e=self.store.source('https://example.org/repo','repo');self.repo=self.store.node('Repository','repo','repo',e)
 def tearDown(self):self.store.close();self.tmp.cleanup()
 def ingest(self,name,body):return ingest_file(self.store,self.repo,'https://example.org/repo/'+name,body.encode(),name,'example')
 def tables(self):return [r[0] for r in self.store.db.execute("SELECT label FROM nodes WHERE kind='TableDefinition'")]
 @unittest.skipUnless(importlib.util.find_spec('sqlglot'),'Install the schema extra for structured DDL tests')
 def test_sql_comments_do_not_create_phantom_tables(self):
  self.ingest('schema.sql','-- CREATE TABLE phantom(id TEXT);\n/* CREATE TABLE ghost(id INT); */\nCREATE TABLE real(id INT);');self.assertEqual(self.tables(),['real'])
 @unittest.skipUnless(importlib.util.find_spec('sqlglot'),'Install the schema extra for structured DDL tests')
 def test_quoted_semicolon_is_not_a_statement_boundary(self):
  self.ingest('schema.sql',"CREATE TABLE notes(id INT, label TEXT DEFAULT 'a;b');");self.assertEqual(self.tables(),['notes']);self.assertEqual(self.store.summary()['kinds']['ColumnDefinition'],2)
 @unittest.skipUnless(importlib.util.find_spec('sqlglot'),'Install the schema extra for structured DDL tests')
 def test_final_statement_does_not_need_semicolon(self):
  self.ingest('schema.sql','CREATE TABLE readings(id INT)');self.assertEqual(self.tables(),['readings'])
 def test_existing_node_keeps_newly_learned_property(self):
  a=self.store.source('https://example.org/a','zero');b=self.store.source('https://example.org/b','unit');n=self.store.node('Reading','reading','reading',a,value=0);self.store.node('Reading','reading','reading',b,unit='C');self.assertEqual(self.store.nodes[n]['properties'],{'value':0,'unit':'C'})
 def test_json_schema_pointers_escape_reserved_characters(self):
  self.ingest('schema.json',json.dumps({'properties':{'a/b':{'type':'string'},'a~b':{'type':'number'}}}));loc={r[0] for r in self.store.db.execute('SELECT locator FROM receipts')};self.assertIn('json-pointer:/properties/a~1b',loc);self.assertIn('json-pointer:/properties/a~0b',loc)
 def test_malformed_json_has_visible_note_and_retains_text(self):
  raw='{"id":1,broken';self.ingest('sample.json',raw);self.assertEqual(self.store.db.execute('SELECT body FROM documents').fetchone()[0],raw);self.assertTrue(any('JSON' in r[0] for r in self.store.db.execute('SELECT message FROM issues')))
 def test_small_csv_is_eligible_for_normal_source_selection(self):self.assertTrue(chosen(Path('readings.csv')))
 def test_invalid_mode_returns_controlled_validation_error(self):
  profile=json.loads((ROOT/'examples/domain-language.json').read_text());profile['mode']=[];self.assertRaises(ValueError,validate,profile)
 def test_term_padding_cannot_create_second_spelling(self):
  profile=json.loads((ROOT/'examples/domain-language.json').read_text());profile['terms'][-1]['term']=' session ';self.assertRaises(ValueError,validate,profile)
 @unittest.skipUnless(importlib.util.find_spec('sqlglot'),'Install the schema extra for structured DDL tests')
 def test_python_literal_ddl_is_decoded_without_running_python(self):
  uri='https://example.org/schema.py';text="raise RuntimeError('must not execute')\nDDL = \"CREATE TABLE messages(value TEXT DEFAULT 'a;b');\"\n# CREATE TABLE phantom(id INT);\n";receipt=self.store.source(uri,text);source=self.store.receipts[receipt]['source'];sql_schema(self.store,self.repo,uri,text,source,'example');self.assertEqual(self.tables(),['messages'])
 @unittest.skipUnless(importlib.util.find_spec('sqlglot'),'Install the schema extra for structured DDL tests')
 def test_unsupported_migration_is_visible_not_silently_applied(self):
  self.ingest('schema.sql','CREATE TABLE readings(id INT); ALTER TABLE readings ADD COLUMN new_value INT;');self.assertTrue(any('migration replay' in r[0] for r in self.store.db.execute('SELECT message FROM issues')));self.assertEqual(self.store.summary()['kinds']['ColumnDefinition'],1)
if __name__=='__main__':unittest.main()
