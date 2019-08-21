from uuid import uuid4

from flask_login import current_user

from .models import User
from kadi.lib.storage.images import (
    create_local_filepath,
    delete_thumbnail,
    save_thumbnail,
)
from kadi.modules.permissions.permissions import get_permitted_objects

def get_permitted_users(user=None, permit_self=True):
    user = user if user is not None else current_user
    users = get_permitted_objects(user, 'read', 'user')

    if permit_self:
        return users.union(User.query.filter_by(id=user.id))
    return users

def get_active_users(user=None, permit_self=True):
    user = user if user is not None else current_user
    return get_permitted_users(user=user, permit_self=permit_self) \
        .filter(User.new_user_id == None)

def save_user_image(user, file_object):
    user.image_name = uuid4()
    filepath = create_local_filepath(str(user.image_name))
    if not save_thumbnail(filepath, file_object):
        delete_user_image(user)

def delete_user_image(user):
    filepath = create_local_filepath(str(user.image_name))
    delete_thumbnail(filepath)
    user.image_name = None
