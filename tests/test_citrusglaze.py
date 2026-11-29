import importlib.util
import json
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('demo',ROOT/'scripts/citrusglaze_demo.py')
demo=importlib.util.module_from_spec(spec);spec.loader.exec_module(demo)
spec2=importlib.util.spec_from_file_location('bridge',ROOT/'scripts/bridge.py')
bridge=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(bridge)

class ScopedGrantTests(unittest.TestCase):
    def setUp(self):self.req,self.session,self.grant=demo.fixture()
    def test_schema_exports_without_conflating_people_and_devices(self):
        m=json.loads((ROOT/'examples/citrusglaze.json').read_text());bridge.validate(m)
        out=bridge.export(m);self.assertIn('<https://example.org/citrusglaze/Person>',out);self.assertIn('<https://example.org/citrusglaze/Device>',out)
        self.assertNotIn('owl:sameAs',out)
    def test_matching_scope_allows(self):self.assertEqual(demo.decide(self.req,self.session,self.grant),('allow','matching_scoped_grant'))
    def test_child_on_same_device_denied(self):
        session=dict(self.session,id='child-session',principal='child-demo');req=dict(self.req,session='child-session')
        self.assertEqual(demo.decide(req,session,self.grant)[1],'grant_scope_mismatch')
    def test_exclusive_expiry_and_not_yet_valid(self):
        for t in (9,15,16):self.assertEqual(demo.decide(dict(self.req,time=t),self.session,self.grant)[0],'deny')
        self.assertEqual(demo.decide(dict(self.req,time=10),self.session,self.grant)[0],'allow')
    def test_revocation_overrides_unexpired_grant(self):
        self.assertEqual(demo.decide(self.req,dict(self.session,revoked=True),self.grant)[1],'session_revoked')
        self.assertEqual(demo.decide(self.req,self.session,dict(self.grant,revoked=True))[1],'grant_revoked')
    def test_unknown_session_never_inherits_device_owner(self):self.assertEqual(demo.decide(self.req,None,self.grant),('deny','unknown_session'))
    def test_action_resource_device_session_and_policy_scopes(self):
        for key in ('action','category','device','session','policy'):
            with self.subTest(key=key):self.assertEqual(demo.decide(dict(self.req,**{key:'other'}),self.session,self.grant)[0],'deny')
    def test_no_grant_denies(self):self.assertEqual(demo.decide(self.req,self.session,None)[1],'no_grant')

if __name__=='__main__':unittest.main()
