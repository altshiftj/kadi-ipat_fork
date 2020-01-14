from flask import render_template

from .tasks import start_send_mail_task


def send_email_confirmation_mail(email, displayname, token):
    text_message = render_template(
        'notifications/mails/email_confirmation.txt',
        displayname=displayname,
        token=token,
    )

    html_message = render_template(
        'notifications/mails/email_confirmation.html',
        displayname=displayname,
        token=token,
    )

    return start_send_mail_task(
        subject='[Kadi4Mat] Email Confirmation',
        message=text_message,
        html_message=html_message,
        to_addresses=[email],
    )


def send_password_reset_mail(email, displayname, token):
    text_message = render_template(
        'notifications/mails/password_reset.txt',
        displayname=displayname,
        token=token,
    )

    html_message = render_template(
        'notifications/mails/password_reset.html',
        displayname=displayname,
        token=token,
    )

    return start_send_mail_task(
        subject='[Kadi4Mat] Password Reset Request',
        message=text_message,
        html_message=html_message,
        to_addresses=[email],
    )
