"""Standard-library quotation input contract and exact arithmetic; no runtime I/O."""
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
import re

MONEY = r'(0|[1-9][0-9]{0,8})(\.[0-9]{1,2})?'
QUANTITY = r'(0|[1-9][0-9]{0,5})(\.[0-9]{1,3})?'
PERCENT = r'(0|[1-9][0-9]?|100)(\.[0-9]{1,3})?'


class InvalidQuotationValues(ValueError):
    pass


def require(condition):
    if not condition:
        raise InvalidQuotationValues('Unsupported quotation input contract.')


def decimal_text(value, pattern):
    require(type(value) is str and re.fullmatch(pattern, value) is not None)


def validate_values(value):
    require(type(value) is dict and set(value) == {
        'expected_version', 'expected_content_hash', 'currency', 'lines',
        'stated_subtotal', 'tax_percent', 'stated_tax', 'stated_total', 'compared_with_source'})
    require(type(value['expected_version']) is int and value['expected_version'] > 0)
    require(type(value['expected_content_hash']) is str and
            re.fullmatch('[a-f0-9]{64}', value['expected_content_hash']) is not None)
    require(type(value['currency']) is str and value['currency'] in ('AED', 'USD', 'EUR'))
    require(value['compared_with_source'] is True)
    require(type(value['lines']) is list and 1 <= len(value['lines']) <= 25)
    lines = []
    for line in value['lines']:
        require(type(line) is dict and set(line) == {'description', 'quantity', 'unit_price', 'stated_total'})
        description = line['description']
        require(type(description) is str and 1 <= len(description) <= 120 and bool(description.strip()))
        require(not any(ord(char) < 32 or ord(char) == 127 for char in description))
        try:
            description.encode('utf-8')
        except UnicodeError:
            raise InvalidQuotationValues('Unsupported quotation description.') from None
        decimal_text(line['quantity'], QUANTITY)
        require(Decimal(line['quantity']) > 0)
        decimal_text(line['unit_price'], MONEY)
        decimal_text(line['stated_total'], MONEY)
        lines.append({**line, 'description': description.strip()})
    for name in ('stated_subtotal', 'stated_tax', 'stated_total'):
        decimal_text(value[name], MONEY)
    decimal_text(value['tax_percent'], PERCENT)
    require(Decimal(value['tax_percent']) <= 100)
    return {**value, 'lines': lines}


def money(value):
    return format(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), '.2f')


def calculate_values(value):
    values = validate_values(value)
    with localcontext(Context(prec=38, rounding=ROUND_HALF_UP)):
        rows = []
        subtotal = Decimal('0')
        mismatches = []
        for index, line in enumerate(values['lines'], 1):
            calculated = Decimal(money(Decimal(line['quantity']) * Decimal(line['unit_price'])))
            subtotal += calculated
            difference = Decimal(line['stated_total']) - calculated
            if difference:
                mismatches.append('line:' + str(index))
            rows.append({'position': index, 'calculated': money(calculated),
                         'stated': money(Decimal(line['stated_total'])),
                         'difference': money(difference), 'matches': not difference})
        tax = Decimal(money(subtotal * Decimal(values['tax_percent']) / Decimal('100')))
        total = subtotal + tax
        summary = {}
        for name, computed, stated in (
            ('subtotal', subtotal, values['stated_subtotal']),
            ('tax', tax, values['stated_tax']),
            ('total', total, values['stated_total']),
        ):
            difference = Decimal(stated) - computed
            summary[name] = {'calculated': money(computed), 'stated': money(Decimal(stated)),
                             'difference': money(difference), 'matches': not difference}
            if difference:
                mismatches.append(name)
        return {'format': 'nexus-quotation-arithmetic-v1', 'currency': values['currency'],
                'rounding': 'ROUND_HALF_UP: each line to 2 decimals; tax once on calculated subtotal',
                'lines': rows, 'summary': summary, 'mismatches': mismatches,
                'arithmetic_consistent': not mismatches, 'values_verified_from_source': False,
                'approval_granted': False, 'purchase_created': False, 'provider_calls': 0,
                'boundary': 'Reviewer-entered values only; source snapshot and arithmetic are checked, not extraction accuracy, tax legality, supplier validity or purchase authority.'}
