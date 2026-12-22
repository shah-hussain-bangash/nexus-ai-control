"""Read-only comparison of two manually mapped quotations from one source snapshot."""
from fastapi import Request, Response
from pydantic import Field, field_validator, model_validator
from sqlalchemy import select
from .schemas import Strict
from .quotation_review import QuotationReview, calculate
from .comparison_values import calculate_comparison, label
from .db import KnowledgeDocument
from .documents import can_read
from .runtime_context import runtime_environment
from .security import digest, fail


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
    return calculate_comparison(body.model_dump(mode='json'), reviews, scope)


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
