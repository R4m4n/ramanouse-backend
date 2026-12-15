"""Background worker for queued transactional emails and periodic data retention cleanup."""
import argparse
import logging
import time

from app import app
from services.mail_service import MailService
from services.retention_service import RetentionService

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s [worker] %(message)s')
log = logging.getLogger(__name__)


def run_once():
    with app.app_context():
        mail_res = MailService.flush_queue(limit=50)
        ret_res = RetentionService.run_cleanup()
        log.info('Mail flush: %s | Retention: %s', mail_res, ret_res)


def run_forever():
    poll_s = max(2, int(app.config.get('WORKER_POLL_SECONDS', 5)))
    retention_s = max(60, int(app.config.get('RETENTION_INTERVAL_HOURS', 24)) * 3600)
    last_retention = 0.0
    log.info('Starting Ramanouse worker (poll=%ss, retention=%ss)', poll_s, retention_s)
    while True:
        with app.app_context():
            try:
                res = MailService.flush_queue(limit=25)
                if res['sent'] or res['failed']:
                    log.info('Mail cycle: %s', res)
            except Exception as exc:
                log.exception('Mail worker cycle failed: %s', exc)

            now = time.time()
            if now - last_retention >= retention_s:
                try:
                    ret = RetentionService.run_cleanup()
                    log.info('Retention cycle: %s', ret)
                    last_retention = now
                except Exception as exc:
                    log.exception('Retention cleanup failed: %s', exc)
        time.sleep(poll_s)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Ramanouse background worker')
    parser.add_argument('--once', action='store_true', help='Run one email + retention cycle and exit')
    args = parser.parse_args()
    if args.once:
        run_once()
    else:
        run_forever()
