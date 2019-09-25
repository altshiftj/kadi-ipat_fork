from celery.utils.log import get_task_logger

from .mails import send_mail
from kadi.ext.celery import celery


logger = get_task_logger(__name__)


@celery.task(name='kadi.notifications.send_mail')
def send_mail_task(subject, message, to_addresses, from_address=None, cc=None,
                   bcc=None, attachments=None, reply_to=None,
                   html_message=None, headers=None, **kwargs):
    with celery.flask_app.app_context():
        try:
            return send_mail(
                subject,
                message,
                to_addresses,
                from_address=from_address,
                cc=cc,
                bcc=bcc,
                attachments=attachments,
                reply_to=reply_to,
                html_message=html_message,
                headers=headers,
            )
        except Exception as e:
            logger.exception(e)
            return 0
