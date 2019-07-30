import os
import hashlib
from abc import ABC, abstractmethod

import magic
from jinja2.filters import do_filesizeformat

from kadi.lib.exceptions import (
    KadiFilesizeExceededError,
    KadiFilesizeMismatchError,
    KadiChecksumMismatchError,
)
from kadi.lib.utils import get_truth

class Storage(ABC):
    def __init__(self, max_size):
        self.max_size = max_size

    @abstractmethod
    def save(self, dst, fsrc):
        pass

    @abstractmethod
    def append(self, dst, src):
        pass

    @abstractmethod
    def delete(self, filename):
        pass

    @abstractmethod
    def get_size(self, filename):
        pass

    @abstractmethod
    def validate_size(self, filename, size, op='=='):
        pass

    @abstractmethod
    def get_mimetype(self, filename):
        pass

    @abstractmethod
    def get_checksum(self, filename):
        pass

    @abstractmethod
    def verify_checksum(self, filename, checksum, expected=None):
        pass

class LocalStorage(Storage):
    @staticmethod
    def split_filename(string, dir_len=2, num_dirs=3, base_path=None):
        if base_path is None:
            base_path = ''

        if dir_len < 1 or num_dirs < 1 or len(string) <= dir_len * num_dirs:
            return os.path.join(base_path, string)

        dirs = [string[i:i + dir_len] for i in range(0, len(string), dir_len)]
        filename = os.path.join(*dirs[0:num_dirs], string[num_dirs * dir_len:])

        return os.path.join(base_path, filename)

    @staticmethod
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

    def __init__(self, storage_path, max_size=None, buffer_size=16384):
        super().__init__(max_size=max_size)
        self.storage_path = storage_path
        self.buffer_size = buffer_size

    def _create_filename(self, filename):
        return os.path.join(self.storage_path, filename)

    def _write(self, dst, fsrc, mode):
        os.makedirs(os.path.dirname(dst), exist_ok=True)

        if mode == 'a':
            current_size = self.get_size(dst)
        else:
            current_size = 0

        buf = fsrc.read(self.buffer_size)
        with open(dst, mode + 'b') as fdst:
            while buf:
                current_size += len(buf)
                if self.max_size and current_size > self.max_size:
                    msg = ('File is larger than {}.'
                           .format(do_filesizeformat(self.max_size)))
                    raise KadiFilesizeExceededError(msg)

                fdst.write(buf)
                buf = fsrc.read(self.buffer_size)

    def save(self, dst, fsrc):
        dst = self._create_filename(dst)
        self._write(dst, fsrc, 'w')

    def append(self, dst, src):
        dst = self._create_filename(dst)
        if isinstance(src, str):
            with open(src, 'rb') as fsrc:
                self._write(dst, fsrc, 'a')
        else:
            self._write(dst, fsrc, 'a')

    def delete(self, filename):
        filename = self._create_filename(filename)
        try:
            os.remove(filename)
        except OSError:
            pass

    def get_size(self, filename):
        try:
            size = os.path.getsize(filename)
        except FileNotFoundError:
            size = 0
        return size

    def validate_size(self, filename, size, op='=='):
        filename = self._create_filename(filename)
        filesize = self.get_size(filename)
        if not get_truth(filesize, op, size):
            msg = ('File size mismatch ({} is not {} {}).'
                  .format(filesize, op, size))
            raise KadiFilesizeMismatchError(msg)

    # Returns the mimetype based on file content.
    def get_mimetype(self, filename):
        filename = self._create_filename(filename)
        return magic.from_file(filename, mime=True)

    def get_checksum(self, filename):
        filename = self._create_filename(filename)
        checksum = hashlib.md5()

        with open(filename, 'rb') as file:
            buf = file.read(self.buffer_size)
            while buf:
                checksum.update(buf)
                buf = file.read(self.buffer_size)

        return checksum.hexdigest()

    def verify_checksum(self, filename, checksum, expected=None):
        if expected is None:
            expected = self.get_checksum(filename)

        if expected != checksum:
            msg = ('File checksum mismatch (expected {}, got {}).'
                  .format(expected, checksum))
            raise KadiChecksumMismatchError(msg)
