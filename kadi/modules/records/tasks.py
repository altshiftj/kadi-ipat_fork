# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


from datetime import timedelta

from flask import current_app

from kadi.ext.celery import celery
from kadi.ext.db import db
from kadi.lib.exceptions import (
    KadiChecksumMismatchError,
    KadiFilesizeExceededError,
    KadiFilesizeMismatchError,
)
from kadi.lib.tasks.core import launch_task
from kadi.lib.tasks.models import Task
from kadi.lib.utils import utcnow
from kadi.modules.accounts.models import User

from .core import purge_record
from .files import delete_chunks, merge_chunks, package_files, remove_files
from .models import File, Record


@celery.task(name='kadi.records.package_files', bind=True)
def _package_files_task(self, record_id, file_ids, **kwargs):
    task = Task.query.get(self.request.id)

    if task.is_revoked:
        return None

    record = Record.query.get(record_id)
    user = User.query.get(kwargs['_meta']['user'])

    try:
        file = package_files(record, file_ids, user, task=task)

        if file is not None and not task.is_revoked:
            task.result = {'file_id': str(file.id)}
            db.session.commit()
            return str(file.id)

        return None

    except Exception as e:
        current_app.logger.exception(e)

        task.state = 'failure'
        db.session.commit()
        return None


def start_package_files_task(record, file_ids, user):
    """Package multiple local files together in a background task.

    Uses :func:`kadi.modules.records.files.package_files`.

    The created task will be kept in the database and the user that started the
    task will get notified about its current status as well.

    :param record: The record the files belong to.
    :param file_ids: A list of file IDs to package.
    :param user: The user that started the task.
    :return: The new task object if the task was started successfully, ``None``
        otherwise.
    """
    return launch_task(
        'kadi.records.package_files',
        args=(record.id, file_ids),
        user=user,
        keep=True,
        notify=True,
    )


@celery.task(name='kadi.records.merge_chunks', bind=True)
def _merge_chunks_task(self, file_id, **kwargs):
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
                          KadiChecksumMismatchError)):
            task.result['error'] = str(e)
        else:
            current_app.logger.exception(e)

        task.state = 'failure'
        db.session.commit()
        return None


def start_merge_chunks_task(file, user):
    """Merge the uploaded chunks of a local file in a background task.

    Uses :func:`kadi.modules.records.files.merge_chunks`.

    The created task will be kept in the database.

    :param file: The file that the chunks belong to.
    :param user: The user that started the task.
    :return: The new task object if the task was started successfully, ``None``
        otherwise.
    """
    return launch_task(
        'kadi.records.merge_chunks',
        args=(str(file.id),),
        user=user,
        keep=True,
    )


@celery.task(name='kadi.records.purge_record', bind=True)
def _purge_record_task(self, record_id, **kwargs):
    record = Record.query.get(record_id)
    purge_record(record)

    db.session.commit()


def start_purge_record_task(record):
    """Merge the uploaded chunks of a local file in a background task.

    Uses :func:`kadi.modules.records.core.purge_record`.

    :param record: The record to purge.
    """
    return launch_task('kadi.records.purge_record', args=(record.id,))


@celery.task(name='kadi.records.clean_files')
def _clean_files_task(**kwargs):
    files_max_age = current_app.config['FILES_MAX_AGE']

    # Delete expired uploads.
    too_old = utcnow() - timedelta(seconds=files_max_age['uploading'])
    files = File.query.filter(
        File.state == 'uploading',
        File.last_modified < too_old,
        File.storage_type == 'local',
    )

    current_app.logger.info('Deleting {} expired upload(s).'
                            .format(files.count()))

    remove_files(files)

    # Delete expired temporary files.
    too_old = utcnow() - timedelta(seconds=files_max_age['temporary'])
    files = File.query.filter(
        File.state == 'temporary',
        File.last_modified < too_old,
    )

    current_app.logger.info('Deleting {} expired temporary file(s).'
                            .format(files.count()))

    remove_files(files)

    # Delete inactive files.
    too_old = utcnow() - timedelta(seconds=files_max_age['inactive'])
    files = File.query.filter(
        File.state == 'inactive',
        File.last_modified < too_old,
    )

    current_app.logger.info('Deleting {} inactive file(s).'
                            .format(files.count()))

    remove_files(files, delete_from_db=False)

    # Delete chunks of uploaded files.
    files = File.query.filter(
        File.state == 'active',
        File.storage_type == 'local',
        File.chunks.any(),
    )

    current_app.logger.info('Deleting chunks of {} active file(s).'
                            .format(files.count()))

    for file in files:
        delete_chunks(file)
