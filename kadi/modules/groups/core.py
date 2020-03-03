# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


from uuid import uuid4

from flask_login import current_user
from sqlalchemy.exc import IntegrityError

from kadi.ext.db import db
from kadi.lib.conversion import strip_markdown
from kadi.lib.db import update_object
from kadi.lib.resources.utils import search_resources
from kadi.lib.storage.local import delete_thumbnail, save_as_thumbnail
from kadi.modules.accounts.models import User
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.utils import (
    get_user_roles,
    setup_default_object_permissions,
)

from .models import Group


def create_group(*, identifier, title, creator=None, description='',
                 state='active', visibility='private'):
    """Convenience function to create a new group.

    Uses :meth:`.Group.create` to create the group and also sets up the
    permissions of the given user as 'admin' of the group using
    :func:`kadi.modules.permissions.utils.setup_default_object_permissions`.

    :param identifier: See :attr:`.Group.identifier`.
    :param title: See :attr:`.Group.title`.
    :param creator: (optional) The user that created the group. Defaults to the
        current user.
    :param description: (optional) See :attr:`.Group.description`.
    :param state: (optional) See :attr:`.Group.state`.
    :param visibility: (optional) See :attr:`.Group.visibility`.
    :return: The created group.
    """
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
    r"""Convenience function to update an existing group.

    :param group: The group to update.
    :param \**kwargs: Keyword arguments that will be passed to
        :func:`kadi.lib.db.update_object`.
    :return: ``True`` if the group was updated successfully, ``False``
        otherwise.
    """
    update_object(group, **kwargs)

    if 'description' in kwargs:
        group.plain_description = strip_markdown(kwargs['description'])

    try:
        db.session.flush()
    except IntegrityError:
        db.session.rollback()
        return False

    return True


def search_groups(query, page=1, per_page=10, sort='_score', highlight=False,
                  groups_query=None):
    """Convenience function to search for and filter groups.

    Uses :func:`kadi.lib.resources.utils.search_resources`.

    :param query: See :func:`kadi.lib.resources.utils.search_resources`.
    :param page: (optional) See
        :func:`kadi.lib.resources.utils.search_resources`.
    :param per_page: (optional) See
        :func:`kadi.lib.resources.utils.search_resources`.
    :param sort: (optional) See
        :func:`kadi.lib.resources.utils.search_resources`.
    :param highlight: (optional) See
        :func:`kadi.lib.resources.utils.search_resources`.
    :param groups_query: (optional) The base query to filter the search results
        with. Defaults to a query containing all groups the current user has
        permission to read.
    :return: The search results as returned by
        :func:`kadi.lib.resources.utils.search_resources`.
    """
    if not groups_query:
        groups_query = get_permitted_objects(current_user, 'read', 'group') \
            .active()

    return search_resources(
        Group,
        query=query,
        page=page,
        per_page=per_page,
        sort=sort,
        filter_ids=[g.id for g in groups_query],
        highlight=highlight,
    )


def get_user_groups(user=None):
    """Get all groups a user is a member of.

    Group membership currently works through roles. As long as a user has any
    role inside a group, he is a member of it.

    :param user: (optional) The user to get the groups for. Defaults to the
        current user.
    :return: The groups of the given user as query.
    """
    user = user if user is not None else current_user

    user_roles_query = get_user_roles('group').filter(User.id == user.id)
    user_group_ids = [role.object_id for _, role in user_roles_query]

    groups_query = Group.query.filter(Group.id.in_(user_group_ids)).active()
    return groups_query


def save_group_image(group, file_object):
    """Set an image file as a groups's profile image.

    Uses :func:`kadi.lib.storage.local.save_as_thumbnail` to create and save a
    thumbnail of the given image. If the image cannot be saved,
    :func:`delete_group_image` will be called.

    :param group: The group to set the new profile image for.
    :param file_object: The image file.
    """
    group.image_name = uuid4()
    if not save_as_thumbnail(str(group.image_name), file_object):
        delete_group_image(group)


def delete_group_image(group):
    """Delete a groups's profile image.

    Uses :func:`kadi.lib.storage.local.delete_thumbnail` to delete the actual
    thumbnail file.

    :param group: The group of which the profile image should be deleted.
    """
    delete_thumbnail(str(group.image_name))
    group.image_name = None
