from flask import current_app, render_template

from kadi.lib.mails.backend import EmailBackend
from kadi.lib.mails.message import EmailMultiAlternatives
from kadi.lib.tasks.utils import launch_task


def send_mail(subject, message, to_addresses, from_address=None, cc=None,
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
        if html_message:
            mail.attach_alternative(html_message, 'text/html')

        return mail.send()


def _send_mail(args=(), kwargs=None):
    kwargs = kwargs if kwargs is not None else {}
    return launch_task(
        'kadi.notifications.send_mail',
        args=args,
        kwargs=kwargs,
        keep_result=False,
    )


def send_email_confirmation_mail(email, name, token):
    return _send_mail(
        args=(
            '[Kadi4Mat] Email Confirmation',
            render_template(
                'notifications/mails/email_confirmation.txt',
                name=name,
                token=token,
            ),
            [email],
        ),
        kwargs={
            'html_message': render_template(
                'notifications/mails/email_confirmation.html',
                name=name,
                token=token,
            )
        }
    )


def send_password_reset_mail(email, name, token):
    return _send_mail(
        args=(
            '[Kadi4Mat] Password Reset Request',
            render_template(
                'notifications/mails/password_reset.txt',
                name=name,
                token=token,
            ),
            [email],
        ),
        kwargs={
            'html_message': render_template(
                'notifications/mails/password_reset.html',
                name=name,
                token=token,
            )
        }
    )


def send_feedback_mail(user, content):
    return _send_mail(
        args=(
            '[Kadi4Mat] Feedback',
            render_template(
                'notifications/mails/feedback.txt',
                name=user.identity.displayname,
                identifier=user.identity.identifier,
                identity_type=user.identity.Meta.identity_type['name'],
                content=content,
            ),
            current_app.config['MAIL_ADMINS'],
        ),
    )
