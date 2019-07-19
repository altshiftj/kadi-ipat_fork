from datetime import datetime, timedelta

from flask import current_app

from .files import create_archive, delete_files, merge_chunks, delete_chunks
from .models import File, Record
from kadi.ext.celery import celery
from kadi.ext.db import db
from kadi.lib.exceptions import (
    KadiFilesizeExceededError,
    KadiFilesizeMismatchError,
    KadiChecksumMismatchError,
)
from kadi.modules.tasks.models import Task
from kadi.modules.users.models import User

@celery.task(name='kadi.records.create_archive', bind=True,
             soft_time_limit=12 * 60 * 60)
def create_archive_task(self, record_id, file_ids, _user=None, **kwargs):
    task = Task.query.get(self.request.id)
    user = User.query.get(_user)
    record = Record.query.get(record_id)

    try:
        # Pass the task to the function so it can update its progress.
        file = create_archive(record, file_ids, creator=user, task=task)
        task.result = {'file_id': str(file.id)}
    except Exception as e:
        db.session.rollback()
        task.state = 'failure'
        return None

    db.session.add(task)
    db.session.commit()

    return str(file.id) if file else None

@celery.task(name='kadi.records.merge_chunks', bind=True,
             soft_time_limit=12 * 60 * 60)
def merge_chunks_task(self, file_id, _user=None, **kwargs):
    task = Task.query.get(self.request.id)
    file = File.query.get(file_id)

    try:
        merge_chunks(file, task=task)
        return str(file.id)
    except Exception as e:
        if isinstance(e, (KadiFilesizeExceededError,
                          KadiFilesizeMismatchError,
                          KadiChecksumMismatchError,)):
            task.result = {
                'file_id': str(file.id),
                'error': str(e),
            }

        task.state = 'failure'

        db.session.add(task)
        db.session.commit()
        return None

@celery.task(name='kadi.records.clean_files')
def clean_files_task(**kwargs):
    files_max_age = current_app.config['FILES_MAX_AGE']

    # Delete inactive files.
    too_old = datetime.utcnow() - timedelta(minutes=files_max_age['inactive'])

    files = File.query.filter(
        File.state == 'inactive',
        File.last_modified < too_old,
    )
    current_app.logger.info('Deleting {} inactive files.'.format(files.count()))

    delete_files(files)

    # Delete expired uploads.
    too_old = datetime.utcnow() - timedelta(minutes=files_max_age['uploading'])

    files = File.query.filter(
        File.state == 'uploading',
        File.last_modified < too_old,
    )
    current_app.logger.info(
        'Deleting {} expired uploads.'.format(files.count()))

    delete_files(files)

    # Delete expired temporary files.
    too_old = datetime.utcnow() - timedelta(minutes=files_max_age['temporary'])

    files = File.query.filter(
        File.state == 'temporary',
        File.last_modified < too_old,
    )

    current_app.logger.info(
        'Deleting {} expired temporary files.'.format(files.count()))

    delete_files(files)

    # Delete chunks of uploaded files.
    files = File.query.filter(
        File.state == 'active',
        File.chunks.any(),
    )
    current_app.logger.info(
        'Deleting chunks of {} active files.'.format(files.count()))

    for file in files:
        delete_chunks(file)
