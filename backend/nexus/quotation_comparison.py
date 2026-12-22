"""Read-only comparison of two manually mapped quotations from one source snapshot."""
from decimal import Context, Decimal, ROUND_HALF_UP, localcontext
from fastapi import Request, Response
from pydantic import Field, field_validator, model_validator
from sqlalchemy import select
from .schemas import Strict
from .quotation_review import QuotationReview, calculate
from .quotation_values import money
from .db import KnowledgeDocument
from .documents import can_read
from .runtime_context import runtime_environment
from .security import digest, fail


def label(value, maximum):
    if any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise ValueError('Use a visible single-line comparison label.')
    value = value.strip()
    if not value or len(value) > maximum:
        raise ValueError('Use a visible single-line comparison label.')
    try:
        value.encode('utf-8')
    except UnicodeError:
        raise ValueError('Use valid Unicode in comparison labels.') from None
    return value


class ComparedQuotation(Strict):
    document_id: str = Field(min_length=1, max_length=100)
    label: str = Field(min_length=1, max_length=80)
    values: QuotationReview

    @field_validator('document_id', 'label')
    @classmethod
    def visible(cls, value):
        return label(value, 100)


class QuotationComparison(Strict):
    quotes: tuple[ComparedQuotation, ComparedQuotation]
    item_refs: list[str] = Field(min_length=1, max_length=25)
    compared_scope: bool = Field(strict=True)

    @field_validator('item_refs')
    @classmethod
    def mapped_refs(cls, values):
        normalized = [label(value, 64) for value in values]
        if len(set(normalized)) != len(normalized):
            raise ValueError('Use a unique reference for each mapped basket item.')
        return normalized

    @field_validator('compared_scope')
    @classmethod
    def confirmed(cls, value):
        if value is not True:
            raise ValueError('Compare both quotations and their mapped scope first.')
        return value

    @model_validator(mode='after')
    def distinct(self):
        if self.quotes[0].document_id == self.quotes[1].document_id:
            raise ValueError('Select two different indexed source documents.')
        if self.quotes[0].label == self.quotes[1].label:
            raise ValueError('Use different labels for the two quotations.')
        return self


def comparison_result(body, reviews, scope):
    first, second = [quote.values for quote in body.quotes]
    reasons = []
    for name, review in zip(('first', 'second'), reviews):
        if not review['arithmetic_consistent']:
            reasons.append('arithmetic:' + name)
    same_currency = first.currency == second.currency
    if not same_currency:
        reasons.append('currency_mismatch')
    if not len(first.lines) == len(second.lines) == len(body.item_refs):
        reasons.append('line_count_mismatch')
    else:
        for index, (left, right) in enumerate(zip(first.lines, second.lines), 1):
            if Decimal(left.quantity) != Decimal(right.quantity):
                reasons.append('quantity:' + str(index))
    if Decimal(first.tax_percent) != Decimal(second.tax_percent):
        reasons.append('tax_rate_mismatch')
    rows = []
    totals = None
    lower = None
    if not reasons:
        with localcontext(Context(prec=38, rounding=ROUND_HALF_UP)):
            for index, reference in enumerate(body.item_refs):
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
            'quotes':[{'label':quote.label,'review':review} for quote,review in zip(body.quotes,reviews)],
            'item_refs':body.item_refs, 'comparable':not reasons, 'reasons':reasons,
            'currency':first.currency if same_currency else None,
            'rows':rows, 'totals':totals, 'lower_entered_total':lower,
            'values_verified_from_source':False, 'item_equivalence_verified':False,
            'supplier_identity_verified':False, 'approval_granted':False, 'purchase_created':False,
            'provider_calls':0, 'all_development_complete':False,
            'customer_acceptance':False, 'production_ready':False,
            'boundary':'Point-in-time price arithmetic for manually mapped items only. Item equivalence, entered source facts, supplier identity, terms, tax legality and purchase authority require separate review. No recommendation, approval, workflow or purchase is created.'}


def compare_documents(db, user, body):
    environment = runtime_environment(db, user.org_id)
    identifiers = [quote.document_id for quote in body.quotes]
    # Fetch both complete source records in one statement, including their ACLs.
    documents = db.scalars(select(KnowledgeDocument).where(
        KnowledgeDocument.id.in_(identifiers), KnowledgeDocument.org_id == user.org_id,
        KnowledgeDocument.env == environment, KnowledgeDocument.status == 'indexed'
    ).execution_options(populate_existing=True)).all()
    if len(documents) != 2 or not all(can_read(document, user, environment) for document in documents):
        fail(404, 'QUOTATION_COMPARISON_SOURCE_UNAVAILABLE', 'Both quotations require current readable indexed sources in this environment.')
    by_id = {document.id:document for document in documents}
    if any(by_id[quote.document_id].version != quote.values.expected_version or
           by_id[quote.document_id].content_hash != quote.values.expected_content_hash for quote in body.quotes):
        fail(409, 'QUOTATION_COMPARISON_SOURCE_CHANGED', 'A quotation source changed. Refresh both sources and compare the entered values again.')
    if any(digest(document.content) != document.content_hash for document in documents):
        fail(409, 'QUOTATION_COMPARISON_SOURCE_UNAVAILABLE', 'A source does not match its recorded content identity.')
    reviews = []
    for quote in body.quotes:
        document = by_id[quote.document_id]
        review = calculate(quote.values)
        review['source'] = {'document_id':document.id,'version':document.version,
                            'content_hash':document.content_hash,'environment':environment}
        reviews.append(review)
    return comparison_result(body, reviews, {'workspace_id':user.org_id,'account_id':user.id,'environment':environment})


def register_quotation_comparison(app, factory, settings, human):
    @app.post('/v1/quotation-comparisons')
    def compare(body: QuotationComparison, request: Request, response: Response):
        response.headers['Cache-Control'] = 'no-store'
        with factory() as db:
            user = human(request, db, True, 'operate')
            return compare_documents(db, user, body)


    @app.post('/v1/quotation-comparisons/evidence')
    def comparison_evidence(body: QuotationComparison, request: Request, response: Response):
        from .comparison_evidence import build_comparison_evidence
        response.headers['Cache-Control'] = 'no-store'
        with factory() as db:
            user = human(request, db, True, 'operate')
            comparison = compare_documents(db, user, body)
            return build_comparison_evidence(body, comparison, user)
