from flask import current_app

from .backend import EmailBackend
from .message import EmailMultiAlternatives


def send_mail(*, subject, message, to_addresses, from_address=None, cc=None,
              bcc=None, attachments=None, reply_to=None, html_message=None,
              headers=None):
    from_address = (from_address if from_address is not None else
                    current_app.config['MAIL_NO_REPLY'])

    with EmailBackend() as connection:
        mail = EmailMultiAlternatives(
            subject,
            message,
            to=to_addresses,
            from_email=from_address,
            cc=cc,
            bcc=bcc,
            attachments=attachments,
            reply_to=reply_to,
            headers=headers,
            connection=connection,
        )

        if html_message is not None:
            mail.attach_alternative(html_message, 'text/html')

        return mail.send()
