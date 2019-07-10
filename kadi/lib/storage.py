import os

import magic
from abc import ABC, abstractmethod

from kadi.lib.exceptions import KadiFilesizeError
from kadi.lib.util import get_truth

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
    def validate_size(self, filename, size, op):
        pass

    @abstractmethod
    def get_mimetype(self, filename):
        pass

class LocalStorage(Storage):
    def __init__(self, storage_path=None, max_size=None, buffer_size=16384):
        super().__init__(max_size=max_size)
        self.storage_path = storage_path
        self.buffer_size = buffer_size

    def _write(self, dst, fsrc, mode):
        os.makedirs(os.path.dirname(dst), exist_ok=True)

        if mode == 'a':
            size = self._get_size(dst)
        else:
            size = 0

        buf = fsrc.read(self.buffer_size)
        with open(dst, mode + 'b') as fdst:
            while buf:
                size += len(buf)
                if self.max_size and size > self.max_size:
                    msg = 'Maximum size exceeded for file {}'.format(dst)
                    raise KadiFilesizeError(msg)

                fdst.write(buf)
                buf = fsrc.read(self.buffer_size)

    def _get_size(self, filename):
        try:
            size = os.path.getsize(filename)
        except FileNotFoundError:
            size = 0
        return size

    def _get_filename(self, filename):
        return os.path.join(self.storage_path, filename)

    def save(self, dst, fsrc):
        dst = self._get_filename(dst)
        self._write(dst, fsrc, 'w')

    def append(self, dst, src):
        dst = self._get_filename(dst)
        if isinstance(src, str):
            with open(src, 'rb') as fsrc:
                self._write(dst, fsrc, 'a')
        else:
            self._write(dst, fsrc, 'a')

    def delete(self, filename):
        filename = self._get_filename(filename)
        try:
            os.remove(filename)
        except OSError:
            pass

    def validate_size(self, filename, size, op='=='):
        filename = self._get_filename(filename)
        filesize = self._get_size(filename)
        if not get_truth(filesize, op, size):
            msg = 'Size mismatch for file {} ({} {} {})'.format(
                filename, filesize, op, size)
            raise KadiFilesizeError(msg)

    # Returns the actual mimetype of the file.
    def get_mimetype(self, filename):
        filename = self._get_filename(filename)
        return magic.from_file(filename, mime=True)
