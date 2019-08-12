from datetime import datetime, timedelta

from flask import current_app

from .files import create_archive, delete_files, merge_chunks, delete_chunks
from .models import File, Record
from kadi.ext.celery import celery
from kadi.ext.db import db
from kadi.lib.exceptions import (
    KadiChecksumMismatchError,
    KadiFilesizeExceededError,
    KadiFilesizeMismatchError,
)
from kadi.modules.accounts.models import User
from kadi.modules.tasks.models import Task

@celery.task(name='kadi.records.create_archive', bind=True)
def create_archive_task(self, record_id, file_ids, _user=None, **kwargs):
    task = Task.query.get(self.request.id)
    user = User.query.get(_user)
    record = Record.query.get(record_id)

    try:
        file = create_archive(record, file_ids, user, task=task)
        if file is not None:
            task.result = {'file_id': str(file.id)}
    except Exception as e:
        db.session.rollback()
        task.state = 'failure'
        return None

    db.session.commit()

    return str(file.id) if file else None

@celery.task(name='kadi.records.merge_chunks', bind=True)
def merge_chunks_task(self, file_id, **kwargs):
    task = Task.query.get(self.request.id)
    file = File.query.get(file_id)

    try:
        merge_chunks(file, task=task)
        return str(file.id)
    except Exception as e:
        task.result = {
            'file_id': str(file.id),
            'error': 'Internal server error.',
        }

        if isinstance(e, (KadiFilesizeExceededError,
                          KadiFilesizeMismatchError,
                          KadiChecksumMismatchError,)):
            task.result['error'] = str(e)
        else:
            current_app.logger.exception(e)

        task.state = 'failure'
        db.session.commit()

        return None

@celery.task(name='kadi.records.clean_files')
def clean_files_task(**kwargs):
    files_max_age = current_app.config['FILES_MAX_AGE']

    # Delete inactive files.
    too_old = datetime.utcnow() - timedelta(seconds=files_max_age['inactive'])

    files = File.query.filter(
        File.state == 'inactive',
        File.last_modified < too_old,
    )
    current_app.logger.info('Deleting {} inactive files.'
                            .format(files.count()))

    delete_files(files)

    # Delete expired uploads.
    too_old = datetime.utcnow() - timedelta(seconds=files_max_age['uploading'])

    files = File.query.filter(
        File.state == 'uploading',
        File.last_modified < too_old,
    )
    current_app.logger.info('Deleting {} expired uploads.'
                            .format(files.count()))

    delete_files(files)

    # Delete expired temporary files.
    too_old = datetime.utcnow() - timedelta(seconds=files_max_age['temporary'])

    files = File.query.filter(
        File.state == 'temporary',
        File.last_modified < too_old,
    )

    current_app.logger.info('Deleting {} expired temporary files.'
                            .format(files.count()))

    delete_files(files)

    # Delete expired processing files in case something unexpected happened
    # while merging chunks.
    too_old = datetime.utcnow() - timedelta(
        seconds=files_max_age['processing'])

    files = File.query.filter(
        File.state == 'processing',
        File.last_modified < too_old,
    )

    current_app.logger.info('Deleting {} expired processing files.'
                            .format(files.count()))

    delete_files(files)

    # Delete chunks of uploaded files.
    files = File.query.filter(
        File.state == 'active',
        File.chunks.any(),
    )
    current_app.logger.info('Deleting chunks of {} active files.'
                            .format(files.count()))

    for file in files:
        delete_chunks(file)
