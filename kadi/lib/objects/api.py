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


from flask import abort, render_template, request
from flask_login import current_user

from kadi.ext.db import db
from kadi.lib.api.utils import json_response
from kadi.lib.exceptions import KadiPermissionError
from kadi.lib.objects.utils import (
    add_link as _add_link,
    remove_link as _remove_link,
)
from kadi.modules.errors.utils import json_error_response
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.permissions.utils import (
    add_role as _add_role,
    remove_role as _remove_role,
)


def get_selected_objects(model, per_page=10, user=None):
    """Convenience function to search objects for use in dynamic selections.

    Used in conjunction with 'Select2' to dynamically populate and search
    through dropdown menus or similar fields.

    The following URL query parameters are supported:

    - **page**: The current page.
    - **term**: The search term. Will be used to search the title and
      identifier of the object (case insensitive).
    - **action[]**: One or multiple actions to restrict the returned objects to
      specific permissions of the given user, see :class:`.Permission`.

    :param model: The model to search, one of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :param per_page: (optional) The amount of results to return.
    :param user: (optional) The user performing the search. Defaults to the
        current user.
    :return: A JSON response containing the results in the following form,
        assuming the search results consist of a single :class:`.Record`:

        .. code-block:: js

            {
                "results": [
                    {
                      "id": 1,
                      "text": "@sample-record-1",
                      "body": "<HTML body>",
                    }
                ],
                "pagination": {
                    "more": false
                }
            }
    """
    user = user if user is not None else current_user

    page = request.args.get('page', 1, type=int)
    page = page if page >= 1 else 1
    term = request.args.get('term', '')
    actions = request.args.getlist('action[]') or ['read']

    object_queries = []
    for action in actions:
        objects_query = get_permitted_objects(
            user,
            action,
            model.__tablename__,
        ).active()

        if objects_query:
            object_queries.append(objects_query)

    paginated_objects = object_queries[0] \
        .intersect(*object_queries[1:]) \
        .filter(db.or_(
            model.title.ilike('%{}%'.format(term)),
            model.identifier.ilike('%{}%'.format(term)),
        )) \
        .order_by(model.title) \
        .paginate(page, per_page, False)

    data = {'results': []}
    for obj in paginated_objects.items:
        data['results'].append({
            'id': obj.id,
            'text': '@' + obj.identifier,
            'body': render_template(
                'snippets/objects/select.html',
                obj=obj,
            )
        })

    data['pagination'] = {
        'more': paginated_objects.has_next,
    }

    return json_response(200, data)


def add_link(relationship, obj):
    """Convenience function to link two objects together.

    For use in API endpoints, as this function already returns a fitting JSON
    response depending on the success of the operation.

    Uses :func:`kadi.lib.objects.utils.add_link`.

    :param relationship: The many-to-many relationship to append the object to.
        Should be an instance of ``sqlalchemy.orm.dynamic.AppenderBaseQuery``.
    :param obj: The object to link, an instance of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :return: A JSON response depending on the success of the operation.
    """
    try:
        if _add_link(relationship, obj):
            db.session.commit()
            return json_response(201)

        abort(json_error_response(409, description='Link already exists.'))

    except KadiPermissionError as e:
        abort(json_error_response(403, description=str(e)))


def remove_link(relationship, obj):
    """Convenience function to remove the link between two objects.

    For use in API endpoints, as this function already returns a fitting JSON
    response depending on the success of the operation.

    Uses :func:`kadi.lib.objects.utils.remove_link`.

    :param relationship: The many-to-many relationship to remove the object
        from. Should be an instance of
        ``sqlalchemy.orm.dynamic.AppenderBaseQuery``.
    :param obj: The object to remove, an instance of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :return: A JSON response depending on the success of the operation.
    """
    try:
        if _remove_link(relationship, obj):
            db.session.commit()
            return json_response(204)

        abort(json_error_response(404, description='Link does not exist.'))

    except KadiPermissionError as e:
        abort(json_error_response(403, description=str(e)))


def add_role(subject, obj, role_name):
    """Convenience function to add an existing role to a user or group.

    For use in API endpoints, as this function already returns a fitting JSON
    response depending on the success of the operation.

    Uses :func:`kadi.modules.permissions.utils.add_role`.

    :param subject: The user or group.
    :param obj: The object the role refers to, an instance of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :param role_name: The name of the role to add.
    :return: A JSON response depending on the success of the operation.
    """
    try:
        if _add_role(subject, obj.__tablename__, obj.id, role_name):
            db.session.commit()
            return json_response(201)

        abort(json_error_response(
            409,
            description='A role for that object already exists.',
        ))

    except ValueError:
        abort(json_error_response(
            400,
            description='A role with that name does not exist.',
        ))


def remove_role(subject, obj):
    """Convenience function to remove an existing role of a user or group.

    For use in API endpoints, as this function already returns a fitting JSON
    response depending on the success of the operation. If the given subject is
    the creator of the given object, the role will not be removed.

    Uses :func:`kadi.modules.permissions.utils.remove_role`.

    :param subject: The user or group.
    :param obj: The object the role refers to, an instance of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :return: A JSON response depending on the success of the operation.
    """
    if subject == obj.creator:
        abort(json_error_response(
            409,
            description="Cannot remove the creator's role",
        ))

    if _remove_role(subject, obj.__tablename__, obj.id):
        db.session.commit()
        return json_response(204)

    abort(json_error_response(404, description='Role does not exist.'))


def change_role(subject, obj, role_name):
    """Convenience function to change an existing role of a user or group.

    For use in API endpoints, as this function already returns a fitting JSON
    response depending on the success of the operation. If the given subject is
    the creator of the given object, the role will not be changed.

    Uses :func:`kadi.modules.permissions.utils.remove_role` and
    :func:`kadi.modules.permissions.utils.add_role`.

    :param subject: The user or group.
    :param obj: The object the role refers to, an instance of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :param role_name: The name of the role to exchange.
    :return: A JSON response depending on the success of the operation.
    """
    if subject == obj.creator:
        abort(json_error_response(
            409,
            description="Cannot change the creator's role",
        ))

    if _remove_role(subject, obj.__tablename__, obj.id):
        try:
            _add_role(subject, obj.__tablename__, obj.id, role_name)
            db.session.commit()
            return json_response(201)

        except ValueError:
            abort(json_error_response(
                400,
                description='A role with that name does not exist.',
            ))

    abort(json_error_response(404, description='Role does not exist.'))
