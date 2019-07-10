from datetime import datetime

from flask import render_template
from flask_login import current_user
from functools import wraps

from .models import Notification
from kadi.ext.db import db
from kadi.lib.flask import url_for
from kadi.modules.records.files import delete_files
from kadi.modules.records.models import File
from kadi.modules.tasks.models import Task
from kadi.modules.tasks.tasks import revoke_task
from kadi.modules.records.tasks import create_archive_task
from kadi.modules.users.models import User

def create_notification(user=None, name=None, data=None):
    user = user if user is not None else current_user
    notification = Notification(
        user=user,
        name=name,
        data=data,
    )
    db.session.add(notification)
    db.session.flush()

    return notification

def notify_task_completion(task_id):
    notification = Notification.query.filter(
        Notification.name == 'task_started',
        Notification.data['task_id'].astext == str(task_id),
    ).first()

    if notification:
        notification.name = 'task_finished'
        db.session.add(notification)
        db.session.flush()

def create_user_notification(notification):
    title = 'Notification'
    body = notification.name

    if notification.name in ['task_started', 'task_finished']:
        task = Task.query.get(notification.data['task_id'])

        if task.name == create_archive_task.name:
            if notification.name == 'task_started':
                title = 'Preparing download'
                body = 'Packaging files... {}%'.format(task.progress)

            elif notification.name == 'task_finished':
                if task.state == 'success':
                    file = File.query.get(task.result['file_id'])
                    if not file:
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
                    body = 'Error while packaging files'

    return title, body

def dismiss_notification(notification):
    if notification.name in ['task_started', 'task_finished']:
        task = Task.query.get(notification.data['task_id'])

        if task.name == create_archive_task.name:
            if notification.name == 'task_started':
                revoke_task(task.id)

            elif (notification.name == 'task_finished' and
                    task.state == 'success'):
                file = File.query.get(task.result['file_id'])
                if file:
                    delete_files([file.id])

    db.session.delete(notification)
    db.session.commit()
