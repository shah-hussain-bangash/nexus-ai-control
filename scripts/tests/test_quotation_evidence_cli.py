"""Isolated standard-library subprocess checks; all files and values are synthetic."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'backend'))
from nexus.quotation_review import QuotationReview, calculate
from nexus.quotation_evidence import build_evidence

SCRIPT = ROOT/'scripts'/'verify_quotation_evidence.py'


class QuotationEvidenceCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.file = self.root/'private-quotation.json'
        self.values = {'expected_version':1,'expected_content_hash':'a'*64,'currency':'AED',
            'lines':[{'description':'private-offline-input-marker','quantity':'2','unit_price':'10','stated_total':'20'}],
            'stated_subtotal':'20','tax_percent':'5','stated_tax':'1','stated_total':'21','compared_with_source':True}
        self.write_packet()

    def write_packet(self):
        request = QuotationReview(**self.values)
        result = calculate(request)
        result['source'] = {'document_id':'quotation-source','version':1,'content_hash':'a'*64,'environment':'staging'}
        self.packet = build_evidence(request,result,SimpleNamespace(org_id='northstar',id='offline-reviewer'))
        self.file.write_text(json.dumps(self.packet,ensure_ascii=True),encoding='utf-8')

    def command(self, extra=None):
        return [sys.executable,'-I','-S','-B',str(SCRIPT),str(self.file),
            '--expected-workspace','northstar','--expected-account','offline-reviewer',
            '--expected-environment','staging','--expected-document','quotation-source',
            '--expected-version','1','--expected-content-hash','a'*64,*(extra or [])]

    def run_cli(self, extra=None, env=None):
        result = subprocess.run(self.command(extra),cwd=self.root,env=env,
                                capture_output=True,text=True,timeout=20,check=False)
        self.assertNotIn('private-offline-input-marker',result.stdout+result.stderr)
        self.assertEqual(result.stderr,'')
        return result,json.loads(result.stdout)

    def test_matching_arithmetic_exit_zero_is_not_approval(self):
        process,result = self.run_cli()
        self.assertEqual(process.returncode,0)
        self.assertTrue(result['packet_consistent'])
        self.assertTrue(result['arithmetic_consistent'])
        self.assertFalse(result['authenticated_signature'])
        self.assertFalse(result['approval_granted'])

    def test_recorded_differences_have_distinct_exit_one(self):
        self.values['stated_total']='22';self.write_packet()
        process,result = self.run_cli()
        self.assertEqual(process.returncode,1)
        self.assertTrue(result['packet_consistent'])
        self.assertFalse(result['arithmetic_consistent'])

    def test_wrong_independent_labels_exit_two_without_private_output(self):
        process,result = self.run_cli(['--expected-account','different'])
        self.assertEqual(process.returncode,2)
        self.assertFalse(result['packet_consistent'])
        self.assertFalse(result['source_freshness_verified'])

    def test_changed_packet_and_malformed_json_have_fixed_failure_output(self):
        self.packet['payload']['review']['arithmetic_consistent']=False
        self.file.write_text(json.dumps(self.packet),encoding='utf-8')
        process,result = self.run_cli()
        self.assertEqual(process.returncode,2)
        self.assertEqual(result['failure'],'quotation_evidence_could_not_be_verified')
        self.file.write_bytes(b'not JSON private-offline-input-marker')
        self.assertEqual(self.run_cli()[0].returncode,2)

    def test_operator_environment_and_dotenv_are_unused(self):
        env = dict(os.environ, NEXUS_MODE='invalid-operator-mode',
                   NEXUS_DATABASE_URL='invalid-private-operator-database',
                   NEXUS_SECRET='private-operator-marker',PYTHONPATH='invalid-private-pythonpath')
        configured = self.root/'.env'
        configured.write_text('NEXUS_SECRET=private-dotenv-marker\n',encoding='utf-8')
        original = configured.read_bytes()
        process,result = self.run_cli(env=env)
        self.assertEqual(process.returncode,0)
        self.assertTrue(result['packet_consistent'])
        self.assertEqual(configured.read_bytes(),original)
        self.assertNotIn('private-operator-marker',process.stdout+process.stderr)

    def test_module_import_loads_no_api_database_provider_or_runtime_settings(self):
        code = ("import sys;sys.path.insert(0,"+repr(str(ROOT/'backend'))+");"
                "import nexus.quotation_verifier;"
                "assert not any(n in sys.modules for n in "
                "('fastapi','sqlalchemy','httpx','nexus.config','nexus.db'));"
                "print('standard-library-only')")
        result = subprocess.run([sys.executable,'-I','-S','-B','-c',code],cwd=self.root,
                                capture_output=True,text=True,timeout=20,check=False)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(result.stdout.strip(),'standard-library-only')

    def test_missing_and_oversized_file_are_fixed_exit_two(self):
        self.file.unlink()
        self.assertEqual(self.run_cli()[0].returncode,2)
        self.file.write_bytes(b'x'*65537)
        self.assertEqual(self.run_cli()[0].returncode,2)


if __name__ == '__main__':
    unittest.main()
