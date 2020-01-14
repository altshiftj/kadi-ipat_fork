from flask import render_template

from kadi.ext.db import db
from kadi.lib.tasks.models import Task
from kadi.modules.records.models import File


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
