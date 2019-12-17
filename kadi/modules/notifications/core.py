from flask import current_app, render_template

from kadi.ext.db import db
from kadi.lib.mails.backend import EmailBackend
from kadi.lib.mails.message import EmailMultiAlternatives
from kadi.lib.tasks.core import launch_task
from kadi.lib.tasks.models import Task
from kadi.modules.records.models import File


def _launch_mail_task(args=(), kwargs=None):
    kwargs = kwargs if kwargs is not None else {}
    return launch_task(
        'kadi.notifications.send_mail',
        args=args,
        kwargs=kwargs,
        keep_result=False,
    )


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


def send_email_confirmation_mail(email, displayname, token):
    return _launch_mail_task(
        args=(
            '[Kadi4Mat] Email Confirmation',
            render_template(
                'notifications/mails/email_confirmation.txt',
                displayname=displayname,
                token=token,
            ),
            [email],
        ),
        kwargs={
            'html_message': render_template(
                'notifications/mails/email_confirmation.html',
                displayname=displayname,
                token=token,
            )
        }
    )


def send_password_reset_mail(email, displayname, token):
    return _launch_mail_task(
        args=(
            '[Kadi4Mat] Password Reset Request',
            render_template(
                'notifications/mails/password_reset.txt',
                displayname=displayname,
                token=token,
            ),
            [email],
        ),
        kwargs={
            'html_message': render_template(
                'notifications/mails/password_reset.html',
                displayname=displayname,
                token=token,
            )
        }
    )


def create_user_notification(notification):
    title = 'Information'
    body = notification.name

    if notification.name == 'task_status':
        task = Task.query.get(notification.data['task_id'])

        if task.name == 'kadi.records.package_files':
            title = 'Packaging files'

            if task.state == 'running':
                body = render_template(
                    'notifications/snippets/packaging_files.html',
                    progress=task.progress,
                )
            elif task.state == 'success':
                file = File.query.get(task.result['file_id'])

                if not file:
                    body = 'The download link has expired.'
                else:
                    body = render_template(
                        'notifications/snippets/download_ready.html',
                        file=file,
                    )
            else:
                body = 'Error while packaging files.'

        elif task.name == 'kadi.plugins.run_calculation':
            title = "'{}'".format(task.arguments['args'][0])

            if task.state == 'running':
                body = render_template(
                    'notifications/snippets/calculation_running.html',
                    progress=task.progress,
                )
            elif task.state == 'success':
                body = render_template(
                    'notifications/snippets/calculation_successful.html',
                    record=task.arguments['args'][1],
                )
            else:
                body = 'Error while running calculation.'

        if task.state == 'pending':
            body = 'Waiting for available resources...'

        title = "{} ({})".format(title, task.state.capitalize())

    return title, body


def dismiss_notification(notification):
    if notification.name == 'task_status':
        task = Task.query.get(notification.data['task_id'])
        if task.name in ['kadi.records.package_files',
                         'kadi.plugins.run_calculation']:
            task.revoke()

    db.session.delete(notification)
