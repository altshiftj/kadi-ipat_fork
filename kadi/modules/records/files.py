import os
import pathlib
import tarfile
import zipfile
from datetime import datetime
from mimetypes import guess_type
from uuid import uuid4

from flask import current_app, send_file
from flask_login import current_user
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import ObjectDeletedError

from .models import Chunk, File
from kadi.ext.db import db
from kadi.lib.files import (
    create_local_filename,
    create_local_storage,
    get_archive_entry,
    generate_filename,
    remove_empty_parent_dirs,
)
from kadi.lib.storage import LocalStorage
from kadi.lib.util import find_dict_in_list
from kadi.modules.tasks.models import Task
from kadi.modules.tasks.tasks import task_is_revoked, update_task_progress

def get_or_create_file(file_id=None, record=None, creator=None, name=None,
                       size=None, chunk_count=None,
                       mimetype='application/octet-stream',
                       description='', state=None):
    file = None
    if file_id:
        file = File.query.get(file_id)

    if not file:
        creator = creator or current_user
        file_id = file_id or uuid4()

        file = File(
            id=file_id,
            record=record,
            creator=creator,
            name=name,
            size=size,
            chunk_count=chunk_count,
            mimetype=mimetype,
            description=description,
            state=state,
        )

        # To prevent race conditions for potential parallel chunk uploads.
        try:
            db.session.add(file)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            file = File.query.get(file_id)

    return file

def save_chunk(file, index, fsrc):
    chunk = Chunk.query.filter_by(file=file, index=index).first()
    if not chunk:
        chunk = Chunk(file=file, index=index)
        db.session.add(chunk)
        db.session.commit()

    filename = '{}-{}'.format(str(file.id), str(index))
    filename = create_local_filename(filename)

    storage = create_local_storage(max_size=current_app.config['MAX_CHUNKSIZE'])
    storage.save(filename, fsrc)

    file.last_modified = datetime.utcnow()
    db.session.add(file)
    db.session.commit()

def delete_chunks(file):
    storage = create_local_storage()
    filename = create_local_filename(str(file.id))

    for chunk in file.chunks:
        chunk_filename = '{}-{}'.format(filename, str(chunk.index))
        storage.delete(chunk_filename)
    remove_empty_parent_dirs(filename, num_dirs=3)

    file.chunks.delete()
    db.session.commit()

def save_file(file):
    filename = create_local_filename(str(file.id))
    storage = create_local_storage(max_size=current_app.config['MAX_FILESIZE'])
    chunks = file.chunks.order_by(Chunk.index.asc())

    for chunk in chunks:
        chunk_filename = '{}-{}'.format(filename, str(chunk.index))
        storage.append(filename, chunk_filename)

    storage.validate_size(filename, file.size)

    mimetype = guess_type(file.name)[0]
    if not mimetype:
        mimetype = storage.get_mimetype(filename)
    file.mimetype = mimetype
    file.state = 'active'

    db.session.add(file)
    db.session.commit()

# Should probably be done in a task as it potentially might take a bit.
def delete_files(ids):
    files = File.query.filter(File.id.in_(ids))

    # First, mark all files as inactive.
    files.update({'state': 'inactive'}, synchronize_session=False)
    db.session.commit()

    # Second, delete the actual files and chunks.
    storage = create_local_storage()
    for file in files:
        filename = create_local_filename(str(file.id))
        storage.delete(filename)

        for chunk in file.chunks:
            chunk_filename = '{}-{}'.format(filename, str(chunk.index))
            storage.delete(chunk_filename)
        remove_empty_parent_dirs(filename, num_dirs=3)

    # Third, delete potential chunks from the database.
    Chunk.query \
        .filter(Chunk.file_id.in_(ids)) \
        .delete(synchronize_session=False)
    db.session.commit()

    # Finally, mark all files as actually deleted.
    files.update({'state': 'deleted'}, synchronize_session=False)
    db.session.commit()

def edit_files(record, files_data):
    ids = [file['id'] for file in files_data]
    files = record.active_files.filter(File.id.in_(ids))

    for file in files:
        file_data = find_dict_in_list('id', str(file.id), files_data)
        name = file_data.get('name')
        if name:
            file.name = name
        mimetype = file_data.get('mimetype')
        if mimetype:
            file.mimetype = mimetype
        db.session.add(file)
    db.session.commit()

    return files

def download_file(file, as_attachment=True):
    filename = create_local_filename(str(file.id))

    return send_file(
        filename,
        as_attachment=as_attachment,
        attachment_filename=file.name,
        mimetype=file.mimetype,
    )

def preview_file(file, as_attachment=True):
    filename = create_local_filename(str(file.id))
    storage = create_local_storage()

    mimetype = storage.get_mimetype(filename)
    return send_file(filename, mimetype=mimetype)

def get_preview_type(file):
    filename = create_local_filename(str(file.id))
    storage = create_local_storage()

    mimetype = storage.get_mimetype(filename)
    for preview_type, preview_mimetypes in \
            current_app.config['PREVIEW_MIMETYPES'].items():
        if mimetype in preview_mimetypes:
            return preview_type
    return None

def _get_archive_contents(entries, depth=1):
    results = []
    while entries:
        original_entry = entries.pop(0)
        entry = get_archive_entry(original_entry)

        # Put the entry back and break the recursion.
        if entry.depth < depth:
            entries.insert(0, original_entry)
            break

        result = {
            'name': entry.name,
            'size': entry.size,
            'is_dir': entry.is_dir,
        }

        if entry.is_dir:
            result['files'] = _get_archive_contents(entries, depth=depth + 1)

        results.append(result)

    return results

def get_archive_contents(file):
    filename = create_local_filename(str(file.id))
    storage = create_local_storage()

    mimetype = storage.get_mimetype(filename)
    if mimetype == 'application/zip':
        try:
            with zipfile.ZipFile(filename) as zip_file:
                entries = zip_file.infolist()
        except zipfile.BadZipFile:
            return []
    elif (mimetype == 'application/gzip' or mimetype == 'application/x-tar'
            or mimetype == 'application/x-bzip2'):
        try:
            with tarfile.open(filename) as tar_file:
                entries = tar_file.getmembers()
        except tarfile.TarError:
            return []
    else:
        return []

    entries = _get_archive_contents(entries)
    return entries

def _create_archive(file, entries, total_size, task_id=None):
    archive_name = create_local_filename(str(file.id))
    os.makedirs(os.path.dirname(archive_name), exist_ok=True)

    with zipfile.ZipFile(archive_name, 'w', zipfile.ZIP_DEFLATED) as archive:
        for idx, entry in enumerate(entries):

            if task_id and task_is_revoked(task_id):
                break

            entry_filename = create_local_filename(str(entry.id))
            entry_name = entry.name

            count = 2
            while True:
                try:
                    # Check if a file with that name already exists in the
                    # archive. If yes, try to rename it.
                    archive.getinfo(entry_name)
                    path = pathlib.Path(entry.name)
                    entry_name = '{base} ({count}){ext}'.format(
                        base=path.stem,
                        count=count,
                        ext=path.suffix,
                    )
                    count += 1
                except KeyError:
                    break

            archive.write(entry_filename, entry_name)

            file.last_modified = datetime.utcnow()
            db.session.add(file)
            db.session.commit()

            if task_id:
                update_task_progress(task_id, file.size / total_size * 100)

    if task_id and task_is_revoked(task_id):
        delete_files([file.id])
        return None

# If called from a task, checks its state and updates after each file.
def create_archive(record, file_ids, creator=None, task_id=None):
    if not isinstance(file_ids, list):
        file_ids = [file_ids]

    files = record.active_files.filter(File.id.in_(file_ids))
    total_size = files.with_entities(db.func.sum(File.size)).scalar()

    # If some files were deleted before even getting here.
    if files.count() <= 1:
        return None

    creator = creator if creator is not None else current_user
    file = get_or_create_file(
        record=record,
        creator=creator,
        name=record.identifier + '.zip',
        size=total_size,
        mimetype='application/zip',
        chunk_count=0,
        state='temporary',
    )
    db.session.commit()

    try:
        _create_archive(file, files, total_size, task_id=task_id)
        db.session.commit()
        return file
    except (OSError, ObjectDeletedError):
        delete_files([file.id])
        return None
