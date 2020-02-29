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


from flask_login import current_user

from kadi.lib.exceptions import KadiPermissionError
from kadi.modules.permissions.core import (
    get_permitted_objects,
    has_permission,
)


def add_link(relationship, obj, user=None):
    """Convenience function to link two objects together.

    :param relationship: The many-to-many relationship to append the object to.
        Should be an instance of ``sqlalchemy.orm.dynamic.AppenderBaseQuery``.
    :param obj: The object to link, an instance of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :param user: (optional) The user performing the operation. Defaults to the
        current user.
    :return: ``True`` if the link was established successfully, ``False`` if
        the link already exists.
    :raises KadiPermissionError: If the user performing the operation does not
        have the necessary permission.
    """
    user = user if user is not None else current_user

    if not has_permission(user, 'link', obj.__tablename__, obj.id):
        raise KadiPermissionError('No permission to link object.')

    if obj not in relationship:
        relationship.append(obj)
        return True

    return False


def remove_link(relationship, obj, user=None):
    """Convenience function to remove the link between two objects.

    :param relationship: The many-to-many relationship to remove the object
        from. Should be an instance of
        ``sqlalchemy.orm.dynamic.AppenderBaseQuery``.
    :param obj: The object to remove, an instance of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :param user: (optional) The user performing the operation. Defaults to the
        current user.
    :return: ``True`` if the link was removed successfully, ``False`` if the
        link does not exist.
    :raises KadiPermissionError: If the user performing the operation does not
        have the necessary permission.
    """
    user = user if user is not None else current_user

    if not has_permission(user, 'link', obj.__tablename__, obj.id):
        raise KadiPermissionError('No permission to unlink object.')

    if obj in relationship:
        relationship.remove(obj)
        return True

    return False


def get_linked_objects(model, relationship, linkable_only=False, user=None):
    """Convenience function to get all linked objects that a user can access.

    In this context having access to an object means having read permission for
    that object.

    :param model: The model of which to get the links from, one of
        :class:`.Record`, :class:`.Collection` or :class:`.Group`.
    :param relationship: The many-to-many relationship that represents the
        linked objects to get. Should be an instance of
        ``sqlalchemy.orm.dynamic.AppenderBaseQuery``.
    :param linkable_only: (optional) If ``True``, only objects that the user
        also has the permission to link will be returned.
    :param user: (optional) The user that will be checked for access
        permission. Defaults to the current user.
    :return: The resulting query of the linked objects, ordered by their title.
    """
    user = user if user is not None else current_user

    objects_query = get_permitted_objects(user, 'read', model.__tablename__) \
        .active() \
        .with_entities(model.id)

    if linkable_only:
        objects_query = get_permitted_objects(
                user,
                'link',
                model.__tablename__,
            ) \
            .with_entities(model.id) \
            .intersect(objects_query)

    objects_query = relationship \
        .filter(model.id.in_(objects_query), model.state == 'active') \
        .order_by(model.title)

    return objects_query


def search_objects(model, query, page=1, per_page=10, sort='_score',
                   filter_ids=None, highlight=False):
    """Convenience function to query the search index for a specific model.

    Uses :meth:`.SearchableMixin.search` for the given model.

    :param model: The model to query, one of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :param query: See :meth:`.SearchableMixin.search`.
    :param page: (optional) The current page.
    :param per_page: (optional) Search results per page.
    :param sort: (optional) See :meth:`.SearchableMixin.search`.
    :param filter_ids: (optional) See :meth:`.SearchableMixin.search`.
    :param highlight: (optional) Flag indicating wether any fields should be
        highlighted or not.
    :return: A tuple containing a list of the search results and the total
        amount of hits.
    """
    start = (page - 1) * per_page
    end = start + per_page
    filter_ids = filter_ids if filter_ids is not None else []

    # Assuming all models index those fields and they are sortable.
    if sort not in ['_score', 'last_modified', '-last_modified', 'created_at',
                    '-created_at', 'title', '-title', 'identifier',
                    '-identifier']:
        sort = '_score'

    # We need to use the keyword field to sort by text property.
    if sort in ['title', '-title', 'identifier', '-identifier']:
        sort += '.keyword'

    if sort == '_score' and not query:
        sort = '-last_modified'

    highlight_kwargs = {}
    if highlight:
        highlight_kwargs = {
            'highlight_fields': ['plain_description'],
            'highlight_options': {
                'encoder': 'html',
                'pre_tags': '<span class="highlight">',
                'post_tags': '</span>',
                'fragment_size': 150,
                'number_of_fragments': 2,
            }
        }

    results, total = model.search(
        query,
        start=start,
        end=end,
        sort=sort,
        filter_ids=filter_ids,
        **highlight_kwargs,
    )

    if highlight:
        for result in results:
            if 'plain_description' in result._highlights:
                fragments = result._highlights['plain_description']
                text = ' ... '.join(fragments)

                # Should be correct in most cases, even though it does not
                # consider the length of the highlighting tags.
                if text[-1] != '.' and len(fragments[-1]) > 150:
                    text += '...'

                result._highlights['plain_description'] = text

    return results, total
