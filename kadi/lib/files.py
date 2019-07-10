import os
from collections import namedtuple
from tarfile import TarInfo
from zipfile import ZipInfo

from flask import current_app

from kadi.lib.storage import LocalStorage

def create_local_filename(filename, dir_len=2, num_dirs=3):
    filename = generate_filename(filename, dir_len=dir_len, num_dirs=num_dirs)
    return os.path.join(current_app.config['STORAGE_PATH'], filename)

def create_local_storage(storage_path=None, max_size=None):
    storage_path = storage_path if storage_path is not None else \
        current_app.config['STORAGE_PATH']

    return LocalStorage(
        storage_path=storage_path,
        max_size=max_size,
    )

def get_archive_entry(entry):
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

def generate_filename(string, dir_len=1, num_dirs=0):
    dirs = [string[i:i + dir_len] for i in range(0, len(string), dir_len)]
    filename = os.path.join(*dirs[0:num_dirs], string[num_dirs * dir_len:])
    return filename

def remove_empty_parent_dirs(path, num_dirs=0):
    iteration = 0
    current_dir = os.path.dirname(path)
    while os.path.isdir(current_dir) and not os.listdir(current_dir):
        if iteration >= num_dirs:
            break
        try:
            os.rmdir(current_dir)
            current_dir = os.path.dirname(current_dir)
            iteration += 1
        except OSError:
            break
