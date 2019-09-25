import os
from contextlib import contextmanager

from flask import current_app, send_file

from .storage import LocalStorage


def create_filepath(filename, storage_type='local'):
    if storage_type == 'local':
        filepath = LocalStorage.filepath_from_name(
            filename,
            dir_len=2,
            num_dirs=3,
        )
        return os.path.join(current_app.config['STORAGE_PATH'], filepath)
    return filename


def create_storage(storage_type='local', **kwargs):
    if storage_type == 'local':
        return LocalStorage(
            storage_path=current_app.config['STORAGE_PATH'],
            **kwargs,
        )
    return None


def download_file(name, filename, mimetype, storage_type='local'):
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
    if storage_type == 'local':
        filepath = create_filepath(filename)
        return send_file(filepath, mimetype=mimetype)
    return None


@contextmanager
def open_file(filename, mode='rb', storage_type='local'):
    filepath = create_filepath(filename, storage_type=storage_type)

    storage = create_storage(storage_type=storage_type)
    file_object = storage.open(filepath, mode=mode)

    try:
        yield file_object
    finally:
        storage.close(file_object)
