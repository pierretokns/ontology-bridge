import importlib.util,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('publication',Path(__file__).resolve().parents[1]/'scripts/check_publication.py');publication=importlib.util.module_from_spec(spec);spec.loader.exec_module(publication)
class PublicationTests(unittest.TestCase):
 def test_rejects_private_home_and_email(self):
  self.assertTrue(publication.findings('docs/sample.md','/Users'+'/sample-person/private'))
  self.assertTrue(publication.findings('docs/sample.md','nobody'+'@'+'personal-domain.org'))
 def test_rejects_private_artifact_even_when_empty(self):
  self.assertTrue(publication.findings('assets/ontology.sqlite',''))
  self.assertTrue(publication.findings('inputs/records.jsonl',''))
 def test_rejects_credential_shape(self):
  self.assertTrue(publication.findings('docs/sample.md','ghp_'+'a'*30))
 def test_allows_example_data_and_canonical_project_links(self):
  self.assertFalse(publication.findings('docs/sample.md','user@example.org https://github.com/sample-owner/ontology-bridge/blob/main/README.md','sample-owner'))
 def test_rejects_other_owner_repositories(self):
  self.assertTrue(publication.findings('docs/sample.md','https://github.com/sample-owner/ontology-bridge-private','sample-owner'))
if __name__=='__main__':unittest.main()
