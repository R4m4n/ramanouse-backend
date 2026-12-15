from common.utils import iso_utc


def serialize_division_summary(division) -> dict:
    return {
        'id': division.id,
        'slug': division.slug,
        'name': division.name,
        'tagline': division.tagline,
        'number_label': division.number_label,
        'icon': division.icon,
        'sort_order': division.sort_order,
    }


def serialize_product_summary(product) -> dict:
    return {
        'id': product.id,
        'slug': product.slug,
        'name': product.name,
        'division': serialize_division_summary(product.division) if product.division else None,
        'cross_divisions': [serialize_division_summary(d) for d in (product.cross_divisions or [])],
        'tagline': product.tagline,
        'short_description': product.short_description,
        'logo': product.logo,
        'cover': product.cover,
        'status': product.status,
        'product_type': product.product_type,
        'platforms': product.platforms or [],
        'website_url': product.website_url,
        'play_store_url': product.play_store_url,
        'app_store_url': product.app_store_url,
        'launch_date': product.launch_date,
        'is_featured': product.is_featured,
        'legal_mode': product.legal_mode,
        'sort_order': product.sort_order,
    }


def serialize_product_detail(product, related: list | None = None, legal_links: dict | None = None) -> dict:
    base = serialize_product_summary(product)
    base.update({
        'long_description_md': product.long_description_md,
        'other_links': product.other_links or [],
        'features': product.features or [],
        'tech_tags': product.tech_tags or [],
        'faq': product.faq or [],
        'legal_mode': product.legal_mode,
        'external_privacy_url': product.external_privacy_url,
        'external_terms_url': product.external_terms_url,
        'external_deletion_url': product.external_deletion_url,
        'legal_links': legal_links or {},
        'media': [
            {
                'id': m.id,
                'type': m.type,
                'url': m.url,
                'alt': m.alt,
                'device_frame': m.device_frame,
                'sort_order': m.sort_order,
            }
            for m in (product.media or [])
        ],
        'has_ads': product.has_ads,
        'has_iap': product.has_iap,
        'has_accounts': product.has_accounts,
        'child_directed': product.child_directed,
        'uses_att': product.uses_att,
        'seo_title': product.seo_title,
        'seo_description': product.seo_description,
        'og_image': product.og_image,
        'related_products': [serialize_product_summary(r) for r in (related or [])],
        'updated_at': iso_utc(product.updated_at),
    })
    return base


def serialize_division_detail(division, products: list, related_posts: list | None = None) -> dict:
    return {
        **serialize_division_summary(division),
        'description_md': division.description_md,
        'seo_title': division.seo_title,
        'seo_description': division.seo_description,
        'og_image': division.og_image,
        'products': [serialize_product_summary(p) for p in products],
        'related_posts': [serialize_blog_summary(p) for p in (related_posts or [])],
        'updated_at': iso_utc(division.updated_at),
    }


def serialize_team_member(member) -> dict:
    return {
        'id': member.id,
        'slug': member.slug,
        'name': member.name,
        'role': member.role,
        'bio': member.bio,
        'photo': member.photo,
        'links': member.links or {},
        'is_author': member.is_author,
    }


def serialize_blog_summary(post) -> dict:
    return {
        'id': post.id,
        'slug': post.slug,
        'title': post.title,
        'excerpt': post.excerpt,
        'cover': post.cover,
        'author': serialize_team_member(post.author) if post.author and post.author.show_on_site else None,
        'division': serialize_division_summary(post.division) if post.division else None,
        'tags': [{'slug': t.slug, 'name': t.name} for t in (post.tags or [])],
        'published_at': iso_utc(post.published_at),
        'updated_at': iso_utc(post.updated_at),
        'reading_minutes': post.reading_minutes,
        'is_featured': post.is_featured,
    }


def serialize_blog_detail(post, related: list | None = None) -> dict:
    base = serialize_blog_summary(post)
    base.update({
        'body_md': post.body_md,
        'seo_title': post.seo_title,
        'seo_description': post.seo_description,
        'og_image': post.og_image,
        'canonical_url': post.canonical_url,
        'related_posts': [serialize_blog_summary(r) for r in (related or [])],
    })
    return base


def serialize_job_summary(job) -> dict:
    return {
        'id': job.id,
        'slug': job.slug,
        'title': job.title,
        'division': serialize_division_summary(job.division) if job.division else None,
        'department': job.department,
        'location': job.location,
        'remote': job.remote,
        'employment_type': job.employment_type,
        'salary_min': job.salary_min,
        'salary_max': job.salary_max,
        'salary_currency': job.salary_currency,
        'status': job.status,
        'posted_at': iso_utc(job.posted_at),
        'valid_through': job.valid_through,
    }


def serialize_job_detail(job) -> dict:
    base = serialize_job_summary(job)
    base.update({
        'description_md': job.description_md,
        'responsibilities_md': job.responsibilities_md,
        'requirements_md': job.requirements_md,
        'updated_at': iso_utc(job.updated_at),
    })
    return base
