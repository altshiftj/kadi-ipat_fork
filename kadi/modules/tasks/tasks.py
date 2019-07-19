from uuid import uuid4

from celery import states
from celery.exceptions import NotRegistered
from celery.signals import task_postrun, task_prerun

from .models import Task
from kadi.ext.celery import celery
from kadi.ext.db import db
from kadi.modules.notifications.models import Notification

@task_prerun.connect
def task_started(task_id=None, **kwargs):
    task = Task.query.get(task_id)

    # Only tasks that keep results exist in the database.
    if task and task.state == 'pending':
        task.state = 'running'
        db.session.add(task)
        db.session.commit()

@task_postrun.connect
def task_finished(task_id=None, state=None, **kwargs):
    task = Task.query.get(task_id)
    if not task:
        return

    if kwargs['kwargs'].get('_notify'):
        notification = Notification.query.filter(
            Notification.name == 'task_started',
            Notification.data['task_id'].astext == str(task_id),
        ).first()

        if notification:
            notification.name = 'task_finished'
            db.session.add(notification)

    # Only update the state if it was not changed somewhere else.
    if task.state == 'running':
        if state == states.SUCCESS:
            task.state = 'success'
        elif state == states.REVOKED:
            task.state = 'revoked'
        else:
            task.state = 'failure'

        db.session.add(task)
    db.session.commit()

def launch_task(name, args=(), kwargs={}, keep_result=False, creator=None,
                notify=False):
    if name not in celery.tasks:
        msg = "Task '{}' is not registered.".format(name)
        raise NotRegistered(msg)

    task = None
    if keep_result:
        task = Task.create(creator=creator, name=name)
        db.session.commit()

        if creator:
            kwargs['_user'] = creator.id
            if notify:
                kwargs['_notify'] = notify

    task_id = str(task.id) if task else str(uuid4())
    try:
        celery.send_task(name, args=args, kwargs=kwargs, task_id=task_id)
    except:
        db.session.delete(task)
        db.session.commit()

        if keep_result:
            return None
        return False

    if keep_result and creator and notify:
        notification = Notification.create(
            user=creator,
            name='task_started',
            data={'task_id': str(task.id)},
        )
        db.session.commit()

    if keep_result:
        return task
    return True
