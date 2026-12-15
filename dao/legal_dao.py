from models.legal import LegalDocument, LegalVersion


class LegalDAO:
    @staticmethod
    def list_all_documents() -> list[LegalDocument]:
        return LegalDocument.query.order_by(
            LegalDocument.scope.asc(),
            LegalDocument.sort_order.asc(),
            LegalDocument.id.asc(),
        ).all()

    @staticmethod
    def list_company_documents() -> list[LegalDocument]:
        return (
            LegalDocument.query.filter(LegalDocument.scope == 'company')
            .order_by(LegalDocument.sort_order.asc(), LegalDocument.id.asc())
            .all()
        )

    @staticmethod
    def get_company_by_slug(slug: str) -> LegalDocument | None:
        return LegalDocument.query.filter_by(scope='company', slug=slug).first()

    @staticmethod
    def get_product_doc(product_id: int, doc_type: str) -> LegalDocument | None:
        return LegalDocument.query.filter_by(scope='product', product_id=product_id, doc_type=doc_type).first()

    @staticmethod
    def get_by_id(doc_id: int) -> LegalDocument | None:
        return LegalDocument.query.filter_by(id=doc_id).first()

    @staticmethod
    def current_published_version(doc: LegalDocument) -> LegalVersion | None:
        return (
            LegalVersion.query.filter_by(document_id=doc.id, status='published')
            .order_by(LegalVersion.published_at.desc(), LegalVersion.id.desc())
            .first()
        )

    @staticmethod
    def latest_version(doc: LegalDocument) -> LegalVersion | None:
        return LegalVersion.query.filter_by(document_id=doc.id).order_by(LegalVersion.id.desc()).first()

    @staticmethod
    def version_history(doc: LegalDocument) -> list[LegalVersion]:
        return (
            LegalVersion.query.filter(
                LegalVersion.document_id == doc.id,
                LegalVersion.status.in_(['published', 'archived']),
            )
            .order_by(LegalVersion.id.desc())
            .all()
        )

    @staticmethod
    def get_version(doc: LegalDocument, version_str: str) -> LegalVersion | None:
        return LegalVersion.query.filter_by(document_id=doc.id, version=version_str).first()
