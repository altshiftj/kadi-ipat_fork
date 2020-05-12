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
from functools import wraps

from flask import abort
from flask import current_app
from flask import g
from flask_login import current_user

from .models import AccessToken
from .models import AccessTokenScope
from kadi.ext.db import db
from kadi.lib.db import get_class_by_tablename
from kadi.lib.utils import rgetattr


def create_access_token(*, name, user=None, expires_at=None, token=None, scopes=None):
    """Convenience function to create a new access token including its scopes.

    Uses :meth:`.AccessToken.create` to create the access token and also creates and
    links all given scopes.

    :param user: The user the access token belongs to. Defaults to the current user.
    :param name: The name of the access token.
    :param expires_at: (optional) The expiration date of the access token.
    :param token: (optional) The actual token. Defaults to a token created by
        :meth:`.AccessToken.new_token`.
    :param scopes: (optional) List of scopes in the form of ``"<object>.<action>"``.
    :return: The created access token.
    """
    user = user if user is not None else current_user
    scopes = scopes if scopes is not None else []

    access_token = AccessToken.create(
        user=user, name=name, expires_at=expires_at, token=token
    )
    db.session.flush()

    access_token_scopes = get_access_token_scopes()

    for scope in scopes:
        parts = scope.split(".", 1)
        if len(parts) != 2:
            continue

        object_name, action = parts

        if action in access_token_scopes.get(object_name, []):
            AccessTokenScope.create(
                access_token=access_token, object=object_name, action=action
            )

    return access_token


def get_access_token_scopes():
    """Get all possible access token scopes.

    The possible scopes are currently combined from the ones set explicitly in
    ``API_SCOPES`` in the application's configuration and from the possible permissions
    of the different models.

    :return: A dictionary mapping a scope's object to its respective actions.
    """
    api_scopes = {}

    for tablename in db.metadata.tables.keys():
        model = get_class_by_tablename(tablename)

        actions = rgetattr(model, "Meta.permissions", {}).get("actions", [])
        global_actions = rgetattr(model, "Meta.permissions", {}).get(
            "global_actions", []
        )

        permission_scopes = []
        for action, _ in actions + global_actions:
            if action not in permission_scopes:
                permission_scopes.append(action)

        if permission_scopes:
            api_scopes[tablename] = permission_scopes

    api_scopes.update(current_app.config["API_SCOPES"])
    return api_scopes


def internal_endpoint(func):
    """Decorator to mark an API endpoint as internal.

    Internal endpoints cannot be accessed by using a personal API access token.
    """

    # Save the information about an endpoint being internal for use in the API
    # documentation.
    func._internal = True

    @wraps(func)
    def decorated_view(*args, **kwargs):
        current_token = getattr(g, "access_token", None)
        if current_token is not None:
            abort(404)

        return func(*args, **kwargs)

    return decorated_view


def scopes_required(*scopes, operator="AND"):
    r"""Decorator to add required access token scopes to an API endpoint.

    **Example:**

    .. code-block:: python3

        @route("/records")
        @scopes_required("record.read")
        def get_records():
            pass

    :param \*scopes: One or multiple scopes in the form of ``"<object>.<action>"``. See
        :class:`.AccessTokenScope`.
    :param operator: (optional) The operator the given scopes should be combined with.
        One of ``"AND"`` or ``"OR"``.
    """

    def decorator(func):
        # Save all scope information for use in the API documentation.
        func._scope = {"scopes": scopes, "operator": operator}

        @wraps(func)
        def decorated_view(*args, **kwargs):
            from kadi.modules.errors.utils import json_error_response

            current_token = getattr(g, "access_token", None)
            if current_token is not None:
                # No scopes means full access.
                if current_token.scopes.count() > 0:
                    current_token_scopes = current_token.scopes.with_entities(
                        AccessTokenScope.object, AccessTokenScope.action
                    ).all()

                    required_scopes = []
                    for scope in scopes:
                        required_scopes.append(tuple(scope.split(".", 1)))

                    valid_scopes = [
                        scope in current_token_scopes for scope in required_scopes
                    ]

                    if (
                        operator not in ["AND", "OR"]
                        or (operator == "AND" and not all(valid_scopes))
                        or (operator == "OR" and not any(valid_scopes))
                    ):

                        abort(
                            json_error_response(
                                401, description="Access token has insufficient scope."
                            )
                        )

            return func(*args, **kwargs)

        return decorated_view

    return decorator
