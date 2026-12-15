"""Create or reset an admin user from the CLI (never stores secrets in code)."""
import argparse
import getpass
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db
from common.security import generate_totp_secret, hash_password
from models.admin import AdminUser


def main():
    parser = argparse.ArgumentParser(description='Create or update a Ramanouse admin user')
    parser.add_argument('--email', required=True)
    parser.add_argument('--name', default='Owner')
    parser.add_argument('--role', choices=['owner', 'editor'], default='owner')
    parser.add_argument('--password', default=None, help='Optional; prompts securely if omitted')
    args = parser.parse_args()

    password = args.password or getpass.getpass('Password (min 12 chars recommended): ')
    if len(password) < 8:
        raise SystemExit('Password must be at least 8 characters.')

    email = args.email.strip().lower()
    with app.app_context():
        user = AdminUser.query.filter_by(email=email).first()
        if user:
            user.password_hash = hash_password(password)
            user.role = args.role
            user.full_name = args.name
            user.is_active = True
            action = 'Updated'
        else:
            user = AdminUser(
                email=email,
                full_name=args.name,
                password_hash=hash_password(password),
                totp_secret=generate_totp_secret(),
                totp_enabled=False,
                role=args.role,
                is_active=True,
            )
            db.session.add(user)
            action = 'Created'
        db.session.commit()
        print(f'{action} admin {email} (role={user.role}). Sign in at /admin/login to scan your 2FA QR code.')


if __name__ == '__main__':
    main()
