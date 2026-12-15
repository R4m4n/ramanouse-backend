from sqlalchemy import or_

from app import db
from common.utils import utcnow
from models.blog import BlogPost, BlogTag
from models.careers import Job
from models.divisions import Division
from models.media import MediaAsset, Redirect
from models.products import Product, ProductCrossListing
from models.site_settings import SiteSetting
from models.team import TeamMember


class SiteSettingDAO:
    @staticmethod
    def get_singleton() -> SiteSetting:
        row = db.session.get(SiteSetting, 1)
        if row is None:
            row = SiteSetting(id=1)
            db.session.add(row)
            db.session.commit()
        return row


class DivisionDAO:
    @staticmethod
    def list_all(visible_only: bool = True) -> list[Division]:
        q = Division.query
        if visible_only:
            q = q.filter(Division.is_visible.is_(True))
        return q.order_by(Division.sort_order.asc(), Division.id.asc()).all()

    @staticmethod
    def get_by_slug(slug: str, visible_only: bool = True) -> Division | None:
        q = Division.query.filter_by(slug=slug)
        if visible_only:
            q = q.filter(Division.is_visible.is_(True))
        return q.first()

    @staticmethod
    def get_by_id(division_id: int) -> Division | None:
        return db.session.get(Division, division_id)


class ProductDAO:
    @staticmethod
    def list_filtered(
        division_slug: str | None = None,
        featured: bool | None = None,
        platform: str | None = None,
        status: str | None = None,
        visible_only: bool = True,
    ) -> list[Product]:
        q = Product.query
        if visible_only:
            q = q.filter(Product.is_visible.is_(True))
        if featured is True:
            q = q.filter(Product.is_featured.is_(True))
        if status:
            q = q.filter(Product.status == status)
        if division_slug:
            div = DivisionDAO.get_by_slug(division_slug, visible_only=visible_only)
            if not div:
                return []
            cross_sub = db.session.query(ProductCrossListing.product_id).filter(
                ProductCrossListing.division_id == div.id
            )
            q = q.filter(or_(Product.division_id == div.id, Product.id.in_(cross_sub)))

        items = q.order_by(Product.sort_order.asc(), Product.id.asc()).all()
        if platform:
            norm = platform.strip().lower()
            items = [p for p in items if any(str(pl).strip().lower() == norm for pl in (p.platforms or []))]
        return items

    @staticmethod
    def get_by_slug(slug: str, visible_only: bool = True) -> Product | None:
        q = Product.query.filter_by(slug=slug)
        if visible_only:
            q = q.filter(Product.is_visible.is_(True))
        return q.first()

    @staticmethod
    def get_by_id(product_id: int) -> Product | None:
        return db.session.get(Product, product_id)

    @staticmethod
    def related_in_division(product: Product, limit: int = 3) -> list[Product]:
        items = ProductDAO.list_filtered(division_slug=product.division.slug, visible_only=True)
        return [p for p in items if p.id != product.id][:limit]


class BlogDAO:
    @staticmethod
    def list_published(page: int = 1, per_page: int = 9, tag_slug: str | None = None, division_id: int | None = None):
        now = utcnow()
        q = BlogPost.query.filter(
            or_(
                BlogPost.status == 'published',
                (BlogPost.status == 'scheduled') & (BlogPost.published_at <= now),
            )
        )
        if tag_slug:
            q = q.join(BlogPost.tags).filter(BlogTag.slug == tag_slug)
        if division_id is not None:
            q = q.filter(BlogPost.division_id == division_id)
        q = q.order_by(BlogPost.published_at.desc(), BlogPost.id.desc())
        total = q.count()
        items = q.offset((page - 1) * per_page).limit(per_page).all()
        return items, total

    @staticmethod
    def list_all_admin() -> list[BlogPost]:
        return BlogPost.query.order_by(BlogPost.updated_at.desc(), BlogPost.id.desc()).all()

    @staticmethod
    def get_published_by_slug(slug: str) -> BlogPost | None:
        now = utcnow()
        return BlogPost.query.filter(
            BlogPost.slug == slug,
            or_(
                BlogPost.status == 'published',
                (BlogPost.status == 'scheduled') & (BlogPost.published_at <= now),
            ),
        ).first()

    @staticmethod
    def get_by_id(post_id: int) -> BlogPost | None:
        return db.session.get(BlogPost, post_id)

    @staticmethod
    def list_tags() -> list[BlogTag]:
        return BlogTag.query.order_by(BlogTag.name.asc()).all()

    @staticmethod
    def related_posts(post: BlogPost, limit: int = 3) -> list[BlogPost]:
        tag_ids = [t.id for t in post.tags]
        now = utcnow()
        q = BlogPost.query.filter(
            BlogPost.id != post.id,
            or_(
                BlogPost.status == 'published',
                (BlogPost.status == 'scheduled') & (BlogPost.published_at <= now),
            ),
        )
        if tag_ids:
            q = q.join(BlogPost.tags).filter(BlogTag.id.in_(tag_ids)).distinct()
        items = q.order_by(BlogPost.published_at.desc()).limit(limit).all()
        if len(items) < limit:
            seen = {post.id, *(p.id for p in items)}
            more = (
                BlogPost.query.filter(
                    ~BlogPost.id.in_(seen),
                    or_(
                        BlogPost.status == 'published',
                        (BlogPost.status == 'scheduled') & (BlogPost.published_at <= now),
                    ),
                )
                .order_by(BlogPost.published_at.desc())
                .limit(limit - len(items))
                .all()
            )
            items.extend(more)
        return items


class TeamDAO:
    @staticmethod
    def list_visible() -> list[TeamMember]:
        return (
            TeamMember.query.filter(TeamMember.show_on_site.is_(True))
            .order_by(TeamMember.sort_order.asc(), TeamMember.id.asc())
            .all()
        )

    @staticmethod
    def list_all() -> list[TeamMember]:
        return TeamMember.query.order_by(TeamMember.sort_order.asc(), TeamMember.id.asc()).all()

    @staticmethod
    def get_by_id(member_id: int) -> TeamMember | None:
        return db.session.get(TeamMember, member_id)


class JobDAO:
    @staticmethod
    def list_open() -> list[Job]:
        return Job.query.filter(Job.status == 'open').order_by(Job.posted_at.desc(), Job.id.desc()).all()

    @staticmethod
    def list_all_admin() -> list[Job]:
        return Job.query.order_by(Job.created_at.desc(), Job.id.desc()).all()

    @staticmethod
    def get_by_slug(slug: str) -> Job | None:
        return Job.query.filter_by(slug=slug).first()

    @staticmethod
    def get_by_id(job_id: int) -> Job | None:
        return db.session.get(Job, job_id)


class MediaRedirectDAO:
    @staticmethod
    def list_active_redirects() -> list[Redirect]:
        return Redirect.query.filter(Redirect.is_active.is_(True)).order_by(Redirect.id.asc()).all()

    @staticmethod
    def list_all_redirects() -> list[Redirect]:
        return Redirect.query.order_by(Redirect.id.desc()).all()

    @staticmethod
    def list_media(limit: int = 100) -> list[MediaAsset]:
        return MediaAsset.query.order_by(MediaAsset.created_at.desc()).limit(limit).all()
