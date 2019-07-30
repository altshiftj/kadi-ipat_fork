from uuid import uuid4

from flask_login import current_user

from .models import User
from kadi.lib.storage.images import (
    create_local_filename,
    delete_thumbnail,
    save_thumbnail,
)
from kadi.modules.permissions.permissions import get_permitted_objects

def get_active_users(user=None):
    user = user if user is not None else current_user

    users = get_permitted_objects(user, 'read', 'user') \
        .filter(
            User.identity != None,
            User.new_user_id == None,
        ) \
        .union(User.query.filter_by(id=user.id)) \
        .order_by(User.id)

    return users

def save_user_image(user, file_object):
    user.image_name = uuid4()
    filename = create_local_filename(str(user.image_name))
    if not save_thumbnail(filename, file_object):
        delete_user_image(user)

def delete_user_image(user):
    filename = create_local_filename(str(user.image_name))
    delete_thumbnail(filename)
    user.image_name = None
