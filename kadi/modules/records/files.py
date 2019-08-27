import os
from datetime import datetime
from mimetypes import guess_type

from flask import current_app, send_file

from .models import Chunk, File
from kadi.ext.db import db
from kadi.lib.db.revisions import revision_context
from kadi.lib.storage.archives import (
    create_archive as _create_archive,
    get_archive_contents as _get_archive_contents,
)
from kadi.lib.storage.files import (
    create_local_filepath,
    create_local_storage,
)

def save_chunk(file, fsrc, index=None, size=None, checksum=None):
    chunk = None
    try:
        chunk = Chunk.update_or_create(file=file, index=index, size=size)
        db.session.commit()

        filename = '{}-{}'.format(str(file.id), str(index))
        filepath = create_local_filepath(filename)

        storage = create_local_storage(
            max_size=current_app.config['MAX_CHUNKSIZE'])

        storage.save(filepath, fsrc)
        storage.validate_size(filepath, size)
        if checksum is not None:
            storage.verify_checksum(filepath, checksum)

        # Update the files timestamp so it does not expire.
        file.last_modified = datetime.utcnow()
        chunk.state = 'active'

    except Exception:
        if chunk:
            chunk.state = 'inactive'
        raise

    finally:
        db.session.commit()

def merge_chunks(file, task=None):
    try:
        with revision_context(file.creator):
            filepath = create_local_filepath(str(file.id))
            storage = create_local_storage(
                max_size=current_app.config['MAX_FILESIZE'])

            chunks = file.active_chunks.order_by(Chunk.index.asc())
            total_chunks = chunks.count()

            for index, chunk in enumerate(chunks):
                chunk_filename = '{}-{}'.format(filepath, str(chunk.index))
                storage.append(filepath, chunk_filename)

                if task:
                    task.update_progress((index + 1) / total_chunks * 100)
                    db.session.commit()

            storage.validate_size(filepath, file.size)

            checksum = storage.get_checksum(filepath)
            if file.checksum is not None:
                storage.verify_checksum(
                    filepath,
                    file.checksum,
                    expected=checksum,
                )
            else:
                file.checksum = checksum

            if file.mimetype == 'application/octet-stream':
                mimetype = guess_type(file.name)[0]
                if not mimetype:
                    mimetype = storage.get_mimetype(filepath)
                file.mimetype = mimetype

            file.state = 'active'

    except Exception:
        file.delete()
        raise

    finally:
        db.session.commit()

def delete_chunks(file):
    filepath = create_local_filepath(str(file.id))
    storage = create_local_storage()

    for chunk in file.chunks:
        chunk_filename = '{}-{}'.format(filepath, str(chunk.index))
        storage.delete(chunk_filename)
        db.session.delete(chunk)
    db.session.commit()

def delete_files(files, delete_from_db=False, revision_user=None):
    try:
        iter(files)
    except TypeError:
        files = [files]

    storage = create_local_storage()

    for file in files:
        if revision_user:
            with revision_context(revision_user):
                file.delete()
        else:
            file.delete()
        db.session.commit()

        filepath = create_local_filepath(str(file.id))
        storage.delete(filepath)
        delete_chunks(file)
        storage.remove_empty_parent_dirs(filepath, num_dirs=3)

        if delete_from_db:
            db.session.delete(file)
        else:
            file.state = 'deleted'

        db.session.commit()

def download_file(file, as_attachment=True):
    filepath = create_local_filepath(str(file.id))

    return send_file(
        filepath,
        as_attachment=as_attachment,
        attachment_filename=file.name,
        mimetype=file.mimetype,
    )

def preview_file(file):
    filepath = create_local_filepath(str(file.id))
    storage = create_local_storage()
    mimetype = storage.get_mimetype(filepath)

    return send_file(filepath, mimetype=mimetype)

def get_preview_type(file):
    filepath = create_local_filepath(str(file.id))
    storage = create_local_storage()

    mimetype = storage.get_mimetype(filepath)
    for preview_type, preview_mimetypes in \
            current_app.config['PREVIEW_MIMETYPES'].items():
        if mimetype in preview_mimetypes:
            return preview_type
    return None

def get_archive_contents(file):
    filepath = create_local_filepath(str(file.id))
    storage = create_local_storage()

    mimetype = storage.get_mimetype(filepath)
    return _get_archive_contents(filepath, mimetype)

def create_archive(record, file_ids, creator, task=None):
    files = record.active_files.filter(File.id.in_(file_ids))
    total_size = files.with_entities(db.func.sum(File.size)).scalar()

    archive = File.create(
        record=record,
        creator=creator,
        name=record.identifier + '.zip',
        size=0,
        mimetype='application/zip',
        chunk_count=0,
        state='temporary',
    )
    db.session.commit()

    filepath = create_local_filepath(str(archive.id))
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    entries = [{
        'path': create_local_filepath(str(file.id)),
        'name': file.name,
        'size': file.size,
    } for file in files]

    def callback(current_size):
        if task:
            if task.is_revoked:
                return False
            task.update_progress(current_size / total_size * 100)

        archive.size = current_size
        db.session.commit()
        return True

    if _create_archive(filepath, entries, callback):
        return archive

    return None
