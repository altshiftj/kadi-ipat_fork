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
import os
from contextlib import contextmanager

import chardet
from flask import current_app
from flask import send_file

from .models import Chunk
from .models import File
from kadi.ext.db import db
from kadi.lib.archives import create_archive
from kadi.lib.archives import get_archive_contents as _get_archive_contents
from kadi.lib.revisions.core import create_revision
from kadi.lib.storage.core import create_filepath
from kadi.lib.storage.core import create_storage
from kadi.lib.storage.local import LocalStorage
from kadi.lib.utils import is_iterable
from kadi.lib.utils import utcnow


@contextmanager
def open_file(file, mode="rb", encoding=None):
    """Context manager that yields an open file.

    Note that files should generally be treated as read-only, as changing them directly
    will not be reflected in the database.

    **Example:**

    .. code-block:: python3

        with open_file(file) as file_object:
            pass

    :param file: The :class:`.File` to open.
    :param mode: (optional) The mode to open the file with.
    """
    storage_type = file.storage_type

    filepath = create_filepath(str(file.id), storage_type=storage_type)
    storage = create_storage(storage_type=storage_type)

    file_object = storage.open(filepath, mode=mode, encoding=encoding)

    try:
        yield file_object
    finally:
        storage.close(file_object)


def download_file(file):
    """Send a file to a client as attachment for download.

    :param file: The :class:`.File` to download.
    :return: The response object or ``None`` if the given file has an incompatible
        storage type.
    """
    storage_type = file.storage_type
    filepath = create_filepath(str(file.id), storage_type=storage_type)

    if storage_type == "local":
        return send_file(
            filepath,
            mimetype=file.mimetype,
            attachment_filename=file.name,
            as_attachment=True,
        )

    return None


def preview_file(file):
    """Send a file to a client.

    Mostly useful to directly preview files using the browser. Note that this can
    potentially pose a security risk, so this should only be used for files that are
    safe for displaying. Uses the content-based MIME type of the file to set the content
    type of the response (see :attr:`.File.magic_mimetype`).

    :param file: The :class:`.File` to send to the client.
    :return: The response object or ``None`` if the given file has an incompatible
        storage type.
    """
    storage_type = file.storage_type
    filepath = create_filepath(str(file.id), storage_type=storage_type)

    if storage_type == "local":
        return send_file(filepath, mimetype=file.magic_mimetype)

    return None


def delete_file(file):
    """Delete an existing file.

    This will mark the file for deletion, i.e. the files's state will be set to
    ``"inactive"``.

    :param file: The file to delete.
    """
    file.state = "inactive"
    create_revision(file)


def get_preview_type(file, use_fallback=True):
    """Get the preview type of a file.

    Compares the MIME types specified in ``PREVIEW_MIMETYPES`` in the application's
    configuration with the content-based MIME type of the file to get the corresponding
    preview type if one exists (see :attr:`.File.magic_mimetype`).

    :param file: The :class:`.File` to get the preview type of.
    :param use_fallback: (optional) Flag indicating wether the file should be checked
        for textual data as fallback by trying to detect it's encoding.
    :return: The preview type or ``None`` if no preview type exists. In case the file
        was detected to have textual content, the preview type will also include the
        encoding in the form of ``"text;<encoding>"``.
    """
    preview_mimetypes = current_app.config["PREVIEW_MIMETYPES"]

    for preview_type, mimetypes in preview_mimetypes.items():
        if file.magic_mimetype in mimetypes:
            return preview_type

    if use_fallback:
        with open_file(file, mode="rb") as f:
            # Chardet can be pretty slow, so we try to limit the bytes read.
            encoding = chardet.detect(f.read(16384))["encoding"]

        if encoding is not None:
            try:
                # If an encoding was found, we try to actually read something from the
                # file using that encoding.
                with open_file(file, mode="r", encoding=encoding) as f:
                    f.read(1)
                    return "text;" + encoding
            except UnicodeDecodeError:
                pass

    return None


def get_archive_contents(file):
    """Get information about the contents contained in an archive.

    Uses :func:`kadi.lib.archives.get_archive_contents`. Also uses the content-based
    MIME type of the file to specify the type of archive (see
    :attr:`.File.magic_mimetype`).

    :param file: The :class:`.File` to get the preview type of.
    :return: The list of archive contents or ``None`` if the given file has an
        incompatible storage type.
    """
    if file.storage_type == "local":
        filepath = create_filepath(str(file.id))
        return _get_archive_contents(filepath, file.magic_mimetype)

    return None


def get_text_contents(file, length=16384, encoding=None):
    """Get the text contents of a file if possible.

    :param file: The :class:`.File` to get the preview type of.
    :param length: (optional) The number of characters to use for detecting the encoding
        and for the result.
    :param encoding: (optional) The encoding of the file. Defaults to ``"utf-8"``.
    :return: The truncated text contents or ``None`` if the file did not contain text or
        the encoding was not valid.
    """
    if file.storage_type == "local":
        try:
            with open_file(file, mode="r", encoding=encoding) as f:
                text = f.read(length)
                return text + " ..." if len(text) == length else text
        except UnicodeDecodeError:
            pass

    return None


def _get_total_file_size(files):
    size = (
        files.filter(File.state.in_(["active", "processing"]))
        .with_entities(db.func.sum(File.size))
        .scalar()
    )

    return size if size is not None else 0


def check_max_record_size(record, additional_size=0):
    """Check if the total file size of a record is exceeded.

    Uses ``MAX_RECORDSIZE`` configured in the application's configuration as maximum
    size.

    :param record: The record to check.
    :param additional_size: (optional) Additional size to add to the current size.
    :return: ``True`` if the size is exceeded, ``False`` otherwise.
    """
    max_recordsize = current_app.config["MAX_RECORDSIZE"]
    if max_recordsize is not None:
        record_size = _get_total_file_size(record.files)

        if record_size + additional_size > max_recordsize:
            return False

    return True


def check_user_quota(user, additional_size=0):
    """Check if the total file size a user can create is exceeded.

    Uses ``MAX_USER_STORAGE`` configured in the application's configuration as maximum
    size.

    :param user: The user to check.
    :param additional_size: (optional) Additional size to add to the current size.
    :return: ``True`` if the size is exceeded, ``False`` otherwise.
    """
    max_user_storage = current_app.config["MAX_USER_STORAGE"]
    if max_user_storage is not None:
        total_size = _get_total_file_size(user.files)

        if total_size + additional_size > max_user_storage:
            return False

    return True


def save_chunk(*, file, file_object, index, size, checksum=None):
    """Save an uploaded chunk of a local file.

    Each chunk uses the UUID of the given file (see :attr:`.File.id`) combined with its
    index as base name in the form of ``"<uuid>-<index>"``. The complete path of the
    file will then be generated by prepending ``"STORAGE_PATH"`` as configured in the
    application's configuration.

    :param file: The :class:`.File` the chunk belongs to.
    :param file_object: The actual file object.
    :param index: The index of the chunk.
    :param size: The size of the chunk in bytes.
    :param checksum: (optional) The MD5 checksum of the chunk. If given, will used to
        verify the checksum after saving the chunk.
    :raises KadiFilesizeExceededError: If the chunk exceeds the chunk size configured in
        ``FILE_CHUNKSIZE`` in the application's configuration.
    :raises KadiFilesizeMismatchError: If the file size does not match the provided
        size.
    :raises KadiChecksumMismatchError: If the calculated checksum does not match the
        provided one.
    """
    chunk = Chunk.update_or_create(file=file, index=index, size=size)
    db.session.commit()

    filename = "{}-{}".format(file.id, index)
    filepath = create_filepath(filename)

    storage = create_storage(max_size=current_app.config["FILE_CHUNKSIZE"])

    try:
        storage.save(filepath, file_object)
        storage.validate_size(filepath, size)

        if checksum is not None:
            storage.verify_checksum(filepath, checksum)

        chunk.state = "active"

    except Exception:
        chunk.state = "inactive"
        raise

    finally:
        # Update the file's timestamp so it does not expire.
        file.last_modified = utcnow()
        db.session.commit()


def merge_chunks(file, task=None):
    """Merge the uploaded chunks of a local file.

    :param file: The :class:`.File` the chunks belong to.
    :param task: (optional) A :class:`.Task` object that can be provided if this
        function is executed in a task. In that case, the progress of the given task
        will be updated.
    :raises KadiFilesizeExceededError: If the chunk exceeds the file size configured in
        ``MAX_FILESIZE`` in the application's configuration.
    :raises KadiFilesizeMismatchError: If the actual file size does not match the size
        of the file object.
    :raises KadiChecksumMismatchError: If the actual checksum does not match the
        checksum of the file object.
    """
    filepath = create_filepath(str(file.id))
    storage = create_storage(max_size=current_app.config["MAX_FILESIZE"])

    chunks = file.active_chunks.order_by(Chunk.index.asc())
    total_chunks = chunks.count()

    try:
        for index, chunk in enumerate(chunks):
            chunk_filepath = "{}-{}".format(filepath, chunk.index)
            storage.save(filepath, chunk_filepath, append=True)

            if task:
                task.update_progress((index + 1) / total_chunks * 100)
                db.session.commit()

        storage.validate_size(filepath, file.size)

        # Check if a checksum was provided to verify, otherwise set the missing checksum
        # now.
        if file.checksum is not None:
            storage.verify_checksum(filepath, file.checksum)
        else:
            checksum = storage.get_checksum(filepath)
            file.checksum = checksum

        file.magic_mimetype = storage.get_mimetype(filepath)
        if file.mimetype == "application/octet-stream":
            file.mimetype = file.magic_mimetype

        file.state = "active"

        create_revision(file, user=file.creator)
        db.session.commit()

    except Exception:
        db.session.rollback()

        file.state = "inactive"
        db.session.commit()
        raise


def remove_files(files, delete_from_db=True):
    """Remove multiple files from storage.

    In case of local files this function will also delete all of their chunks.

    :param files: A single :class:`.File` or an iterable of files.
    :param delete_from_db: (optional) A flag indicating wether the file should be
        deleted from the database as well, instead of just doing a soft deletion (i.e.
        setting the file's state to ``"deleted"``).
    """
    if not is_iterable(files):
        files = [files]

    for file in files:
        file.state = "inactive"
        db.session.commit()

        storage_type = file.storage_type
        filepath = create_filepath(str(file.id), storage_type=storage_type)
        storage = create_storage(storage_type=storage_type)

        storage.delete(filepath)

        if storage_type == "local":
            delete_chunks(file)
            LocalStorage.remove_empty_parent_dirs(filepath, num_dirs=3)

        if delete_from_db:
            file.revisions.delete(synchronize_session="fetch")
            db.session.delete(file)
        else:
            file.state = "deleted"

        db.session.commit()


def delete_chunks(file):
    """Delete all chunks of a local file.

    The chunks will be deleted from both the database and local storage.

    :param file: The :class:`.File` the chunks belong to.
    """
    filepath = create_filepath(str(file.id))
    storage = create_storage()

    for chunk in file.chunks:
        chunk_filepath = "{}-{}".format(filepath, chunk.index)
        storage.delete(chunk_filepath)
        db.session.delete(chunk)

    db.session.commit()


def package_files(record, file_ids, creator, task=None):
    """Package multiple local files together in a ZIP archive.

    Uses :func:`kadi.lib.archives.create_archive`.

    :param record: The record the files belong to.
    :param file_ids: A list of file IDs to package.
    :param creator: The user that will be set as the creator of the archive.
    :param task: (optional) A :class:`.Task` object that can be provided if this
        function is executed in a task. In that case, the progress of the given task
        will be updated.
    """
    files = record.active_files.filter(
        File.id.in_(file_ids), File.storage_type == "local"
    )
    total_size = files.with_entities(db.func.sum(File.size)).scalar()

    archive = File.create(
        record=record,
        creator=creator,
        name=record.identifier + ".zip",
        size=total_size,
        chunk_count=0,
        state="temporary",
    )
    db.session.commit()

    filepath = create_filepath(str(archive.id))
    os.makedirs(os.path.dirname(filepath), exist_ok=True)

    entries = [
        {"path": create_filepath(str(file.id)), "name": file.name, "size": file.size}
        for file in files
    ]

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
