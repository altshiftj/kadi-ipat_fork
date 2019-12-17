import os
import pathlib
import tarfile
import zipfile

from kadi.lib.utils import named_tuple


def _rename_duplicate_entry(filename, index):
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


def get_archive_entry_data(entry):
    if isinstance(entry, tarfile.TarInfo):
        names = entry.name.split('/')
        name = names[-1]
        depth = len(names)

        return named_tuple(
            'Entry',
            name=name,
            size=entry.size,
            is_dir=entry.isdir(),
            depth=depth,
        )

    elif isinstance(entry, zipfile.ZipInfo):
        name = entry.filename
        is_dir = name.endswith('/')

        names = name.split('/')
        name = names[-1]
        depth = len(names)

        if is_dir:
            depth -= 1
            name = names[-2]

        return named_tuple(
            'Entry',
            name=name,
            size=entry.file_size,
            is_dir=is_dir,
            depth=depth,
        )

    return None


def get_archive_contents(filename, mimetype):
    if mimetype == 'application/zip':
        try:
            with zipfile.ZipFile(filename) as zip_file:
                entries = zip_file.infolist()
        except zipfile.BadZipFile:
            return []

    elif mimetype in ['application/gzip', 'application/x-tar',
                      'application/x-bzip2']:
        try:
            with tarfile.open(filename) as tar_file:
                entries = tar_file.getmembers()
        except tarfile.TarError:
            return []

    else:
        return []

    entries = _get_archive_contents(entries)
    return entries


def create_archive(filename, entries, callback=None):
    current_size = 0
    with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as archive:
        for entry in entries:
            entry_path = entry['path']
            entry_name = entry['name']

            index = 2
            while True:
                try:
                    # Check if a file with that name already exists in the
                    # archive. If yes, try to rename it.
                    archive.getinfo(entry_name)
                    entry_name = _rename_duplicate_entry(entry['name'], index)
                    index += 1
                except KeyError:
                    break

            archive.write(entry_path, entry_name)
            current_size += entry['size']

            if callback is not None and not callback(current_size):
                return False

    return True
