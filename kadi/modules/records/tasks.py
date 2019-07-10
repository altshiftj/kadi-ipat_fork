from datetime import datetime, timedelta


from .files import create_archive, delete_files
from .models import File, Record
from kadi.ext.celery import celery
from kadi.ext.db import db
from kadi.modules.tasks.models import Task
from kadi.modules.users.models import User

@celery.task(name='kadi.records.create_archive', bind=True)
def create_archive_task(self, record_id, file_ids, _user=None,
                        _notify_user=False):
    user = User.query.get(_user)
    task = Task.query.get(self.request.id)
    record = Record.query.get(record_id)

    # Pass the task to the function so it can check and update its status.
    file = create_archive(record, file_ids, creator=user, task_id=task.id)

    if file:
        task.result = {'file_id': str(file.id)}
    else:
        task.state = 'failure'

    db.session.add(task)
    db.session.commit()

    return str(file.id) if file else None

@celery.task(name='kadi.records.clean_files')
def clean_files_task(delta=12):
    too_old = datetime.utcnow() - timedelta(hours=delta)

    files = File.query.filter(
        File.state.in_(['uploading', 'inactive', 'temporary']),
        File.last_modified < too_old,
    )
    total_files = files.count()

    delete_files([file.id for file in files])

    return total_files
