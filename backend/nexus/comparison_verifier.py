"""Offline unsigned two-quotation consistency checks; standard library only."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import sys
from .evidence_verifier import (
    InvalidEvidence, require, fields, integer, utc, sha256, parse_report, verify_scope, checksum,
)
from .quotation_verifier import canonical, unicode_text
from .quotation_values import calculate_values, InvalidQuotationValues
from .comparison_values import validate_comparison, calculate_comparison, label, InvalidComparisonValues

MAX_BYTES=262144
BOUNDARY=('Unsigned comparison consistency only. Expected labels and item references are caller-supplied; '
          'no identity, source freshness, source values, item equivalence, supplier validity, actual human review, '
          'tax legality, approval, customer acceptance or production readiness is established.')

@dataclass(frozen=True)
class ExpectedComparedSource:
    document_id: str
    document_version: int
    content_hash: str
    label: str

@dataclass(frozen=True)
class ExpectedComparison:
    workspace_id: str
    account_id: str
    environment: str
    first: ExpectedComparedSource
    second: ExpectedComparedSource
    item_refs: tuple[str, ...]

def verify_comparison_report(raw,expected):
    try:return _verify_comparison_report(raw,expected)
    except (InvalidComparisonValues,InvalidQuotationValues):
        raise InvalidEvidence('Unsupported comparison input or expected labels.') from None

def _verify_comparison_report(raw,expected):
    require(type(raw) is bytes and 0<len(raw)<=MAX_BYTES,'Comparison evidence exceeds its 256 KiB input limit.')
    for value in (expected.workspace_id,expected.account_id,expected.environment):
        unicode_text(value,100)
    sources=(expected.first,expected.second)
    for source in sources:
        require(label(source.document_id,100)==source.document_id)
        require(label(source.label,80)==source.label)
        integer(source.document_version,1);sha256(source.content_hash)
    require(sources[0].document_id!=sources[1].document_id and sources[0].label!=sources[1].label)
    require(type(expected.item_refs) is tuple and 1<=len(expected.item_refs)<=25)
    require(all(label(item,64)==item for item in expected.item_refs))
    require(len(set(expected.item_refs))==len(expected.item_refs))
    data=parse_report(raw);fields(data,'payload integrity')
    p=data['payload'];i=data['integrity']
    fields(p,'format format_version exported_at_utc source_release scope comparison_input comparison all_development_complete customer_acceptance production_ready boundary')
    require(p['format']=='nexus-quotation-comparison-evidence' and type(p['format_version']) is int and p['format_version']==1)
    utc(p['exported_at_utc']);unicode_text(p['source_release'],32);unicode_text(p['boundary'],1500)
    verify_scope(p['scope'],expected.workspace_id,expected.account_id,expected.environment)
    for name in ('all_development_complete','customer_acceptance','production_ready'):require(p[name] is False)
    fields(i,'algorithm canonicalization digest authenticated_signature')
    require(i['algorithm']=='sha256' and i['canonicalization']=='sorted-ascii-json-v1')
    require(i['authenticated_signature'] is False);sha256(i['digest']);checksum(p,i)
    try:values=validate_comparison(p['comparison_input'])
    except (InvalidComparisonValues,InvalidQuotationValues):
        raise InvalidEvidence('Unsupported comparison input contract.') from None
    require(canonical(values)==canonical(p['comparison_input']),'Comparison inputs are not normalized.')
    require(tuple(values['item_refs'])==expected.item_refs,'Mapped basket labels do not match expectations.')
    reviews=[]
    for quote,source in zip(values['quotes'],sources):
        require(quote['document_id']==source.document_id and quote['label']==source.label and
                quote['values']['expected_version']==source.document_version and
                quote['values']['expected_content_hash']==source.content_hash,
                'Ordered quotation source labels do not match expectations.')
        result=calculate_values(quote['values'])
        result['source']={'document_id':source.document_id,'version':source.document_version,
                          'content_hash':source.content_hash,'environment':expected.environment}
        reviews.append(result)
    result=calculate_comparison(values,reviews,p['scope'])
    require(canonical(p['comparison'])==canonical(result),'Recorded comparison does not match the entered values.')
    return {'packet_consistent':True,'expected_labels_matched':True,'checksum_matches':True,
            'comparable':result['comparable'],'arithmetic_consistent':all(r['arithmetic_consistent'] for r in reviews),
            'source_count':2,'item_count':len(values['item_refs']),'reason_count':len(result['reasons']),
            **limitations()}

def limitations():
    return {name:False for name in (
        'authenticated_signature','source_freshness_verified','values_verified_from_source',
        'item_equivalence_verified','supplier_identity_verified','independent_review_verified',
        'approval_granted','purchase_created','all_development_complete','customer_acceptance','production_ready'
    )} | {'boundary':BOUNDARY}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report',type=Path)
    for name in ('workspace','account','environment'):
        parser.add_argument('--expected-'+name,required=True)
    for side in ('first','second'):
        for name in ('document','version','content-hash','label'):
            parser.add_argument('--expected-'+side+'-'+name,required=True,type=int if name=='version' else str)
    parser.add_argument('--expected-item-ref',action='append',required=True)
    args=parser.parse_args(argv)
    try:
        sources=[ExpectedComparedSource(getattr(args,'expected_'+side+'_document'),
                    getattr(args,'expected_'+side+'_version'),getattr(args,'expected_'+side+'_content_hash'),
                    getattr(args,'expected_'+side+'_label')) for side in ('first','second')]
        expected=ExpectedComparison(args.expected_workspace,args.expected_account,args.expected_environment,
                                    *sources,tuple(args.expected_item_ref))
        require(args.report.is_file(),'Choose a regular comparison evidence file.')
        with args.report.open('rb') as stream:raw=stream.read(MAX_BYTES+1)
        result=verify_comparison_report(raw,expected)
    except (InvalidEvidence,InvalidComparisonValues,InvalidQuotationValues,OSError,UnicodeError,
            ValueError,TypeError,ArithmeticError):
        print(json.dumps({'packet_consistent':False,'failure':'comparison_evidence_could_not_be_verified',
                          **limitations()},sort_keys=True))
        return 2
    print(json.dumps(result,sort_keys=True))
    return 0 if result['comparable'] else 1

if __name__=='__main__':
    sys.exit(main())
