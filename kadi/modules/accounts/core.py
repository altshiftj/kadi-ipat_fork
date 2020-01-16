from uuid import uuid4

from flask_login import current_user, login_user as _login_user

from kadi.lib.storage.local import delete_thumbnail, save_as_thumbnail


def login_user(identity, **kwargs):
    _login_user(identity.user, **kwargs)
    current_user.identity = identity


def save_user_image(user, file_object):
    user.image_name = uuid4()
    if not save_as_thumbnail(str(user.image_name), file_object):
        delete_user_image(user)


def delete_user_image(user):
    delete_thumbnail(str(user.image_name))
    user.image_name = None
