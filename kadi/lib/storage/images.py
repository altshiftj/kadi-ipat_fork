import os

import magic
from flask import current_app, send_file
from PIL import Image

from .storage import LocalStorage


def _create_filepath(filename):
    filepath = LocalStorage.filepath_from_name(filename, dir_len=2, num_dirs=2)
    return os.path.join(current_app.config['UPLOADS_PATH'], filepath)


def _create_storage(**kwargs):
    return LocalStorage(
        storage_path=current_app.config['UPLOADS_PATH'],
        **kwargs,
    )


def preview_thumbnail(filename):
    filepath = _create_filepath(filename)
    return send_file(filepath, mimetype='image/jpeg')


def is_image(filename, mimetypes=None):
    if not mimetypes:
        mimetypes = current_app.config['IMAGE_MIMETYPES']

    filepath = _create_filepath(filename)
    mimetype = magic.from_file(filepath, mime=True)
    return mimetype in mimetypes


def create_thumbnail(src, dst=None, size=(512, 512)):
    with Image.open(src) as image:
        image = image.convert('RGBA')
        image.thumbnail(size)

        # Convert transparent background into a white background.
        background = Image.new('RGB', image.size, color=(255, 255, 255))
        background.paste(image, mask=image.split()[-1])
        image = background

        dst = dst if dst is not None else src
        image.save(dst, 'JPEG')


def save_thumbnail(filename, file_object, max_size=None):
    try:
        filepath = _create_filepath(filename)
        storage = _create_storage(max_size=current_app.config['MAX_IMAGESIZE'])
        storage.save(filepath, file_object)

        if is_image(filename):
            create_thumbnail(filepath)
            return True
        return False

    except Exception:
        return False


def delete_thumbnail(filename):
    filepath = _create_filepath(filename)
    storage = _create_storage()

    try:
        storage.delete(filepath)
    except OSError:
        pass

    storage.remove_empty_parent_dirs(filepath, num_dirs=2)
