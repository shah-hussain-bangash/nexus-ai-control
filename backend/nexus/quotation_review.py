"""Stateless arithmetic review of reviewer-entered quotation values.

A current source pin identifies the reviewed document snapshot, not the origin
or truth of each typed number. This endpoint grants no execution authority.
"""
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from typing import Annotated, Literal
from fastapi import Request, Response
from pydantic import Field, field_validator
from .schemas import Strict
from .documents import document_for
from .security import digest, fail

Money = Annotated[str, Field(strict=True, pattern=r'^(0|[1-9][0-9]{0,8})(\.[0-9]{1,2})?\z')]
Quantity = Annotated[str, Field(strict=True, pattern=r'^(0|[1-9][0-9]{0,5})(\.[0-9]{1,3})?\z')]
Percent = Annotated[str, Field(strict=True, pattern=r'^(0|[1-9][0-9]?|100)(\.[0-9]{1,3})?\z')]


class QuotationLine(Strict):
    description: str = Field(min_length=1, max_length=120)
    quantity: Quantity
    unit_price: Money
    stated_total: Money

    @field_validator('description')
    @classmethod
    def visible(cls, value):
        if not value.strip():
            raise ValueError('Use a visible line description.')
        if any(ord(char) < 32 or ord(char) == 127 for char in value):
            raise ValueError('Use a single-line description without control characters.')
        try:
            value.encode('utf-8')
        except UnicodeError:
            raise ValueError('Use valid Unicode in the line description.') from None
        return value.strip()

    @field_validator('quantity')
    @classmethod
    def positive(cls, value):
        if Decimal(value) <= 0:
            raise ValueError('Quantity must be positive.')
        return value


class QuotationReview(Strict):
    expected_version: int = Field(strict=True, ge=1)
    expected_content_hash: str = Field(min_length=64, max_length=64, pattern=r'^[a-f0-9]{64}$')
    currency: Literal['AED', 'USD', 'EUR']
    lines: list[QuotationLine] = Field(min_length=1, max_length=25)
    stated_subtotal: Money
    tax_percent: Percent
    stated_tax: Money
    stated_total: Money
    compared_with_source: bool = Field(strict=True)

    @field_validator('compared_with_source')
    @classmethod
    def explicitly_reviewed(cls, value):
        if value is not True:
            raise ValueError('Compare the entered values with the source first.')
        return value

    @field_validator('tax_percent')
    @classmethod
    def bounded_tax(cls, value):
        if Decimal(value) > 100:
            raise ValueError('The entered rate must be between zero and 100.')
        return value


def money(value):
    return format(value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), '.2f')


def calculate(body):
    # A fresh explicit context avoids inherited precision, traps or rounding.
    with localcontext(Context(prec=38, rounding=ROUND_HALF_UP)):
        rows = []
        subtotal = Decimal('0')
        mismatches = []
        for index, line in enumerate(body.lines, 1):
            calculated = Decimal(money(Decimal(line.quantity) * Decimal(line.unit_price)))
            subtotal += calculated
            difference = Decimal(line.stated_total) - calculated
            if difference:
                mismatches.append('line:' + str(index))
            rows.append({'position': index, 'calculated': money(calculated),
                         'stated': money(Decimal(line.stated_total)),
                         'difference': money(difference), 'matches': not difference})
        tax = Decimal(money(subtotal * Decimal(body.tax_percent) / Decimal('100')))
        total = subtotal + tax
        summary = {}
        for name, computed, stated in (
            ('subtotal', subtotal, body.stated_subtotal),
            ('tax', tax, body.stated_tax),
            ('total', total, body.stated_total),
        ):
            difference = Decimal(stated) - computed
            summary[name] = {'calculated': money(computed),
                             'stated': money(Decimal(stated)),
                             'difference': money(difference), 'matches': not difference}
            if difference:
                mismatches.append(name)
        return {'format': 'nexus-quotation-arithmetic-v1', 'currency': body.currency,
                'rounding': 'ROUND_HALF_UP: each line to 2 decimals; tax once on calculated subtotal',
                'lines': rows, 'summary': summary, 'mismatches': mismatches,
                'arithmetic_consistent': not mismatches,
                'values_verified_from_source': False, 'approval_granted': False,
                'purchase_created': False, 'provider_calls': 0,
                'boundary': 'Reviewer-entered values only; source snapshot and arithmetic are checked, not extraction accuracy, tax legality, supplier validity or purchase authority.'}


def review_document(db, user, identifier, body):
    document = document_for(db, identifier, user)
    if document.version != body.expected_version or document.content_hash != body.expected_content_hash:
        fail(409, 'QUOTATION_SOURCE_CHANGED', 'Refresh the document and compare the entered values with its current source.')
    if digest(document.content) != document.content_hash:
        fail(409, 'QUOTATION_SOURCE_UNAVAILABLE', 'The stored source does not match its recorded content identity.')
    result = calculate(body)
    result['source'] = {'document_id': document.id, 'version': document.version,
                        'content_hash': document.content_hash, 'environment': document.env}
    return result


def register_quotation_review(app, factory, settings, human):
    @app.post('/v1/documents/{id}/quotation-review')
    def quotation_review(id: str, body: QuotationReview, request: Request, response: Response):
        response.headers['Cache-Control'] = 'no-store'
        with factory() as db:
            user = human(request, db, True, 'operate')
            return review_document(db, user, id, body)


    @app.post('/v1/documents/{id}/quotation-review/evidence')
    def quotation_review_evidence(id: str, body: QuotationReview, request: Request, response: Response):
        from .quotation_evidence import build_evidence
        response.headers['Cache-Control'] = 'no-store'
        with factory() as db:
            user = human(request, db, True, 'operate')
            review = review_document(db, user, id, body)
            return build_evidence(body, review, user)
