"""Standard-library mapped quotation contract and price arithmetic; no runtime I/O."""
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from .quotation_values import validate_values, money

class InvalidComparisonValues(ValueError):
    pass

def require(condition):
    if not condition:
        raise InvalidComparisonValues('Unsupported quotation comparison input contract.')

def label(value, maximum):
    require(type(value) is str)
    require(not any(ord(c) < 32 or ord(c) == 127 for c in value))
    normalized=value.strip()
    require(1 <= len(normalized) <= maximum)
    try:normalized.encode('utf-8')
    except UnicodeError:
        raise InvalidComparisonValues('Comparison labels must use valid Unicode.') from None
    return normalized

def validate_comparison(value):
    require(type(value) is dict and set(value)=={'quotes','item_refs','compared_scope'})
    require(value['compared_scope'] is True)
    require(type(value['quotes']) is list and len(value['quotes'])==2)
    quotes=[]
    for quote in value['quotes']:
        require(type(quote) is dict and set(quote)=={'document_id','label','values'})
        require(type(quote['document_id']) is str and 1<=len(quote['document_id'])<=100)
        require(type(quote['label']) is str and 1<=len(quote['label'])<=80)
        quotes.append({'document_id':label(quote['document_id'],100),'label':label(quote['label'],80),
                       'values':validate_values(quote['values'])})
    require(quotes[0]['document_id']!=quotes[1]['document_id'] and quotes[0]['label']!=quotes[1]['label'])
    refs=value['item_refs']
    require(type(refs) is list and 1<=len(refs)<=25)
    refs=[label(item,64) for item in refs]
    require(len(set(refs))==len(refs))
    return {'quotes':quotes,'item_refs':refs,'compared_scope':True}


def calculate_comparison(values, reviews, scope):
    first, second = [quote['values'] for quote in values['quotes']]
    reasons = []
    for name, review in zip(('first', 'second'), reviews):
        if not review['arithmetic_consistent']:
            reasons.append('arithmetic:' + name)
    same_currency = first['currency'] == second['currency']
    if not same_currency:
        reasons.append('currency_mismatch')
    if not len(first['lines']) == len(second['lines']) == len(values['item_refs']):
        reasons.append('line_count_mismatch')
    else:
        for index, (left, right) in enumerate(zip(first['lines'], second['lines']), 1):
            if Decimal(left['quantity']) != Decimal(right['quantity']):
                reasons.append('quantity:' + str(index))
    if Decimal(first['tax_percent']) != Decimal(second['tax_percent']):
        reasons.append('tax_rate_mismatch')
    rows = []
    totals = None
    lower = None
    if not reasons:
        with localcontext(Context(prec=38, rounding=ROUND_HALF_UP)):
            for index, reference in enumerate(values['item_refs']):
                left = reviews[0]['lines'][index]['calculated']
                right = reviews[1]['lines'][index]['calculated']
                rows.append({'position':index+1, 'item_ref':reference,
                             'first':left, 'second':right,
                             'difference':money(Decimal(right)-Decimal(left))})
            totals = {}
            for name in ('subtotal', 'tax', 'total'):
                left = reviews[0]['summary'][name]['calculated']
                right = reviews[1]['summary'][name]['calculated']
                totals[name] = {'first':left, 'second':right,
                                'difference':money(Decimal(right)-Decimal(left))}
            difference = Decimal(totals['total']['difference'])
            lower = 'second' if difference < 0 else 'first' if difference > 0 else 'equal'
    return {'format':'nexus-quotation-comparison-v1', 'scope':scope,
            'quotes':[{'label':quote['label'],'review':review} for quote,review in zip(values['quotes'],reviews)],
            'item_refs':values['item_refs'], 'comparable':not reasons, 'reasons':reasons,
            'currency':first['currency'] if same_currency else None,
            'rows':rows, 'totals':totals, 'lower_entered_total':lower,
            'values_verified_from_source':False, 'item_equivalence_verified':False,
            'supplier_identity_verified':False, 'approval_granted':False, 'purchase_created':False,
            'provider_calls':0, 'all_development_complete':False,
            'customer_acceptance':False, 'production_ready':False,
            'boundary':'Point-in-time price arithmetic for manually mapped items only. Item equivalence, entered source facts, supplier identity, terms, tax legality and purchase authority require separate review. No recommendation, approval, workflow or purchase is created.'}

