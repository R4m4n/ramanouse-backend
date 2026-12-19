"""Idempotent database seeder for divisions, products, Unity game inventories, legal drafts, and launch blog posts."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db
from common.security import generate_totp_secret, hash_password
from common.utils import estimate_reading_minutes, utcnow
from models.admin import AdminUser
from models.blog import BlogPost, BlogTag
from models.divisions import Division
from models.legal import LegalDocument, LegalVersion
from models.media import Redirect
from models.products import Product, ProductDataInventory, ProductSdk
from models.site_settings import SiteSetting
from seeder.legal_drafts import COMPANY_LEGAL_DRAFTS
from services.legal_service import LegalService


def seed_settings() -> SiteSetting:
    s = db.session.get(SiteSetting, 1)
    if s is None:
        s = SiteSetting(
            id=1,
            legal_name='Ramanouse Labs LLP',
            brand_name='Ramanouse Labs',
            # Do NOT invent legal facts (LLPIN, address, officer names, emails). Owner fills these in /admin/settings.
            llpin='',
            incorporation_date='',
            registered_address='',
            city_for_jurisdiction='',
            gstin='',
            designated_partners=[],
            support_email='',
            press_email='',
            careers_email='',
            privacy_email='',
            legal_email='',
            security_email='',
            general_email='',
            grievance_officer_name='',
            grievance_designation='',
            grievance_email='',
            grievance_phone='',
            grievance_address='',
            business_hours='',
            socials={},
            home_stats=[
                {'label': 'Operating Divisions', 'value': '05', 'note': 'Media, Games, Apps, AI & Consumer Brands'},
                {'label': 'Products & Titles', 'value': '06', 'note': 'Live web/mobile platforms & upcoming games'},
                {'label': 'TMR News Sections', 'value': '13', 'note': 'Cross-checked stories across Indian outlets'},
                {'label': 'TMR Languages', 'value': '02', 'note': 'English & Hindi editions'},
            ],
            app_ads_txt='# Ramanouse Labs LLP app-ads.txt\n# Add authorized seller lines (e.g. google.com, pub-..., DIRECT, f08c47fec0942fa0) in Admin -> Settings.\n',
            announcement_banner={'enabled': False, 'text': '', 'href': ''},
            cv_retention_months=12,
            contact_anonymize_months=24,
        )
        db.session.add(s)
        db.session.commit()
    return s


def seed_divisions() -> dict[str, Division]:
    items = [
        {
            'slug': 'media',
            'name': 'Media',
            'number_label': '01',
            'icon': 'newspaper',
            'sort_order': 1,
            'tagline': 'Source-attributed journalism tools built for clarity and verification.',
            'description_md': (
                'Our Media division builds reader-first news technology. Its flagship platform, '
                '**The Modern Reveal (TMR)**, aggregates reports from hundreds of outlets around the same event, '
                'highlights where coverage agrees or diverges, and credits every original publisher.'
            ),
            'seo_title': 'Media Division',
            'seo_description': 'News aggregation, multi-source verification, and transparent attribution platforms by Ramanouse Labs.',
        },
        {
            'slug': 'games',
            'name': 'Games',
            'number_label': '02',
            'icon': 'gamepad-2',
            'sort_order': 2,
            'tagline': 'Tactile mobile co-op driving and AI-powered social deduction games.',
            'description_md': (
                'Our Games studio crafts systems-driven mobile games in Unity 6 — combining cooperative physics '
                'challenges in **Co-op Off-road** with asymmetric investigative storytelling in **Paper Trail**.'
            ),
            'seo_title': 'Games Division',
            'seo_description': 'Upcoming mobile multiplayer and strategy titles from Ramanouse Labs Games.',
        },
        {
            'slug': 'apps',
            'name': 'Apps & Web',
            'number_label': '03',
            'icon': 'smartphone',
            'sort_order': 3,
            'tagline': 'Focused mobile and web utilities built for daily reliability.',
            'description_md': (
                'Apps & Web develops everyday cross-platform mobile and web products, starting with the '
                '**The Modern Reveal** iOS and Android reader alongside upcoming utility apps.'
            ),
            'seo_title': 'Apps & Web Division',
            'seo_description': 'Consumer web and mobile applications from Ramanouse Labs.',
        },
        {
            'slug': 'ai',
            'name': 'AI & Dev Tools',
            'number_label': '04',
            'icon': 'cpu',
            'sort_order': 4,
            'tagline': 'Applied AI pipelines and developer tooling for mobile shipping teams.',
            'description_md': (
                'Our AI & Dev Tools division builds practical tooling for engineering teams and verified synthesis: '
                '**Kibbar** turns App Store and Play Store build distribution and user reviews into actionable signals, '
                'while **TMR.AI** delivers sentence-verified summaries grounded strictly in cited news sources.'
            ),
            'seo_title': 'AI & Dev Tools Division',
            'seo_description': 'Developer platforms, mobile app intelligence, and grounded AI systems by Ramanouse Labs.',
        },
        {
            'slug': 'brands',
            'name': 'Consumer Brands',
            'number_label': '05',
            'icon': 'leaf',
            'sort_order': 5,
            'tagline': 'Earth-rooted, plastic-free consumer goods crafted with natural materials.',
            'description_md': (
                'Beyond software, Ramanouse Labs builds sustainable direct-to-consumer physical brands. '
                '**Rrii** produces charcoal-free, plastic-free cow-dung incense and handcrafted wooden holders.'
            ),
            'seo_title': 'Consumer Brands Division',
            'seo_description': 'Direct-to-consumer sustainable household brands by Ramanouse Labs LLP.',
        },
    ]
    out: dict[str, Division] = {}
    for row in items:
        div = Division.query.filter_by(slug=row['slug']).first()
        if not div:
            div = Division(**row, is_visible=True)
            db.session.add(div)
            db.session.commit()
        out[row['slug']] = div
    return out


def seed_products(divs: dict[str, Division]) -> dict[str, Product]:
    specs = [
        {
            'slug': 'the-modern-reveal',
            'name': 'The Modern Reveal (TMR)',
            'division_id': divs['media'].id,
            'cross': [divs['apps']],
            'tagline': 'Indian news, cross-checked.',
            'short_description': (
                'A cross-checked news reader grouping reports from hundreds of Indian and international outlets '
                'into single stories, showing coverage breakdown, reader-rated reliability, and fact-checker verdicts.'
            ),
            'long_description_md': (
                'The Modern Reveal (TMR) reads published feeds from hundreds of national, regional, Indian-language, '
                'and specialist outlets, grouping reports covering the same event into one story page.\n\n'
                'Rather than writing its own opinion pieces, TMR presents outlets side by side — showing which outlets '
                'covered a story, in which languages, where reports agree or differ, and linking directly to every '
                'original article.\n\n'
                'Readers can customize up to five Indian states, districts, or cities alongside All India, switch between '
                'English and Hindi editions, and inspect independent fact-checker verdicts in the Fact Check hub.'
            ),
            'status': 'live',
            'product_type': 'web',
            'platforms': ['Web', 'Android', 'iOS'],
            'website_url': 'https://themodernreveal.com',
            'other_links': [
                {'label': 'Fact Check Hub', 'url': 'https://themodernreveal.com/fact-check'},
                {'label': 'Sections Directory', 'url': 'https://themodernreveal.com/sections'},
                {'label': 'How TMR.AI works', 'url': 'https://themodernreveal.com/tmr-ai'},
            ],
            'features': [
                {'title': 'Multi-source story grouping', 'desc': 'Clusters reports from hundreds of outlets covering the same event with full attribution and links.', 'icon': 'layers'},
                {'title': 'Story confidence score', 'desc': 'Deterministic formula weighing outlet count, reliability ratings, and report agreement.', 'icon': 'shield-check'},
                {'title': 'State & district feeds', 'desc': 'Local reporting geotagged across Indian states, union territories, districts, and cities.', 'icon': 'map-pin'},
                {'title': 'Reader-rated reliability', 'desc': 'Signed-in readers rate outlet trustworthiness one vote per account to prevent manipulation.', 'icon': 'check-circle'},
                {'title': 'Independent fact checks', 'desc': 'Aggregates verified verdicts from independent Indian fact-checkers with links to full reports.', 'icon': 'search'},
                {'title': 'English & Hindi editions', 'desc': 'Read cross-checked coverage seamlessly in English, Hindi, or both.', 'icon': 'languages'},
            ],
            'tech_tags': ['Next.js', 'Flask', 'MySQL', 'bge-m3', 'React Native'],
            'is_featured': True,
            'sort_order': 1,
            'legal_mode': 'external',
            'external_privacy_url': 'https://themodernreveal.com/privacy',
            'external_terms_url': 'https://themodernreveal.com/terms',
            'external_deletion_url': 'https://themodernreveal.com/data-deletion',
            'faq': [
                {'q': 'Does TMR write its own news articles?', 'a': 'No. TMR aggregates public feeds from news outlets, groups reports of the same event, and credits and links every original outlet.'},
                {'q': 'Is TMR free to use?', 'a': 'Yes. Reading stories is free; a free passwordless email account unlocks TMR.AI analysis on every story, outlet trust ratings, and cross-device sync.'},
            ],
        },
        {
            'slug': 'tmr-ai',
            'name': 'TMR.AI',
            'division_id': divs['media'].id,
            'cross': [divs['ai']],
            'tagline': 'Source-verified news synthesis with zero outside facts.',
            'short_description': (
                'Applied AI pipeline powering The Modern Reveal: produces structured agreements, differences, '
                'and attributed write-ups strictly constrained to cited source reports.'
            ),
            'long_description_md': (
                'TMR.AI generates structured briefings for multi-source stories on The Modern Reveal: headline summary, '
                '"What the reports agree on", "Where reports differ" (naming which outlet says what), and a full '
                'attributed synthesis.\n\n'
                'Every generated sentence is checked programmatically against the listed outlet reports. Claims, numbers, '
                'or dates unsupported by any listed source are automatically stripped before publication.'
            ),
            'status': 'live',
            'product_type': 'ai',
            'platforms': ['Web', 'Android', 'iOS'],
            'website_url': 'https://themodernreveal.com/tmr-ai',
            'features': [
                {'title': 'Strict source grounding', 'desc': 'Operates solely on reports listed on the story page — no external knowledge injection.', 'icon': 'file-check'},
                {'title': 'Sentence-level verification', 'desc': 'Automated verification removes unsupported claims or uncorroborated figures and dates.', 'icon': 'shield'},
                {'title': 'Agreement vs divergence', 'desc': 'Separates consensus facts from outlet-specific claims so readers spot discrepancies fast.', 'icon': 'git-compare'},
            ],
            'tech_tags': ['Ollama', 'bge-m3', 'Sentence Verification', 'Python'],
            'is_featured': True,
            'sort_order': 2,
            'legal_mode': 'external',
            'external_privacy_url': 'https://themodernreveal.com/privacy',
            'external_terms_url': 'https://themodernreveal.com/terms',
            'external_deletion_url': 'https://themodernreveal.com/data-deletion',
            'faq': [
                {'q': 'Does TMR.AI train on reader data?', 'a': 'No. TMR.AI operates strictly on published news feeds on our own servers and never uses reader accounts or preferences.'},
            ],
        },
        {
            'slug': 'kibbar',
            'name': 'Kibbar',
            'division_id': divs['ai'].id,
            'cross': [],
            'tagline': 'Ship mobile builds. Hear every user.',
            'short_description': (
                'Mobile release distribution and AI review intelligence: secure APK/IPA install links, '
                'build security scans, and automated App Store & Play review triage.'
            ),
            'long_description_md': (
                'Kibbar brings pre-release mobile distribution and post-release user intelligence into a unified workflow '
                'for mobile developers, QA engineers, and product managers.\n\n'
                'Share password-protected, expiring APK and IPA install links with domain rules, run automated build '
                'security scans, track tester leaderboards, and let AI convert incoming App Store and Google Play '
                'reviews into categorized bug reports, feature requests, and review-bombing alerts routed directly into '
                'Slack, Microsoft Teams, Jira, Asana, Notion, GitHub, or signed webhooks.'
            ),
            'status': 'live',
            'product_type': 'saas',
            'platforms': ['Web', 'Android', 'iOS'],
            'website_url': 'https://kibbar.com',
            'features': [
                {'title': 'Secure APK/IPA links', 'desc': 'Distribute builds with passwords, expiry windows, domain restrictions, and install tracking.', 'icon': 'lock'},
                {'title': 'AI review intelligence', 'desc': 'Automatically turns App Store and Google Play reviews into bugs, requests, and sentiment alerts.', 'icon': 'sparkles'},
                {'title': 'Review-bombing alerts', 'desc': 'Detect sudden rating anomalies and sentiment spikes before they escalate.', 'icon': 'bell-ring'},
                {'title': 'Build security scan', 'desc': 'Inspect uploaded mobile binaries for common misconfigurations prior to tester distribution.', 'icon': 'shield-alert'},
                {'title': 'Engineering integrations', 'desc': 'Connect Slack, Teams, Jira, Asana, Notion, GitHub, and signed webhooks.', 'icon': 'webhook'},
                {'title': 'Tester leaderboards', 'desc': 'Keep QA and internal dogfooding cohorts engaged across release cycles.', 'icon': 'trophy'},
            ],
            'tech_tags': ['Web', 'APK/IPA', 'Webhooks', 'AI Triage', 'CI/CD'],
            'is_featured': True,
            'sort_order': 3,
            'legal_mode': 'external',
            'external_privacy_url': 'https://kibbar.com/privacy',
            'external_terms_url': 'https://kibbar.com/terms',
            'external_deletion_url': 'https://kibbar.com/privacy',
            'faq': [
                {'q': 'Which platforms does Kibbar support?', 'a': 'Kibbar supports Android (.apk) and iOS (.ipa) build distribution alongside App Store and Google Play review monitoring.'},
                {'q': 'Where is Kibbar pricing listed?', 'a': 'Plans from Free to Enterprise are maintained directly on kibbar.com.'},
            ],
        },
        {
            'slug': 'rrii',
            'name': 'Rrii',
            'division_id': divs['brands'].id,
            'cross': [],
            'tagline': 'Natural cow dung incense and handcrafted incense holders.',
            'short_description': (
                'Rooted in the earth: charcoal-free, plastic-free incense sticks, cones, and handcrafted wooden '
                'holders made from cow dung sourced from Rrii’s own gaushala.'
            ),
            'long_description_md': (
                'Rrii is a direct-to-consumer brand built around traditional, clean-burning household fragrance. '
                'Every batch of incense sticks and cones is handcrafted without charcoal or plastic packaging, using cow '
                'dung sourced from Rrii’s own gaushala and paired with handcrafted wooden holders.\n\n'
                'Available across three curated collections — **Meditation**, **Prayer**, and **Everyday** — exclusively '
                'through Rrii’s online store.'
            ),
            'status': 'live',
            'product_type': 'store',
            'platforms': ['Web'],
            'website_url': 'https://rrii.in',
            'features': [
                {'title': 'Charcoal-free & plastic-free', 'desc': 'Formulated with natural botanicals and gaushala-sourced cow dung with plastic-free packaging.', 'icon': 'leaf'},
                {'title': 'Curated collections', 'desc': 'Thoughtfully blended aromas across Meditation, Prayer, and Everyday ranges.', 'icon': 'flame'},
                {'title': 'Handcrafted wooden holders', 'desc': 'Solid wood incense holders designed to pair with sticks and cones.', 'icon': 'package'},
            ],
            'tech_tags': ['D2C', 'Natural Goods', 'Sustainable Packaging'],
            'is_featured': True,
            'sort_order': 4,
            'legal_mode': 'external',
            'external_privacy_url': 'https://rrii.in/legal/privacy',
            'external_terms_url': 'https://rrii.in/legal/terms',
            'external_deletion_url': 'https://rrii.in/legal/privacy',
            'faq': [
                {'q': 'Where can I buy Rrii products?', 'a': 'All Rrii collections ship directly from rrii.in.'},
            ],
        },
        {
            'slug': 'co-op-off-road',
            'name': 'Co-op Off-road',
            'division_id': divs['games'].id,
            'cross': [],
            'tagline': 'Cosy-but-challenging co-op off-road driving for mobile (working title).',
            'short_description': (
                'Drive heavy vehicles through mud, rivers, and mountain passes with 1–4 friends — winching stuck '
                'convoys out, clearing blockers, and building lasting roads together.'
            ),
            'long_description_md': (
                'Co-op Off-road (working title, in active development) is a landscape mobile cooperative driving game '
                'built in Unity 6.\n\n'
                'Instead of racing timers, 1–4 players work together across heavy terrain: attaching winches to trees, '
                'rocks, or friends’ rigs, clearing fallen timber and rockslides, hauling cargo, and laying persistent log '
                'or gravel roads across deep mud.'
            ),
            'status': 'coming_soon',
            'product_type': 'game',
            'platforms': ['iOS', 'Android'],
            'features': [
                {'title': 'Cooperative winch rescues', 'desc': 'Physics-driven winch joints let players haul stuck teammates or heavy obstacles together.', 'icon': 'anchor'},
                {'title': 'Persistent road building', 'desc': 'Delivered cargo lets convoys lay spline-based log roads, gravel paths, and bridges that stay built.', 'icon': 'route'},
                {'title': '2–4 player room-code multiplayer', 'desc': 'Host-authoritative Netcode for GameObjects over Unity Relay and Lobby with zero port forwarding.', 'icon': 'users'},
            ],
            'tech_tags': ['Unity 6', 'URP', 'Netcode for GameObjects', 'Unity Relay', 'C#'],
            'is_featured': True,
            'sort_order': 5,
            'legal_mode': 'hosted',
            'has_ads': False,
            'has_iap': False,
            'has_accounts': False,
            'child_directed': False,
            'uses_att': False,
            'account_deletion_in_app': (
                'Co-op Off-road currently stores local world saves on-device without mandatory user accounts. '
                'Uninstalling the app removes local save data (or clear app data in device settings).'
            ),
            'account_deletion_web': (
                'If you later link a cloud account or wish to remove any multiplayer diagnostic records, submit a '
                'request at https://ramanouse.com/contact (select "Legal / privacy request" -> Co-op Off-road).'
            ),
            'faq': [
                {'q': 'When is Co-op Off-road launching?', 'a': 'Co-op Off-road is currently in active development for iOS and Android. Store links will be added upon beta/launch.'},
                {'q': 'Is it pay-to-win?', 'a': 'No. Vehicle progression is earned through missions; any future optional cosmetics will never affect gameplay physics.'},
            ],
        },
        {
            'slug': 'paper-trail',
            'name': 'Paper Trail',
            'division_id': divs['games'].id,
            'cross': [],
            'tagline': 'Asymmetric investigation and social deduction in a living AI-driven city.',
            'short_description': (
                'An asymmetric strategy and deduction game for 1–3 players: commit the cover-up as the Insider, '
                'gather leaks as the Whistleblower, or break the story as the Media.'
            ),
            'long_description_md': (
                'Paper Trail (in development) drops players into a procedurally generated city and scandal written by AI '
                'and governed by deterministic server rules.\n\n'
                'Across Live, Fast, or Daily match paces, one player operates as the Insider trying to execute and hide '
                'a scheme while leaving physical and financial traces, while the Whistleblower and Media race to verify '
                'evidence on a corkboard and publish an exposé before the deadline.'
            ),
            'status': 'coming_soon',
            'product_type': 'game',
            'platforms': ['iOS', 'Android'],
            'features': [
                {'title': 'True role asymmetry', 'desc': 'Insider, Whistleblower, and Media each play with distinct actions, visibility scopes, and win conditions.', 'icon': 'eye'},
                {'title': 'Live, Fast & Daily paces', 'desc': 'Play a 20-minute session with friends on a call or a week-long asynchronous campaign.', 'icon': 'clock'},
                {'title': 'Living city newspaper', 'desc': 'AI-generated morning briefings and push notifications react to player traces and leaks.', 'icon': 'newspaper'},
            ],
            'tech_tags': ['Unity 6', 'Flask', 'Socket.IO', 'MySQL', 'Redis', 'FCM'],
            'is_featured': True,
            'sort_order': 6,
            'legal_mode': 'hosted',
            'has_ads': False,
            'has_iap': False,
            'has_accounts': True,
            'child_directed': False,
            'uses_att': False,
            'account_deletion_in_app': (
                'Open Settings -> Account -> Delete Account inside Paper Trail to permanently delete your profile, '
                'sign-in links, device push tokens, and match participation records.'
            ),
            'account_deletion_web': (
                'Submit a deletion request via https://ramanouse.com/contact (select "Legal / privacy request" -> '
                'Paper Trail) with your display name or registered email/Apple/Google sign-in identifier.'
            ),
            'faq': [
                {'q': 'Can Paper Trail be played solo?', 'a': 'Yes. 1–3 human players can join any match, and utility-AI bots fill any remaining seats.'},
            ],
        },
        {
            'slug': 'ramanouse-monitor',
            'name': 'Ramanouse Monitor',
            'division_id': divs['apps'].id,
            'cross': [],
            'tagline': 'Know the moment anything goes down.',
            'short_description': (
                'Free uptime monitoring for websites, APIs, servers, databases and cron jobs, with instant alerts '
                'on email, Slack, Discord, Telegram and Teams, plus public status pages.'
            ),
            'long_description_md': (
                'Ramanouse Monitor checks your services from the internet on a schedule, keeps every result, opens an '
                'incident when something stays down, and alerts your team the moment it happens.\n\n'
                'Monitor HTTP endpoints and keywords, TCP ports, ping, DNS records and SSL certificates, run health '
                'queries against MySQL, PostgreSQL, Redis and MongoDB, and catch silent cron-job failures with '
                'heartbeat monitors.\n\n'
                'Invite your team with roles, publish a branded status page with 90-day uptime, embed uptime badges, '
                'schedule maintenance windows, and automate everything through a REST API. Free while in beta.'
            ),
            'status': 'beta',
            'product_type': 'saas',
            'platforms': ['Web'],
            'website_url': 'https://monitor.ramanouse.com',
            'other_links': [
                {'label': 'Docs & API', 'url': 'https://monitor.ramanouse.com/docs'},
                {'label': 'Pricing', 'url': 'https://monitor.ramanouse.com/pricing'},
            ],
            'features': [
                {'title': '11 check types', 'desc': 'HTTP, keyword, TCP, ping, DNS, SSL expiry, MySQL, PostgreSQL, Redis, MongoDB and heartbeats.', 'icon': 'activity'},
                {'title': 'Alerts where you work', 'desc': 'Email, Slack, Discord, Telegram, Microsoft Teams, Google Chat and signed webhooks.', 'icon': 'bell-ring'},
                {'title': 'Public status pages', 'desc': 'Branded pages with live status, 90-day uptime bars and incident history.', 'icon': 'globe'},
                {'title': 'Incidents & history', 'desc': 'Retry-confirmed incidents, response-time charts and a full alert log.', 'icon': 'line-chart'},
                {'title': 'Teams & workspaces', 'desc': 'Invite teammates as owner, admin, editor or viewer across multiple workspaces.', 'icon': 'users'},
                {'title': 'REST API & badges', 'desc': 'Manage monitors with API keys and embed status/uptime badges in READMEs.', 'icon': 'code'},
            ],
            'tech_tags': ['Flask', 'MySQL', 'APScheduler', 'Jinja', 'REST API'],
            'is_featured': True,
            'sort_order': 7,
            'legal_mode': 'external',
            'external_privacy_url': 'https://monitor.ramanouse.com/privacy',
            'external_terms_url': 'https://monitor.ramanouse.com/terms',
            'external_deletion_url': 'https://monitor.ramanouse.com/privacy',
            'faq': [
                {'q': 'Is Ramanouse Monitor free?', 'a': 'Yes. It is free while in beta: up to 50 monitors per workspace with checks as often as every minute.'},
                {'q': 'Can it monitor private servers?', 'a': 'Checks run from the public internet, so targets must be publicly reachable. Use heartbeat monitors for jobs inside private networks.'},
                {'q': 'How do I delete my data?', 'a': 'Delete a workspace from its settings or your whole account from Account settings; data is removed from live systems immediately.'},
            ],
        },
    ]

    out: dict[str, Product] = {}
    for spec in specs:
        cross = spec.pop('cross', [])
        prod = Product.query.filter_by(slug=spec['slug']).first()
        if not prod:
            prod = Product(**spec, is_visible=True)
            prod.cross_divisions = cross
            db.session.add(prod)
            db.session.commit()
        out[spec['slug']] = prod

    # Seed actual SDK and data inventory rows inspected from unity-games/
    coop = out['co-op-off-road']
    if not coop.data_inventory:
        coop_inv = [
            ProductDataInventory(
                product_id=coop.id,
                data_category='Diagnostics',
                data_type='Crash logs & performance diagnostics (Unity Engine)',
                collected=True,
                shared=False,
                optional=False,
                ephemeral=False,
                purpose=['App functionality', 'Analytics & stability'],
                retention='Up to 90 days',
                notes='Inspected from Unity Packages/manifest.json (UnityEngine modules).',
                sort_order=1,
            ),
            ProductDataInventory(
                product_id=coop.id,
                data_category='App activity / Multiplayer',
                data_type='Multiplayer room codes & ephemeral relay state',
                collected=True,
                shared=True,
                optional=True,
                ephemeral=True,
                purpose=['Multiplayer networking (host-authoritative co-op)'],
                retention='Ephemeral (discarded when session closes)',
                notes='Uses com.unity.netcode.gameobjects, com.unity.transport, and com.unity.services.multiplayer.',
                sort_order=2,
            ),
        ]
        coop_sdks = [
            ProductSdk(
                product_id=coop.id,
                name='Unity Engine & Unity Gaming Services (Relay / Lobby / Netcode)',
                purpose='3D rendering, physics, crash diagnostics, and peer-relayed co-op multiplayer sessions',
                privacy_url='https://unity.com/legal/privacy-policy',
                sort_order=1,
            ),
        ]
        db.session.add_all(coop_inv + coop_sdks)
        db.session.commit()

    pt = out['paper-trail']
    if not pt.data_inventory:
        pt_inv = [
            ProductDataInventory(
                product_id=pt.id,
                data_category='Personal info',
                data_type='Display name & auth provider ID (Apple, Google, or Guest)',
                collected=True,
                shared=False,
                optional=False,
                ephemeral=False,
                purpose=['Account management', 'App functionality'],
                retention='Until account deletion',
                notes='Inspected from paper-trail/docs/04_BACKEND_ARCHITECTURE.md users table.',
                sort_order=1,
            ),
            ProductDataInventory(
                product_id=pt.id,
                data_category='Device or other IDs',
                data_type='Firebase Cloud Messaging (FCM) push token, platform, timezone',
                collected=True,
                shared=True,
                optional=True,
                ephemeral=False,
                purpose=['Match phase & newspaper push notifications'],
                retention='While notifications are enabled or until account deletion',
                notes='Inspected from user_devices table & FCM HTTP v1 worker.',
                sort_order=2,
            ),
            ProductDataInventory(
                product_id=pt.id,
                data_category='Messages & App activity',
                data_type='In-match actions, corkboard links, and private/square match messages',
                collected=True,
                shared=False,
                optional=False,
                ephemeral=False,
                purpose=['Multiplayer gameplay', 'Match history & epilogues'],
                retention='Retained with match record until deletion/anonymization',
                notes='Inspected from match_events and messages tables.',
                sort_order=3,
            ),
        ]
        pt_sdks = [
            ProductSdk(
                product_id=pt.id,
                name='Unity Engine (UnityWebRequest / URP)',
                purpose='2D client rendering, local state, and API/WebSocket communication',
                privacy_url='https://unity.com/legal/privacy-policy',
                sort_order=1,
            ),
            ProductSdk(
                product_id=pt.id,
                name='Google Firebase Cloud Messaging (FCM)',
                purpose='Delivering turn, morning-paper, and alert push notifications',
                privacy_url='https://firebase.google.com/support/privacy',
                sort_order=2,
            ),
            ProductSdk(
                product_id=pt.id,
                name='Sign in with Apple / Google Sign-In',
                purpose='Optional cross-device authentication (alongside guest accounts)',
                privacy_url='https://www.apple.com/legal/privacy/',
                sort_order=3,
            ),
        ]
        db.session.add_all(pt_inv + pt_sdks)
        db.session.commit()

    return out


def seed_legal_docs(products: dict[str, Product]):
    # 1. Company-wide draft docs (status='draft' until owner fills site_settings and publishes)
    for item in COMPANY_LEGAL_DRAFTS:
        doc = LegalDocument.query.filter_by(scope='company', slug=item['slug']).first()
        if not doc:
            doc = LegalDocument(
                slug=item['slug'],
                title=item['title'],
                summary=item['summary'],
                scope='company',
                product_id=None,
                doc_type=item['doc_type'],
                sort_order=item['sort_order'],
            )
            db.session.add(doc)
            db.session.flush()
            ver = LegalVersion(
                document_id=doc.id,
                version='1.0-draft',
                effective_date=None,
                content_md=item['content_md'],
                change_summary='Initial legal draft prepared for counsel review.',
                status='draft',
            )
            db.session.add(ver)
            db.session.commit()

    # 2. Per-product hosted docs (Co-op Off-road and Paper Trail)
    for slug in ('co-op-off-road', 'paper-trail'):
        prod = products[slug]
        for idx, (doc_type, title_prefix, summary) in enumerate(
            [
                ('privacy', 'Privacy Policy', f'Store-ready privacy policy and data safety disclosures for {prod.name}.'),
                ('terms', 'Terms / EULA', f'End-user licence agreement and terms of use for {prod.name}.'),
                ('data-deletion', 'Account & Data Deletion', f'In-app and web deletion instructions for {prod.name}.'),
            ],
            start=1,
        ):
            doc = LegalDocument.query.filter_by(scope='product', product_id=prod.id, doc_type=doc_type).first()
            if not doc:
                doc = LegalDocument(
                    slug=f'apps-{prod.slug}-{doc_type}',
                    title=f'{prod.name} — {title_prefix}',
                    summary=summary,
                    scope='product',
                    product_id=prod.id,
                    doc_type=doc_type,
                    sort_order=idx,
                )
                db.session.add(doc)
                db.session.flush()
                ver = LegalVersion(
                    document_id=doc.id,
                    version='1.0-draft',
                    effective_date=None,
                    content_md=LegalService.build_app_legal_markdown(prod, doc_type),
                    change_summary=f'Initial per-app draft generated from {prod.name} data inventory.',
                    status='draft',
                )
                db.session.add(ver)
                db.session.commit()


def seed_blog(divs: dict[str, Division]):
    tag_specs = [
        ('company', 'Company'),
        ('engineering', 'Engineering'),
        ('products', 'Products'),
    ]
    tags: dict[str, BlogTag] = {}
    for slug, name in tag_specs:
        t = BlogTag.query.filter_by(slug=slug).first()
        if not t:
            t = BlogTag(slug=slug, name=name)
            db.session.add(t)
            db.session.commit()
        tags[slug] = t

    now = utcnow()
    posts = [
        {
            'slug': 'introducing-ramanouse-labs',
            'title': 'Introducing Ramanouse Labs',
            'excerpt': 'Why we organized our news, developer tools, games, and consumer goods under one focused studio.',
            'division_id': None,
            'is_featured': True,
            'tag_slugs': ['company', 'products'],
            'body_md': """Ramanouse Labs LLP is an independent technology group building products people return to every day — spanning journalism tools, mobile developer infrastructure, cooperative games, and sustainable physical goods.

## Five Focused Divisions

Rather than forcing every product into one template, we organize our work into five clear divisions:

1. **Media** — [The Modern Reveal (TMR)](/products/the-modern-reveal), helping readers compare how hundreds of outlets report the same event.
2. **Games** — Cooperative physics and asymmetric strategy titles including [Co-op Off-road](/products/co-op-off-road) and [Paper Trail](/products/paper-trail).
3. **Apps & Web** — Everyday mobile and web software, anchored by TMR on iOS and Android.
4. **AI & Dev Tools** — Applied systems like [Kibbar](/products/kibbar) for mobile release teams and [TMR.AI](/products/tmr-ai) for strictly source-grounded synthesis.
5. **Consumer Brands** — [Rrii](/products/rrii), crafting natural charcoal-free cow dung incense and wooden holders.

## How We Build

We share a few core habits across every division: ship real products before talking about them, treat user privacy as an engineering constraint rather than an afterthought, and keep AI grounded in verifiable sources rather than hype.

Every company policy and upcoming app legal page lives at a permanent address under [/legal](/legal) — designed to keep both readers and app store reviewers informed clearly.
""",
        },
        {
            'slug': 'how-tmr-cross-checks-the-news',
            'title': 'How The Modern Reveal cross-checks the news',
            'excerpt': 'Inside TMR’s story grouping, deterministic confidence scoring, and strict source verification.',
            'division_id': divs['media'].id,
            'is_featured': False,
            'tag_slugs': ['engineering', 'products'],
            'body_md': """Most news apps show a single feed of isolated links. When an important event breaks, readers end up opening half a dozen tabs just to see whether outlets actually agree on the facts.

[The Modern Reveal (TMR)](/products/the-modern-reveal) takes a structural approach instead:

## 1. Story Grouping Across Languages

TMR tracks public feeds across national, regional, Indian-language, and international outlets. Reports covering the same event are grouped into a single story page using multilingual semantic embeddings paired with geographic and word-overlap guards.

## 2. Deterministic Confidence, Never Guesswork

A story's confidence score is computed from a transparent formula combining how many outlets reported it, reader-submitted outlet reliability ratings, and how closely their reports align. **Verified** is reserved exclusively for human fact-checks, never automated scores.

## 3. TMR.AI With Sentence Verification

When two or more outlets cover a story, [TMR.AI](/products/tmr-ai) summarizes agreements and differences strictly from the listed source reports. Every sentence, figure, and date is verified programmatically against those sources — unsupported sentences are discarded automatically.
""",
        },
        {
            'slug': 'inside-kibbar',
            'title': 'Inside Kibbar: shipping mobile builds and hearing every user',
            'excerpt': 'Combining secure APK/IPA test distribution with AI-triaged App Store and Play Store feedback.',
            'division_id': divs['ai'].id,
            'is_featured': False,
            'tag_slugs': ['products', 'engineering'],
            'body_md': """Mobile teams spend significant engineering hours juggling two disconnected loops: getting pre-release `.apk` and `.ipa` binaries safely onto tester devices, and sorting through thousands of production App Store and Google Play reviews once a build ships.

[Kibbar](/products/kibbar) unifies both workflows in one place:

## Pre-Release Distribution With Guardrails

Every shared build link supports passwords, expiry windows, domain allow-lists, and automated binary security scans — alongside tester leaderboards that make QA runs transparent.

## Turning Reviews Into Actionable Engineering Work

Once your app is live, Kibbar continuously ingests store reviews, classifies bugs versus feature requests, watches for sudden review-bombing spikes, and pushes structured alerts directly into Slack, Microsoft Teams, Jira, Asana, Notion, GitHub, and signed webhooks.
""",
        },
    ]

    for p in posts:
        existing = BlogPost.query.filter_by(slug=p['slug']).first()
        if not existing:
            post = BlogPost(
                slug=p['slug'],
                title=p['title'],
                excerpt=p['excerpt'],
                body_md=p['body_md'],
                division_id=p['division_id'],
                status='published',
                published_at=now,
                reading_minutes=estimate_reading_minutes(p['body_md']),
                is_featured=p['is_featured'],
                seo_title=p['title'],
                seo_description=p['excerpt'],
            )
            post.tags = [tags[s] for s in p['tag_slugs']]
            db.session.add(post)
            db.session.commit()


def seed_redirects(products: dict[str, Product]):
    # Ensure external products have clean redirect entries stored too
    for slug in ('the-modern-reveal', 'tmr-ai', 'kibbar', 'rrii'):
        prod = products[slug]
        pairs = [
            (f'/legal/apps/{prod.slug}/privacy', prod.external_privacy_url),
            (f'/legal/apps/{prod.slug}/terms', prod.external_terms_url),
            (f'/legal/apps/{prod.slug}/data-deletion', prod.external_deletion_url),
        ]
        for src, dst in pairs:
            if dst and not Redirect.query.filter_by(from_path=src).first():
                db.session.add(Redirect(from_path=src, to_path=dst, code=301, is_active=True))
    db.session.commit()


def seed_initial_admin():
    email = (app.config.get('INITIAL_ADMIN_EMAIL') or '').strip().lower()
    password = (app.config.get('INITIAL_ADMIN_PASSWORD') or '').strip()
    if not email or not password:
        return
    if AdminUser.query.filter_by(email=email).first():
        return
    user = AdminUser(
        email=email,
        full_name='Owner',
        password_hash=hash_password(password),
        totp_secret=generate_totp_secret(),
        totp_enabled=False,
        role='owner',
        is_active=True,
    )
    db.session.add(user)
    db.session.commit()


def seed_all():
    with app.app_context():
        db.create_all()
        seed_settings()
        divs = seed_divisions()
        products = seed_products(divs)
        seed_legal_docs(products)
        seed_blog(divs)
        seed_redirects(products)
        seed_initial_admin()
        print('✅ Seeded Ramanouse database (divisions, products, legal drafts, blog posts, redirects).')


if __name__ == '__main__':
    seed_all()
