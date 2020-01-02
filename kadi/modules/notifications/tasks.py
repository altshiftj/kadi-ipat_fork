from flask import current_app

from kadi.ext.celery import celery
from kadi.lib.mails.utils import send_mail
from kadi.lib.tasks.core import launch_task


@celery.task(name='kadi.notifications.send_mail', bind=True)
def _send_mail_task(self, *, subject, message, to_addresses, from_address=None,
                    cc=None, bcc=None, attachments=None, reply_to=None,
                    html_message=None, headers=None, **kwargs):
    with celery.flask_app.app_context():
        try:
            return send_mail(
                subject=subject,
                message=message,
                to_addresses=to_addresses,
                from_address=from_address,
                cc=cc,
                bcc=bcc,
                attachments=attachments,
                reply_to=reply_to,
                html_message=html_message,
                headers=headers,
            )

        except ConnectionRefusedError as e:
            self.retry(countdown=60, exc=e)

        except Exception as e:
            current_app.logger.exception(e)
            return 0


def start_send_mail_task(*, subject, message, to_addresses, from_address=None,
                         cc=None, bcc=None, attachments=None, reply_to=None,
                         html_message=None, headers=None):
    return launch_task(
        'kadi.notifications.send_mail',
        kwargs={
            'subject': subject,
            'message': message,
            'to_addresses': to_addresses,
            'from_address': from_address,
            'cc': cc,
            'bcc': bcc,
            'attachments': attachments,
            'reply_to': reply_to,
            'html_message': html_message,
            'headers': headers,
        },
    )
