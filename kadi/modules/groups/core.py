from uuid import uuid4

from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from .models import Group
from kadi.ext.db import db
from kadi.lib.conversion import strip_markdown
from kadi.lib.db import update_object
from kadi.lib.objects.utils import search_objects
from kadi.lib.storage.local import delete_thumbnail, save_as_thumbnail
from kadi.modules.accounts.models import User
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.utils import (
    get_user_roles,
    setup_default_object_permissions,
)


def create_group(*, identifier, title, creator=None, description='',
                 state='active', visibility='private'):
    creator = creator if creator is not None else current_user

    group = Group.create(
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=strip_markdown(description),
        state=state,
        visibility=visibility,
    )

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return None

    setup_default_object_permissions(group, creator, 'admin')

    return group


def update_group(group, **kwargs):
    update_object(group, **kwargs)

    if 'description' in kwargs:
        group.plain_description = strip_markdown(kwargs['description'])

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return False

    return True


def search_groups(query, sort='_score', page=1, per_page=10,
                  groups_query=None):
    if not groups_query:
        groups_query = get_permitted_objects(current_user, 'read', 'group') \
            .active()

    return search_objects(
        Group,
        query=query,
        page=page,
        per_page=per_page,
        sort=sort,
        filter_ids=[g.id for g in groups_query],
    )


def get_user_groups(user=None):
    # Group membership currently works through roles. As long as a user has any
    # role inside a group, he is a member of it (while user.groups only
    # contains groups that the user created themselves).
    user = user if user is not None else current_user

    user_roles_query = get_user_roles('group').filter(User.id == user.id)
    user_group_ids = [role.object_id for _, role in user_roles_query]

    groups_query = Group.query.filter(Group.id.in_(user_group_ids)).active()
    return groups_query


def save_group_image(group, file_object):
    group.image_name = uuid4()
    if not save_as_thumbnail(str(group.image_name), file_object):
        delete_group_image(group)


def delete_group_image(group):
    delete_thumbnail(str(group.image_name))
    group.image_name = None
