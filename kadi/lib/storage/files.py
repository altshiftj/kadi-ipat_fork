import os
import pathlib

from flask import current_app

from .storage import LocalStorage

def create_local_filepath(filename, dir_len=2, num_dirs=3):
    filepath = LocalStorage.filepath_from_name(
        filename,
        dir_len=dir_len,
        num_dirs=num_dirs,
    )
    return os.path.join(current_app.config['STORAGE_PATH'], filepath)

def create_local_storage(max_size=None):
    return LocalStorage(
        current_app.config['STORAGE_PATH'],
        max_size=max_size,
    )

def rename_duplicate(filename, index):
    path = pathlib.Path(filename)

    base = ''
    if len(path.parts) > 1:
        base = os.path.join(*path.parts[:-1])

    filename = '{stem} ({index}){ext}'.format(
        stem=path.stem,
        index=index,
        ext=path.suffix,
    )

    return os.path.join(base, filename)
