import os

import magic
from flask import current_app, send_file
from PIL import Image

from kadi.lib.files import generate_filename, remove_empty_parent_dirs
from kadi.lib.storage import LocalStorage

def create_local_filename(filename, dir_len=2, num_dirs=2):
    filename = generate_filename(filename, dir_len=dir_len, num_dirs=num_dirs)
    return os.path.join(current_app.config['IMAGE_PATH'], filename)

def create_local_storage(storage_path=None, max_size=None):
    storage_path = storage_path if storage_path is not None else \
        current_app.config['IMAGE_PATH']

    return LocalStorage(
        storage_path,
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

        background = Image.new('RGB', image.size, color=(255,255,255))
        background.paste(image, mask=image.split()[-1])
        image = background

        image.save(dst if dst is not None else src, 'JPEG')

def save_thumbnail(filename, file_object, max_size=None):
    filename = create_local_filename(filename)

    storage = create_local_storage(max_size=current_app.config['MAX_IMAGESIZE'])
    storage.save(filename, file_object)

    if is_image(filename):
        create_thumbnail(filename)
        return True
    return False

def delete_thumbnail(filename, num_dirs=2):
    filename = create_local_filename(filename)

    storage = create_local_storage()
    storage.delete(filename)
    remove_empty_parent_dirs(filename, num_dirs=num_dirs)

def preview_image(name):
    filename = create_local_filename(name)
    return send_file(filename, mimetype='image/jpeg')
