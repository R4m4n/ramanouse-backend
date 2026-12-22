"""Bring the existing Ramanouse Monitor product in line with seeder/monitor_listing.py.

Shows the changes by default; pass --apply to save them. Overwrites edits made to
these fields in the admin. Images, visibility and division are left alone.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db
from integrations.revalidate import RevalidateClient
from models.products import Product
from seeder.monitor_listing import MONITOR_LISTING, MONITOR_SLUG


def main(argv=None):
    parser = argparse.ArgumentParser(description='Update the Ramanouse Monitor product listing')
    parser.add_argument('--apply', action='store_true', help='Save the changes')
    args = parser.parse_args(argv)

    with app.app_context():
        product = Product.query.filter_by(slug=MONITOR_SLUG).first()
        if not product:
            raise SystemExit('Product not found. Run: python -m seeder.seed_all')

        changed = [field for field, value in MONITOR_LISTING.items() if getattr(product, field) != value]
        for field in changed:
            print(f'{field}:\n  - {getattr(product, field)}\n  + {MONITOR_LISTING[field]}')
        if not changed:
            print('Already up to date.')
        if not args.apply:
            if changed:
                print('\nNothing saved. Run again with --apply to save.')
            return

        for field in changed:
            setattr(product, field, MONITOR_LISTING[field])
        db.session.commit()
        ok, detail = RevalidateClient.revalidate(['site', 'divisions', 'products', f'product:{MONITOR_SLUG}'])
        print(f'Saved {len(changed)} field(s). Website refresh: {"ok" if ok else "FAILED"} ({detail})')


if __name__ == '__main__':
    main()
