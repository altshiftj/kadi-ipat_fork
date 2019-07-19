from uuid import uuid4

from flask import current_app, send_file
from flask_login import current_user

from .models import LocalIdentity, User
from .util import email_confirmation_required
from kadi.ext.db import db
from kadi.lib.exceptions import KadiFilesizeExceededError
from kadi.lib.images import (
    create_local_filename,
    delete_thumbnail,
    save_thumbnail,
)
from kadi.modules.notifications.mails import send_email_confirmation_mail
from kadi.modules.permissions.models import Role
from kadi.modules.permissions.permissions import get_permitted_objects

def register_user(username=None, email=None, password=None, system_role=None,
                  send_mail=True):
    system_role = system_role if system_role is not None else \
        current_app.config['USER_DEFAULT_ROLE']
    role = Role.query.filter_by(
        name=system_role,
        object=None,
        object_id=None,
    ).first()

    user = User()
    user.roles.append(role)
    db.session.add(user)

    identity = LocalIdentity(
        user=user,
        username=username,
        email=email,
    )
    identity.set_password(password)
    db.session.add(identity)
    db.session.flush()

    user.identity = identity
    db.session.add(user)
    # Commit here already as the confirmation email should only be sent if
    # everything else succeeded.
    db.session.commit()

    if email_confirmation_required() and send_mail:
        token = identity.get_email_confirmation_token()
        if send_email_confirmation_mail(identity.title, identity.email, token):
            flash('A confirmation email has been sent.', 'success')
        else:
            flash('Could not send confirmation email.', 'danger')

    return user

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

def save_image(user, file_object):
    user.image_name = uuid4()
    db.session.add(user)
    db.session.commit()

    try:
        if not save_thumbnail(str(user.image_name), file_object):
            delete_image(user)
    except (ValueError, KadiFilesizeExceededError):
        delete_image(user)

def delete_image(user):
    delete_thumbnail(str(user.image_name))

    user.image_name = None
    db.session.add(user)
    db.session.commit()

def preview_image(user):
    filename = create_local_filename(str(user.image_name))
    return send_file(filename, mimetype='image/jpeg')
