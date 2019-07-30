from collections import namedtuple
from tarfile import TarInfo
from zipfile import ZipInfo

from flask import current_app

from .storage import LocalStorage

def create_local_filename(filename, dir_len=2, num_dirs=3):
    return LocalStorage.split_filename(
        filename,
        dir_len=dir_len,
        num_dirs=num_dirs,
        base_path=current_app.config['STORAGE_PATH'],
    )

def create_local_storage(max_size=None):
    return LocalStorage(
        current_app.config['STORAGE_PATH'],
        max_size=max_size,
    )

def get_archive_entry_data(entry):
    Entry = namedtuple('Entry', ['name', 'size', 'is_dir', 'depth'])

    if isinstance(entry, TarInfo):
        names = entry.name.split('/')
        name = names[-1]
        depth = len(names)
        return Entry(name, entry.size, entry.isdir(), depth)

    elif isinstance(entry, ZipInfo):
        name = entry.filename
        is_dir = name.endswith('/')

        names = name.split('/')
        name = names[-1]
        depth = len(names)

        if is_dir:
            depth = depth - 1
            name = names[-2]

        return Entry(name, entry.file_size, is_dir, depth)

    return None
