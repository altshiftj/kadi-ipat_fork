from uuid import uuid4

from flask_login import current_user

from .models import User
from kadi.lib.exceptions import KadiFilesizeExceededError
from kadi.lib.images import delete_thumbnail, save_thumbnail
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
    try:
        if not save_thumbnail(str(user.image_name), file_object):
            delete_image(user)
    except (ValueError, KadiFilesizeExceededError):
        delete_image(user)

def delete_user_image(user):
    delete_thumbnail(str(user.image_name))
    user.image_name = None
