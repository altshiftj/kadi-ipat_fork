from uuid import uuid4

from celery import states
from celery.exceptions import NotRegistered
from celery.signals import task_postrun, task_prerun
from flask_login import current_user

from .models import Task
from kadi.ext.celery import celery
from kadi.ext.db import db

@task_prerun.connect
def task_started(task_id=None, **kwargs):
    task = Task.query.get(task_id)
    # Only tasks that were started with 'launch_user_task' exist in the
    # database.
    if task and task.state == 'pending':
        task.state = 'running'
        db.session.add(task)
        db.session.commit()

@task_postrun.connect
def task_finished(task_id=None, state=None, **kwargs):
    task = Task.query.get(task_id)
    if not task:
        return

    if kwargs['kwargs']['_notify_user']:
        from kadi.modules.notifications import notifications
        notifications.notify_task_completion(task_id)

    # Only update the state if the task state was not changed somewhere else.
    if task.state == 'running':
        if state == states.SUCCESS:
            task.state = 'success'
        elif state == states.REVOKED:
            task.state = 'revoked'
        else:
            task.state = 'failure'

        db.session.add(task)
    db.session.commit()

def create_task(creator=None, name=None, description='', state='pending'):
    creator = creator if creator is not None else current_user
    task = Task(
        creator=creator,
        name=name,
        description=description,
        state=state,
    )
    db.session.add(task)
    db.session.flush()

    return task

def _check_task_name(name):
    if name not in celery.tasks:
        raise NotRegistered("Task '{}' is not registered".format(name))

def launch_user_task(name, args=(), kwargs={}, creator=None, description='',
                     notify_user=False):
    _check_task_name(name)

    creator = creator if creator is not None else current_user
    task = create_task(
        creator=creator,
        name=name,
        description=description,
    )
    db.session.commit()

    kwargs['_user'] = creator.id
    # This needs to be passed along with the task so the notification can be
    # updated in the 'task_postrun' handler if needed.
    kwargs['_notify_user'] = notify_user

    try:
        celery.send_task(name, args=args, kwargs=kwargs, task_id=str(task.id))
    except:
        db.session.delete(task)
        db.session.commit()
        return None

    if notify_user:
        from kadi.modules.notifications import notifications
        notification = notifications.create_notification(
            user=creator,
            name='task_started',
            data={'task_id': str(task.id)},
        )
    db.session.commit()

    return task

def launch_task(name, args=(), kwargs={}):
    _check_task_name(name)

    try:
        celery.send_task(name, args=args, kwargs=kwargs)
    except:
        return False

    return True

def revoke_task(task_id):
    task = Task.query.get(task_id)
    if task.state in ['pending', 'running']:
        task.state = 'revoked'
        db.session.add(task)
        db.session.commit()

def task_is_revoked(task_id):
    task = Task.query.get(task_id)
    # Refresh the object to make sure the task process gets up to date values.
    db.session.refresh(task)
    if task.state == 'revoked':
        return True
    return False

def update_task_progress(task_id, percent):
    task = Task.query.get(task_id)
    task.progress = int(percent)
    db.session.add(task)
    db.session.commit()
