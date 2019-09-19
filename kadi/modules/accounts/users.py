from uuid import uuid4

from flask_login import current_user, login_user as _login_user

from .models import User
from kadi.lib.storage.images import delete_thumbnail, save_thumbnail
from kadi.modules.permissions.permissions import get_permitted_objects

def login_user(identity, remember=False, force=False):
    _login_user(identity.user, remember=remember, force=force)
    current_user.identity = identity

def get_permitted_users(permit_self=True):
    users = get_permitted_objects(current_user, 'read', 'user')

    if permit_self:
        return users.union(User.query.filter_by(id=current_user.id))
    return users

def get_active_users(permit_self=True):
    return get_permitted_users(permit_self=permit_self) \
        .filter(User.new_user_id == None)

def save_user_image(user, file_object):
    user.image_name = uuid4()
    if not save_thumbnail(str(user.image_name), file_object):
        delete_user_image(user)

def delete_user_image(user):
    delete_thumbnail(str(user.image_name))
    user.image_name = None
