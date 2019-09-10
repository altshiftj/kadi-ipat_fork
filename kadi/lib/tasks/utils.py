from uuid import uuid4

from celery import states
from celery.exceptions import NotRegistered
from celery.signals import task_postrun, task_prerun
from flask_login import current_user

from .models import Task
from kadi.ext.celery import celery
from kadi.ext.db import db
from kadi.modules.notifications.models import Notification

@task_prerun.connect
def task_started(task_id=None, **kwargs):
    with celery.app.app_context():
        kwargs = kwargs['kwargs']
        if '_meta' in kwargs and kwargs['_meta']['keep_result']:
            task = Task.query.get(task_id)

            # Check if the task was not revoked.
            if task.state == 'pending':
                task.state = 'running'
                db.session.commit()

@task_postrun.connect
def task_finished(task_id=None, state=None, **kwargs):
    with celery.app.app_context():
        task = Task.query.get(task_id)
        if not task:
            return

        if kwargs['kwargs']['_meta']['notify']:
            notification = Notification.query.filter(
                Notification.name == 'task_started',
                Notification.data['task_id'].astext == str(task_id),
            ).first()

            if notification:
                notification.name = 'task_finished'

        # Only update the state if it was not changed somewhere else.
        if task.state == 'running':
            if state == states.SUCCESS:
                task.state = 'success'
            elif state == states.REVOKED:
                task.state = 'revoked'
            else:
                task.state = 'failure'

        db.session.commit()

def launch_task(name, args=(), kwargs=None, creator=None, keep_result=True,
                notify=False):
    if name not in celery.tasks:
        msg = "Task '{}' is not registered.".format(name)
        raise NotRegistered(msg)

    kwargs = kwargs if kwargs is not None else {}
    if creator is None:
        creator = current_user if current_user.is_authenticated else None

    task = None
    if keep_result:
        arguments = {
            'args': list(args),
            'kwargs': kwargs,
        }

        task = Task.create(creator=creator, name=name, arguments=arguments)
        db.session.commit()

    kwargs['_meta'] = {
        'keep_result': keep_result,
        'notify': notify,
        'creator': creator.id if creator is not None else None,
    }

    try:
        task_id = str(task.id) if task else str(uuid4())
        celery.send_task(name, args=args, kwargs=kwargs, task_id=task_id)
    except:
        db.session.delete(task)
        db.session.commit()

        if keep_result:
            return None
        return False

    if creator is not None and keep_result and notify:
        notification = Notification.create(
            user=creator,
            name='task_started',
            data={'task_id': str(task.id)},
        )
        db.session.commit()

    if keep_result:
        return task
    return True
