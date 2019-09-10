from flask import render_template

from kadi.ext.db import db
from kadi.lib.tasks.models import Task
from kadi.modules.records.models import File

def create_user_notification(notification):
    title = 'Information'
    body = notification.name

    if notification.name in ['task_started', 'task_finished']:
        task = Task.query.get(notification.data['task_id'])

        if task.name == 'kadi.records.package_files':
            if notification.name == 'task_started':
                title = 'Preparing download'
                body = render_template(
                    'notifications/snippets/packaging_files.html',
                    progress=task.progress,
                )

            elif notification.name == 'task_finished':
                if task.state == 'success':
                    file = File.query.get(task.result['file_id'])

                    if not file:
                        title = 'Download expired'
                        body = 'The download link has expired.'
                    else:
                        title = 'Download ready'
                        body = render_template(
                            'notifications/snippets/download_ready.html',
                            file=file,
                        )
                else:
                    title = 'Error'
                    body = 'Error packaging files.'

        elif task.name == 'kadi.plugins.run_calculation':
            tool = task.arguments['args'][0]

            if notification.name == 'task_started':
                title = 'Calculation in progress'
                body = render_template(
                    'notifications/snippets/calculation_running.html',
                    name=tool,
                    progress=task.progress,
                )

            elif notification.name == 'task_finished':
                if task.state == 'success':
                    title = 'Calculation finished'
                    body = "'{}' finished successfully.".format(tool)
                else:
                    title = 'Error'
                    body = "Error while running '{}'.".format(tool)

    return title, body

def dismiss_notification(notification):
    if notification.name == 'task_started':
        task = Task.query.get(notification.data['task_id'])
        if task.name in [
                    'kadi.records.package_files',
                    'kadi.plugins.run_calculation',
                ]:
            task.revoke()

    db.session.delete(notification)
