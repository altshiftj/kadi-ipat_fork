from flask import render_template

from kadi.ext.db import db
from kadi.modules.records.models import File
from kadi.modules.tasks.models import Task

def create_user_notification(notification):
    title = 'Notification'
    body = notification.name

    if notification.name in ['task_started', 'task_finished']:
        task = Task.query.get(notification.data['task_id'])

        if task.name == 'kadi.records.create_archive':
            if notification.name == 'task_started':
                title = 'Preparing download'
                body = 'Packaging files... {}%'.format(task.progress)

            elif notification.name == 'task_finished':
                if task.state == 'success':
                    file = File.query.get(task.result['file_id'])

                    if file.state != 'temporary':
                        dismiss_notification(notification)
                        title = 'Download expired'
                        body = 'Dismissing notification...'
                    else:
                        title = 'Download ready'
                        body = render_template(
                            'notifications/snippets/download_ready.html',
                            file=file,
                        )
                else:
                    title = 'Error'
                    body = 'Error packaging files'

    return title, body

def dismiss_notification(notification):
    if notification.name in ['task_started', 'task_finished']:
        task = Task.query.get(notification.data['task_id'])

        if task.name == 'kadi.records.create_archive':
            if notification.name == 'task_started':
                task.revoke()

            elif (notification.name == 'task_finished' and
                    task.state == 'success'):
                file = File.query.get(task.result['file_id'])
                file.delete()

    db.session.delete(notification)
    db.session.commit()
