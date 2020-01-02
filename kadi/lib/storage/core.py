import os
import hashlib
from abc import ABC, abstractmethod

import magic
from jinja2.filters import do_filesizeformat

from kadi.lib.exceptions import (
    KadiChecksumMismatchError,
    KadiFilesizeExceededError,
    KadiFilesizeMismatchError,
)
from kadi.lib.utils import get_truth


class Storage(ABC):
    def __init__(self, max_size=None, **kwargs):
        self.max_size = max_size

    @abstractmethod
    def save(self, dst, file):
        pass

    @abstractmethod
    def append(self, dst, file_or_src):
        pass

    @abstractmethod
    def delete(self, filename):
        pass

    @abstractmethod
    def open(self, filename, mode='rb'):
        pass

    @abstractmethod
    def close(self, file):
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
    def __init__(self, max_size=None, storage_path=None, buffer_size=16384,
                 **kwargs):
        super().__init__(max_size=max_size)
        self.storage_path = storage_path
        self.buffer_size = buffer_size

    @staticmethod
    def filepath_from_name(filename, dir_len=2, num_dirs=3):
        r"""Create a file path from a filename.

        Splits up a filename 'abcdefg' into the file path 'ab/cd/ef/g',
        assuming default argument values. Useful to avoid storing lots of files
        in the same directory.

        :param filename: The name of the file.
        :param dir_len: (optional) Length of each directory.
        :param num_dirs: (optional) Number of directories.
        :return: The file path or the original filename, if its length is
            smaller than or equals ``dir_len`` \* ``num_dirs``.
        """
        if dir_len < 1 or num_dirs < 1 or len(filename) <= dir_len * num_dirs:
            return filename

        dirs = [filename[i:i + dir_len]
                for i in range(0, len(filename), dir_len)]

        filepath = os.path.join(
            *dirs[0:num_dirs],
            filename[num_dirs * dir_len:],
        )

        return filepath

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

    def _create_filename(self, filename):
        return os.path.join(self.storage_path, filename)

    def _write(self, dst, file, mode):
        os.makedirs(os.path.dirname(dst), exist_ok=True)

        if mode == 'a':
            current_size = self.get_size(dst) or 0
        else:
            current_size = 0

        buf = file.read(self.buffer_size)
        with open(dst, mode + 'b') as fdst:
            while buf:
                current_size += len(buf)
                if self.max_size and current_size > self.max_size:
                    msg = ('File is larger than {}.'
                           .format(do_filesizeformat(self.max_size)))
                    raise KadiFilesizeExceededError(msg)

                fdst.write(buf)
                buf = file.read(self.buffer_size)

    def save(self, dst, file):
        dst = self._create_filename(dst)
        self._write(dst, file, 'w')

    def append(self, dst, file_or_src):
        dst = self._create_filename(dst)
        if isinstance(file_or_src, str):
            with open(file_or_src, 'rb') as file:
                self._write(dst, file, 'a')
        else:
            self._write(dst, file_or_src, 'a')

    def delete(self, filename):
        filename = self._create_filename(filename)
        os.remove(filename)

    def open(self, filename, mode='rb'):
        return open(filename, mode)

    def close(self, file):
        file.close()

    def get_size(self, filename):
        try:
            return os.path.getsize(filename)
        except FileNotFoundError:
            return None

    def validate_size(self, filename, size, op='=='):
        filename = self._create_filename(filename)
        filesize = self.get_size(filename) or 0

        if not get_truth(filesize, op, size):
            msg = ('File size mismatch (!{} {} {}).'
                   .format(filesize, op, size))
            raise KadiFilesizeMismatchError(msg)

    def get_mimetype(self, filename):
        """Get the MIME type of a file.

        Instead of checking file extensions, gets the MIME type based on magic
        numbers inside the file's content (using libmagic), so the filename
        passed needs to actually exist and point to a readable file.

        :filename: The path of the file to get the MIME type from.
        :return: The MIME type of the file.
        """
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

    def verify_checksum(self, filename, expected, checksum=None):
        if checksum is None:
            checksum = self.get_checksum(filename)

        if expected != checksum:
            msg = ('File checksum mismatch (supplied: {}, actual: {}).'
                   .format(expected, checksum))
            raise KadiChecksumMismatchError(msg)
