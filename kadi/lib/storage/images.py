import os

import magic
from flask import current_app, send_file
from PIL import Image

from .storage import LocalStorage

def create_local_filepath(filename, dir_len=2, num_dirs=2):
    filepath = LocalStorage.filepath_from_name(
        filename,
        dir_len=dir_len,
        num_dirs=num_dirs,
    )
    return os.path.join(current_app.config['IMAGE_PATH'], filepath)

def create_local_storage(max_size=None):
    return LocalStorage(
        current_app.config['IMAGE_PATH'],
        max_size=max_size,
    )

def is_image(filename, mimetypes=None):
    if not mimetypes:
        mimetypes = current_app.config['IMAGE_MIMETYPES']

    mimetype = magic.from_file(filename, mime=True)
    return mimetype in mimetypes

def create_thumbnail(src, dst=None, size=(512, 512)):
    with Image.open(src) as image:
        image = image.convert('RGBA')
        image.thumbnail(size)

        background = Image.new('RGB', image.size, color=(255, 255, 255))
        background.paste(image, mask=image.split()[-1])
        image = background

        dst = dst if dst is not None else src
        image.save(dst, 'JPEG')

def save_thumbnail(filename, file_object, max_size=None):
    try:
        storage = create_local_storage(
            max_size=current_app.config['MAX_IMAGESIZE'])
        storage.save(filename, file_object)

        if is_image(filename):
            create_thumbnail(filename)
            return True

        return False

    except Exception:
        return False

def delete_thumbnail(filename, num_parent_dirs=2):
    storage = create_local_storage()
    storage.delete(filename)
    storage.remove_empty_parent_dirs(filename, num_dirs=num_parent_dirs)

def preview_image(filename):
    return send_file(filename, mimetype='image/jpeg')
