import os
from contextlib import contextmanager
from datetime import datetime

from flask import current_app, send_file

from .models import Chunk, File
from kadi.ext.db import db
from kadi.lib.revisions.utils import revision_context
from kadi.lib.archives import (
    create_archive,
    get_archive_contents as _get_archive_contents,
)
from kadi.lib.storage.core import create_filepath, create_storage
from kadi.lib.storage.local import LocalStorage


def download_file(name, filename, mimetype, storage_type='local'):
    """Send a file to a client as attachment.

    :param name: The name of the file as sent to the client.
    :param filename: The base name of the file to download. The complete path
        of the file will be generated based on the given type of storage
        provider.
    :param mimetype: The MIME type of the file.
    :param storage_type: (optional) The type of the file's storage.
    :return: The response object or ``None`` if the given storage type is
        invalid.
    """
    if storage_type == 'local':
        filepath = create_filepath(filename)
        return send_file(
            filepath,
            mimetype=mimetype,
            attachment_filename=name,
            as_attachment=True,
        )

    return None


def preview_file(filename, mimetype, storage_type='local'):
    """Send a file to a client.

    :param filename: The base name of the file. The complete path of the file
        will be generated based on the given type of storage provider.
    :param mimetype: The MIME type of the file.
    :param storage_type: (optional) The type of the file's storage.
    :return: The response object or ``None`` if the given storage type is
        invalid.
    """
    if storage_type == 'local':
        filepath = create_filepath(filename)
        return send_file(filepath, mimetype=mimetype)

    return None


@contextmanager
def open_file(filename, mode='rb', storage_type='local'):
    """Context manager to open a file.

    **Example:**

    .. code-block:: python3

        with open_file('test.txt') as file:
            pass

    :param filename: The name of the file. The complete path of the file will
        be generated based on the given type of storage provider.
    :param mode: (optional) The mode to open the file with.
    :param storage_type: (optional) The type of the file's storage.
    """
    filepath = create_filepath(filename, storage_type=storage_type)
    storage = create_storage(storage_type=storage_type)

    file = storage.open(filepath, mode=mode)

    try:
        yield file
    finally:
        storage.close(file)


def save_chunk(*, file, file_object, index, size, checksum=None):
    chunk = Chunk.update_or_create(file=file, index=index, size=size)
    db.session.commit()

    filename = '{}-{}'.format(file.id, index)
    filepath = create_filepath(filename)

    storage = create_storage(max_size=current_app.config['FILE_CHUNKSIZE'])

    try:
        storage.save(filepath, file_object)
        storage.validate_size(filepath, size)

        if checksum is not None:
            storage.verify_checksum(filepath, checksum)

        chunk.state = 'active'

    except Exception:
        chunk.state = 'inactive'
        raise

    finally:
        # Update the file's timestamp so it does not expire.
        file.last_modified = datetime.utcnow()
        db.session.commit()


def merge_chunks(file, task=None):
    filepath = create_filepath(str(file.id))
    storage = create_storage(max_size=current_app.config['MAX_FILESIZE'])

    chunks = file.active_chunks.order_by(Chunk.index.asc())
    total_chunks = chunks.count()

    try:
        for index, chunk in enumerate(chunks):
            chunk_filepath = '{}-{}'.format(filepath, chunk.index)
            storage.save(filepath, chunk_filepath, append=True)

            if task:
                task.update_progress((index + 1) / total_chunks * 100)

        storage.validate_size(filepath, file.size)

        with revision_context(file.creator):
            # Check if a checksum was provided to verify, otherwise set the
            # missing checksum now.
            if file.checksum is not None:
                storage.verify_checksum(filepath, file.checksum)
            else:
                checksum = storage.get_checksum(filepath)
                file.checksum = checksum

            file.magic_mimetype = storage.get_mimetype(filepath)
            if file.mimetype == 'application/octet-stream':
                file.mimetype = file.magic_mimetype

            file.state = 'active'

        db.session.commit()

    except Exception:
        # Roll back so the revision is not created.
        db.session.rollback()

        file.delete()
        db.session.commit()
        raise


def delete_chunks(file):
    filepath = create_filepath(str(file.id))
    storage = create_storage()

    for chunk in file.chunks:
        chunk_filepath = '{}-{}'.format(filepath, chunk.index)
        storage.delete(chunk_filepath)
        db.session.delete(chunk)

    db.session.commit()


def delete_files(files, delete_from_db=False, revision_user=None):
    try:
        iter(files)
    except TypeError:
        files = [files]

    for file in files:
        if not delete_from_db:
            # Only create a revision in case we do a soft deletion.
            with revision_context(revision_user):
                file.delete()
            db.session.commit()

        storage_type = file.storage_type
        filepath = create_filepath(str(file.id), storage_type=storage_type)
        storage = create_storage(storage_type=storage_type)

        storage.delete(filepath)

        if storage_type == 'local':
            delete_chunks(file)
            LocalStorage.remove_empty_parent_dirs(filepath, num_dirs=3)

        if delete_from_db:
            db.session.delete(file)
        else:
            file.state = 'deleted'

        db.session.commit()


def get_preview_type(file):
    preview_mimetypes = current_app.config['PREVIEW_MIMETYPES']
    for preview_type, mimetypes in preview_mimetypes.items():
        if file.magic_mimetype in mimetypes:
            return preview_type

    return None


def get_archive_contents(file):
    if file.storage_type == 'local':
        filepath = create_filepath(str(file.id))
        return _get_archive_contents(filepath, file.magic_mimetype)

    return []


def package_files(record, file_ids, creator, task=None):
    files = record.active_files.filter(
        File.id.in_(file_ids),
        File.storage_type == 'local',
    )
    total_size = files.with_entities(db.func.sum(File.size)).scalar()

    archive = File.create(
        record=record,
        creator=creator,
        name=record.identifier + '.zip',
        size=total_size,
        chunk_count=0,
        state='temporary',
    )
    db.session.commit()

    filepath = create_filepath(str(archive.id))
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    entries = [{
        'path': create_filepath(str(file.id)),
        'name': file.name,
        'size': file.size,
    } for file in files]

    def callback(count, current_size):
        if task:
            if task.is_revoked:
                return False

            task.update_progress(current_size / total_size * 100)
            db.session.commit()

        return True

    if create_archive(filepath, entries, callback):
        return archive

    return None


def _get_total_file_size(files):
    size = files \
        .filter(File.state.in_(['active', 'processing'])) \
        .with_entities(db.func.sum(File.size)) \
        .scalar()

    return size if size is not None else 0


def check_max_record_size(record, additional_size=0):
    max_recordsize = current_app.config['MAX_RECORDSIZE']
    if max_recordsize is not None:
        record_size = _get_total_file_size(record.files)
        if record_size + additional_size > max_recordsize:
            return False

    return True


def check_user_quota(user, additional_size=0):
    max_user_storage = current_app.config['MAX_USER_STORAGE']
    if max_user_storage is not None:
        total_size = _get_total_file_size(user.files)
        if total_size + additional_size > max_user_storage:
            return False

    return True
