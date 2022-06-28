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
from elasticsearch_dsl import Q
from flask_login import current_user

from .models import Group
from .models import GroupState
from .models import GroupVisibility
from .utils import delete_group_image
from kadi.lib.conversion import strip_markdown
from kadi.lib.permissions.core import get_permitted_objects
from kadi.lib.resources.core import create_resource
from kadi.lib.resources.core import delete_resource
from kadi.lib.resources.core import purge_resource
from kadi.lib.resources.core import restore_resource
from kadi.lib.resources.core import update_resource
from kadi.lib.resources.utils import search_resources
from kadi.modules.groups.utils import get_user_groups


def create_group(
    *,
    identifier,
    title,
    creator=None,
    description="",
    visibility=GroupVisibility.PRIVATE,
    state=GroupState.ACTIVE,
):
    """Create a new group.

    Uses :func:`kadi.lib.resources.core.create_resource`.

    :param identifier: See :attr:`.Group.identifier`.
    :param title: See :attr:`.Group.title`.
    :param creator: (optional) The user that created the group. Defaults to the current
        user.
    :param description: (optional) See :attr:`.Group.description`.
    :param visibility: (optional) See :attr:`.Group.visibility`.
    :param state: (optional) See :attr:`.Group.state`.
    :return: See :func:`kadi.lib.resources.core.create_resource`.
    """
    creator = creator if creator is not None else current_user

    return create_resource(
        Group,
        creator=creator,
        identifier=identifier,
        title=title,
        description=description,
        plain_description=strip_markdown(description),
        visibility=visibility,
        state=state,
    )


def update_group(group, user=None, **kwargs):
    r"""Update an existing group.

    Uses :func:`kadi.lib.resources.core.update_resource`.

    :param group: The group to update.
    :param user: (optional) The user that triggered the update. Defaults to the current
        user.
    :param \**kwargs: Keyword arguments that will be passed to
        :func:`kadi.lib.db.update_object`.
    :return: See :func:`kadi.lib.resources.core.update_resource`.
    """
    user = user if user is not None else current_user

    if "description" in kwargs:
        kwargs["plain_description"] = strip_markdown(kwargs["description"])

    return update_resource(group, user=user, **kwargs)


def delete_group(group, user=None):
    """Delete an existing group.

    Uses :func:`kadi.lib.resources.core.delete_resource`.

    :param group: The group to delete.
    :param user: (optional) The user that triggered the deletion. Defaults to the
        current user.
    """
    user = user if user is not None else current_user
    delete_resource(group, user=user)


def restore_group(group, user=None):
    """Restore a deleted group.

    Uses :func:`kadi.lib.resources.core.restore_resource`.

    :param group: The group to restore.
    :param user: (optional) The user that triggered the restoration. Defaults to the
        current user.
    """
    user = user if user is not None else current_user
    restore_resource(group, user=user)


def purge_group(group):
    """Purge an existing group.

    Uses :func:`kadi.lib.resources.core.purge_resource`.

    :param group: The group to purge.
    """
    delete_group_image(group)
    purge_resource(group)


def search_groups(
    query,
    sort="_score",
    visibility=False,
    users=None,
    member_only=False,
    page=1,
    per_page=10,
):
    """Search for and filter all groups that the current user can read.

    Uses :func:`kadi.lib.resources.utils.search_resources`.

    :param query: The search query as string to search for the title, identifier and
        plain description of the group.
    :param sort: (optional) See :func:`kadi.lib.resources.utils.search_resources`.
    :param visibility: (optional) A value to filter the visibility of the searched
        groups with.
    :param users: (optional) A list of user IDs the searched groups need to be created
        by. All given users are filtered using an *OR* operation.
    :param member_only: (optional) Flag indicating whether to exclude groups without
        membership.
    :param page: (optional) See :func:`kadi.lib.resources.utils.search_resources`.
    :param per_page: (optional) See :func:`kadi.lib.resources.utils.search_resources`.
    :return: The search results as returned by
        :func:`kadi.lib.resources.utils.search_resources`.
    """
    if member_only:
        groups_query = get_user_groups(current_user)
    else:
        groups_query = get_permitted_objects(current_user, "read", "group").filter(
            Group.state == GroupState.ACTIVE
        )

    if visibility in GroupVisibility.__values__:
        groups_query = groups_query.filter(Group.visibility == visibility)

    if users:
        groups_query = groups_query.filter(Group.user_id.in_(users))

    group_ids = [g.id for g in groups_query.with_entities(Group.id)]

    if query:
        base_query_params = {
            "query": query,
            "fields": [
                "identifier",
                "identifier.text",
                "title",
                "title.text",
                "plain_description",
            ],
        }

        exact_query = Q("multi_match", boost=5, **base_query_params)
        fuzzy_query = Q("multi_match", fuzziness="AUTO:2,6", **base_query_params)

        query = Q("bool", should=[exact_query, fuzzy_query])

    return search_resources(
        Group,
        query=query,
        sort=sort,
        filter_ids=group_ids,
        page=page,
        per_page=per_page,
    )
