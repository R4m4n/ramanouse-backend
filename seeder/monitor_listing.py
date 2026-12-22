"""Ramanouse Monitor's product listing.

`seed_all` uses it to create the product. The seeder never changes a product that
already exists, so after editing this file apply it to a running database with:

    python -m scripts.update_monitor_listing            # show what would change
    python -m scripts.update_monitor_listing --apply    # save and refresh the website
"""

MONITOR_SLUG = 'ramanouse-monitor'
MONITOR_URL = 'https://monitor.ramanouse.com'

MONITOR_LISTING = {
    'name': 'Ramanouse Monitor',
    'tagline': 'Find out before your customers do.',
    'short_description': (
        'Free uptime monitoring for websites, APIs, databases and cron jobs. When something really is down, it tells '
        'your team on Slack, email, Telegram, Discord or Teams.'
    ),
    'long_description_md': (
        'Ramanouse Monitor checks your sites, APIs, databases and cron jobs around the clock. A failed check is '
        'repeated about 20 seconds later before anyone is alerted, so a brief blip does not wake your team.\n\n'
        'A page can load while the database behind it is failing, so there are eleven kinds of check: HTTP and '
        'keyword, SSL certificates, DNS, TCP ports, ping, PostgreSQL, MySQL, Redis, MongoDB, and heartbeats for cron '
        'jobs that silently stop running. Each alert says which service broke, what the check saw and when it '
        'started.\n\n'
        'Share a public status page with 90 days of history, keep planned work quiet with maintenance windows, invite '
        'your team, and automate the rest through the REST API. It is free, with no card to enter and no trial that '
        'runs out.'
    ),
    'status': 'live',
    'product_type': 'saas',
    'platforms': ['Web'],
    'website_url': MONITOR_URL,
    'other_links': [
        {'label': 'Docs & API', 'url': f'{MONITOR_URL}/docs'},
        {'label': 'Pricing', 'url': f'{MONITOR_URL}/pricing'},
    ],
    'features': [
        {'title': 'Eleven kinds of check', 'desc': 'HTTP, keyword, SSL, DNS, TCP, ping, PostgreSQL, MySQL, Redis, MongoDB and cron-job heartbeats.', 'icon': 'activity'},
        {'title': 'Alerts that say what broke', 'desc': 'Email, Slack, Discord, Telegram, Microsoft Teams, Google Chat and webhooks, with reminders while it stays down.', 'icon': 'bell-ring'},
        {'title': 'No false alarms from a blip', 'desc': 'A failure is checked again before an incident opens. Choose more re-checks, or none.', 'icon': 'line-chart'},
        {'title': 'Public status pages', 'desc': 'Live status, 90 days of history and recent incidents, without exposing your hostnames.', 'icon': 'globe'},
        {'title': 'Made for teams', 'desc': 'Invite people as owner, admin, editor or viewer. Each person chooses whether to get alert emails.', 'icon': 'users'},
        {'title': 'REST API & badges', 'desc': 'Create and pause monitors from your scripts, and embed status and uptime badges.', 'icon': 'code'},
    ],
    'tech_tags': ['Flask', 'MySQL', 'APScheduler', 'Jinja', 'REST API'],
    'is_featured': True,
    'sort_order': 7,
    'legal_mode': 'external',
    'external_privacy_url': f'{MONITOR_URL}/privacy',
    'external_terms_url': f'{MONITOR_URL}/terms',
    'external_deletion_url': f'{MONITOR_URL}/privacy',
    'faq': [
        {'q': 'Is Ramanouse Monitor free?', 'a': 'Yes. Each workspace gets 50 monitors checked as often as every minute, 10 team members, 5 status pages and 90 days of history. Paid plans with higher limits may come later.'},
        {'q': 'How soon will I hear about an outage?', 'a': 'Checks run up to every minute, and a failure is checked again about 20 seconds later before an alert is sent.'},
        {'q': 'Can it monitor private servers?', 'a': 'Checks run from the public internet, so targets must be publicly reachable. Use heartbeat monitors for jobs inside private networks.'},
        {'q': 'Is it safe to give it a database login?', 'a': 'Passwords, request headers, webhook URLs and bot tokens are encrypted before they are stored. We still recommend a read-only user made just for monitoring.'},
        {'q': 'How do I delete my data?', 'a': 'Delete a workspace from its settings, or your whole account from Account settings. Data is removed from live systems immediately and from backups within 30 days.'},
    ],
}
