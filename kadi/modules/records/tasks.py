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
def create_archive_task(self, record_id, file_ids, _creator=None, **kwargs):
    with celery.app.app_context():
        task = Task.query.get(self.request.id)
        record = Record.query.get(record_id)
        creator = User.query.get(_creator)

        try:
            file = create_archive(record, file_ids, creator, task=task)
            if file is not None:
                task.result = {'file_id': str(file.id)}
                db.session.commit()
                return str(file.id)
            return None

        except Exception as e:
            current_app.logger.exception(e)

            task.state = 'failure'
            db.session.commit()
            return None

@celery.task(name='kadi.records.merge_chunks', bind=True)
def merge_chunks_task(self, file_id, **kwargs):
    with celery.app.app_context():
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
    with celery.app.app_context():
        files_max_age = current_app.config['FILES_MAX_AGE']

        # Delete expired uploads.
        max_age = files_max_age['uploading']
        too_old = datetime.utcnow() - timedelta(seconds=max_age)

        files = File.query.filter(
            File.state == 'uploading',
            File.last_modified < too_old,
        )
        current_app.logger.info('Deleting {} expired uploads.'
                                .format(files.count()))

        delete_files(files, delete_from_db=True)

        # Delete expired temporary files.
        max_age = files_max_age['temporary']
        too_old = datetime.utcnow() - timedelta(seconds=max_age)

        files = File.query.filter(
            File.state == 'temporary',
            File.last_modified < too_old,
        )

        current_app.logger.info('Deleting {} expired temporary files.'
                                .format(files.count()))

        delete_files(files, delete_from_db=True)

        # Delete inactive files.
        max_age = files_max_age['inactive']
        too_old = datetime.utcnow() - timedelta(seconds=max_age)

        files = File.query.filter(
            File.state == 'inactive',
            File.last_modified < too_old,
        )
        current_app.logger.info('Deleting {} inactive files.'
                                .format(files.count()))

        delete_files(files)

        # Delete files of deleted records.
        max_age = files_max_age['record_deleted']
        too_old = datetime.utcnow() - timedelta(seconds=max_age)

        files = File.query \
            .join(Record.files) \
            .filter(
                Record.state == 'deleted',
                File.state != 'deleted',
                Record.last_modified < too_old,
            )

        current_app.logger.info('Deleting {} files of deleted records.'
                                .format(files.count()))

        for file in files:
            # The user who recently deleted the record will also be used for
            # the file deletion revisions.
            revision = file.record.revisions.filter_by(state='deleted')[-1]
            delete_files(file, revision_user=revision.revision.user)

        # Delete chunks of uploaded files.
        files = File.query.filter(File.state == 'active', File.chunks.any())

        current_app.logger.info('Deleting chunks of {} active files.'
                                .format(files.count()))

        for file in files:
            delete_chunks(file)
