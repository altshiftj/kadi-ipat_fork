import os
import pathlib
import tarfile
import zipfile
from datetime import datetime
from mimetypes import guess_type

from flask import current_app, send_file
from flask_login import current_user

from .models import Chunk, File
from kadi.ext.db import db
from kadi.lib.files import (
    create_local_filename,
    create_local_storage,
    get_archive_entry_data,
    remove_empty_parent_dirs,
)

def save_chunk(file, fsrc, index=None, size=None, checksum=None):
    try:
        chunk = Chunk.update_or_create(file=file, index=index, size=size)

        filename = '{}-{}'.format(str(file.id), str(index))
        filename = create_local_filename(filename)

        storage = create_local_storage(
            max_size=current_app.config['MAX_CHUNKSIZE'])

        storage.save(filename, fsrc)
        storage.validate_size(filename, size)
        if checksum is not None:
            storage.verify_checksum(filename, checksum)

        # Mark file as modified so it does not expire.
        file.last_modified = datetime.utcnow()
        db.session.add(file)

        chunk.state = 'active'
    except Exception:
        chunk.state = 'inactive'
        raise
    finally:
        db.session.add(chunk)
        db.session.commit()

def merge_chunks(file, task=None):
    try:
        filename = create_local_filename(str(file.id))
        storage = create_local_storage(
            max_size=current_app.config['MAX_FILESIZE'])

        chunks = file.active_chunks.order_by(Chunk.index.asc())
        total_chunks = chunks.count()

        for index, chunk in enumerate(chunks):
            chunk_filename = '{}-{}'.format(filename, str(chunk.index))
            storage.append(filename, chunk_filename)

            if task:
                task.update_progress((index + 1) / total_chunks * 100)
                db.session.commit()

        storage.validate_size(filename, file.size)

        if file.checksum is not None:
            storage.verify_checksum(filename, file.checksum)
        checksum = storage.get_checksum(filename)
        file.checksum = checksum

        if file.mimetype == 'application/octet-stream':
            mimetype = guess_type(file.name)[0]
            if not mimetype:
                mimetype = storage.get_mimetype(filename)
            file.mimetype = mimetype

        file.state = 'active'
    except Exception:
        file.state = 'inactive'
        raise
    finally:
        db.session.add(file)
        db.session.commit()

def delete_chunks(file):
    filename = create_local_filename(str(file.id))
    storage = create_local_storage()

    for chunk in file.chunks:
        chunk_filename = '{}-{}'.format(filename, str(chunk.index))
        storage.delete(chunk_filename)
        db.session.delete(chunk)
    db.session.commit()

def delete_files(files):
    try:
        iter(files)
    except TypeError:
        files = [files]

    storage = create_local_storage()

    for file in files:
        file.state = 'inactive'
        db.session.add(file)
        db.session.commit()

        filename = create_local_filename(str(file.id))
        storage.delete(filename)
        delete_chunks(file)
        remove_empty_parent_dirs(filename, num_dirs=3)

        file.state = 'deleted'
        db.session.add(file)
        db.session.commit()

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
        entry = entries.pop(0)
        data = get_archive_entry_data(entry)

        # Put the entry back and break the recursion.
        if data.depth < depth:
            entries.insert(0, entry)
            break

        result = {
            'name': data.name,
            'size': data.size,
            'is_dir': data.is_dir,
        }

        if data.is_dir:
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

def create_archive(record, file_ids, creator=None, task=None):
    files = record.active_files.filter(File.id.in_(file_ids))
    total_size = files.with_entities(db.func.sum(File.size)).scalar()

    creator = creator if creator is not None else current_user
    file = File.create(
        record=record,
        creator=creator,
        name=record.identifier + '.zip',
        size=total_size,
        mimetype='application/zip',
        chunk_count=0,
        state='temporary',
    )
    db.session.commit()

    filename = create_local_filename(str(file.id))
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    current_size = 0
    with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as archive:
        for entry in files:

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

            # Mark file as modified so it does not expire.
            file.last_modified = datetime.utcnow()
            db.session.add(file)
            db.session.commit()

            if task:
                current_size += entry.size
                task.update_progress(current_size / total_size * 100)
                db.session.commit()

            if task and task.is_revoked:
                return None

    return file
