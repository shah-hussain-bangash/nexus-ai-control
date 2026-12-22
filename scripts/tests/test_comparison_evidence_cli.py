"""Isolated pair verifier subprocess checks use only synthetic private files."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'backend'))
from nexus.quotation_comparison import QuotationComparison, comparison_result
from nexus.quotation_review import calculate
from nexus.comparison_evidence import build_comparison_evidence

SCRIPT=ROOT/'scripts'/'verify_comparison_evidence.py'

class ComparisonEvidenceCliTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.file=self.root/'private-comparison.json'
        self.values={'quotes':[],'item_refs':['sensor-1'],'compared_scope':True}
        for document,label,hash_value,price,line,tax,total in (
            ('first-source','First quotation','a'*64,'10','20','1','21'),
            ('second-source','Second quotation','b'*64,'9','18','0.90','18.90')):
            self.values['quotes'].append({'document_id':document,'label':label,'values':{
                'expected_version':1,'expected_content_hash':hash_value,'currency':'AED',
                'lines':[{'description':'private-offline-input-marker','quantity':'2','unit_price':price,'stated_total':line}],
                'stated_subtotal':line,'tax_percent':'5','stated_tax':tax,'stated_total':total,'compared_with_source':True}})
        self.write_packet()

    def write_packet(self):
        request=QuotationComparison(**self.values);reviews=[]
        for quote in request.quotes:
            review=calculate(quote.values)
            review['source']={'document_id':quote.document_id,'version':1,
                              'content_hash':quote.values.expected_content_hash,'environment':'staging'}
            reviews.append(review)
        result=comparison_result(request,reviews,{'workspace_id':'northstar','account_id':'offline-reviewer','environment':'staging'})
        self.packet=build_comparison_evidence(request,result,SimpleNamespace(org_id='northstar',id='offline-reviewer'))
        self.file.write_text(json.dumps(self.packet,ensure_ascii=True),encoding='utf-8')

    def command(self,extra=None):
        return [sys.executable,'-I','-S','-B',str(SCRIPT),str(self.file),
            '--expected-workspace','northstar','--expected-account','offline-reviewer','--expected-environment','staging',
            '--expected-first-document','first-source','--expected-first-version','1',
            '--expected-first-content-hash','a'*64,'--expected-first-label','First quotation',
            '--expected-second-document','second-source','--expected-second-version','1',
            '--expected-second-content-hash','b'*64,'--expected-second-label','Second quotation',
            '--expected-item-ref','sensor-1',*(extra or [])]

    def run_cli(self,extra=None,env=None):
        process=subprocess.run(self.command(extra),cwd=self.root,env=env,capture_output=True,text=True,timeout=20,check=False)
        self.assertEqual(process.stderr,'')
        for marker in ('private-offline-input-marker','first-source','offline-reviewer','sensor-1','a'*64):
            self.assertNotIn(marker,process.stdout+process.stderr)
        return process,json.loads(process.stdout)

    def test_comparable_snapshot_exits_zero_without_approval_or_authenticity(self):
        process,result=self.run_cli()
        self.assertEqual(process.returncode,0);self.assertTrue(result['packet_consistent'])
        self.assertTrue(result['comparable']);self.assertFalse(result['approval_granted'])
        self.assertFalse(result['authenticated_signature'])

    def test_incompatible_currency_exits_one_and_keeps_consistent_packet(self):
        self.values['quotes'][1]['values']['currency']='USD';self.write_packet()
        process,result=self.run_cli()
        self.assertEqual(process.returncode,1);self.assertTrue(result['packet_consistent'])
        self.assertFalse(result['comparable']);self.assertTrue(result['arithmetic_consistent'])

    def test_recorded_arithmetic_difference_exits_one(self):
        self.values['quotes'][1]['values']['stated_total']='19';self.write_packet()
        process,result=self.run_cli()
        self.assertEqual(process.returncode,1);self.assertTrue(result['packet_consistent'])
        self.assertFalse(result['arithmetic_consistent'])

    def test_wrong_independent_second_pin_or_basket_exits_two(self):
        for extra in (['--expected-second-version','2'],['--expected-second-label','Other quotation'],
                      ['--expected-account','other'],['--expected-item-ref','other']):
            process,result=self.run_cli(extra)
            self.assertEqual(process.returncode,2);self.assertFalse(result['packet_consistent'])
            self.assertEqual(result['failure'],'comparison_evidence_could_not_be_verified')

    def test_changed_packet_and_invalid_json_use_fixed_failure_output(self):
        self.packet['payload']['comparison']['lower_entered_total']='first'
        self.file.write_text(json.dumps(self.packet),encoding='utf-8')
        self.assertEqual(self.run_cli()[0].returncode,2)
        self.file.write_bytes(b'not JSON private-offline-input-marker')
        self.assertEqual(self.run_cli()[0].returncode,2)

    def test_operator_environment_and_dotenv_are_unused(self):
        env=dict(os.environ,NEXUS_MODE='invalid-operator-mode',NEXUS_SECRET='private-operator-marker',
                 NEXUS_DATABASE_URL='invalid-private-database',PYTHONPATH='invalid-private-pythonpath')
        configured=self.root/'.env';configured.write_text('NEXUS_SECRET=private-dotenv-marker\n',encoding='utf-8')
        original=configured.read_bytes()
        process,result=self.run_cli(env=env)
        self.assertEqual(process.returncode,0);self.assertTrue(result['packet_consistent'])
        self.assertEqual(configured.read_bytes(),original)
        self.assertNotIn('private-operator-marker',process.stdout+process.stderr)

    def test_import_loads_no_api_database_provider_or_runtime_settings(self):
        code=("import sys;sys.path.insert(0,"+repr(str(ROOT/'backend'))+");import nexus.comparison_verifier;"
              "assert not any(n in sys.modules for n in ('fastapi','pydantic','sqlalchemy','httpx','nexus.config','nexus.db'));"
              "print('standard-library-only')")
        process=subprocess.run([sys.executable,'-I','-S','-B','-c',code],cwd=self.root,capture_output=True,text=True,timeout=20,check=False)
        self.assertEqual(process.returncode,0,process.stderr);self.assertEqual(process.stdout.strip(),'standard-library-only')

    def test_missing_oversized_and_directory_inputs_exit_two(self):
        self.file.unlink();self.assertEqual(self.run_cli()[0].returncode,2)
        self.file.write_bytes(b'x'*131073);self.assertEqual(self.run_cli()[0].returncode,2)
        self.file.unlink();self.file.mkdir();self.assertEqual(self.run_cli()[0].returncode,2)

if __name__=='__main__':
    unittest.main()
