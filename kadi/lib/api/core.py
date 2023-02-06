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
from flask_login import current_user

import kadi.lib.constants as const
from .models import PersonalToken
from .utils import get_access_token_scopes
from kadi.lib.api.utils import get_access_token
from kadi.lib.utils import compact_json
from kadi.lib.web import get_apidoc_meta
from kadi.lib.web import get_error_description
from kadi.lib.web import get_error_message


def json_response(status_code, body=None, headers=None):
    """Return a JSON response to a client.

    :param status_code: The HTTP status code of the response.
    :param body: (optional) The response body, which must be JSON serializable.
    :param headers: (optional) A dictionary of additional response headers.
    :return: The JSON response.
    """
    body = body if body is not None else {}
    headers = headers if headers is not None else {}

    response = current_app.response_class(
        response=compact_json(body), status=status_code, mimetype=const.MIMETYPE_JSON
    )

    for key, value in headers.items():
        response.headers[key] = value

    return response


def json_error_response(
    status_code, message=None, description=None, headers=None, **kwargs
):
    r"""Return a JSON error response to a client.

    Uses :func:`json_response` with the given headers and a body in the following form,
    assuming no additional error information was provided:

    .. code-block:: js

        {
            "code": 404,
            "message": "<message>",
            "description": "<description>",
        }

    :param status_code: See :func:`json_response`.
    :param message: (optional) The error message. Defaults to the result of
        :func:`kadi.lib.web.get_error_message` using the given status code.
    :param description: (optional) The error description. Defaults to the result of
        :func:`kadi.lib.web.get_error_description` using the given status code.
    :param headers: (optional) See :func:`json_response`.
    :param \**kwargs: Additional error information that will be included in the response
        body. All values need to be JSON serializable.
    :return: The JSON response.
    """
    message = message if message is not None else get_error_message(status_code)
    description = (
        description if description is not None else get_error_description(status_code)
    )

    body = {
        "code": status_code,
        "message": message,
        "description": description,
        **kwargs,
    }
    return json_response(status_code, body=body, headers=headers)


def create_personal_token(*, name, user=None, scope=None, expires_at=None, token=None):
    """Convenience function to create a new personal token.

    Uses :meth:`.PersonalToken.create` to create the personal token and ensures that
    invalid scope values are filtered out.

    :param name: See :attr:`.PersonalToken.name`.
    :param user: (optional) The user the personal token should belong to. Defaults to
        the current user.
    :param scope: (optional) See :attr:`.PersonalToken.scope`.
    :param expires_at: (optional) See :attr:`.PersonalToken.expires_at`.
    :param token: (optional) The actual token value. Defaults to a token created by
        :meth:`.PersonalToken.new_token`.
    :return: The created personal token.
    """
    user = user if user is not None else current_user

    if scope is not None:
        access_token_scopes = get_access_token_scopes()
        valid_scopes = []

        for scope_value in scope.split():
            parts = scope_value.split(".", 1)

            if len(parts) != 2:
                continue

            object_name, action = parts

            if (
                action in access_token_scopes.get(object_name, [])
                and scope_value not in valid_scopes
            ):
                valid_scopes.append(scope_value)

        if valid_scopes:
            scope = " ".join(sorted(valid_scopes))
        else:
            scope = None

    return PersonalToken.create(
        user=user, name=name, scope=scope, expires_at=expires_at, token=token
    )


def check_access_token_scopes(*scopes, operator="and"):
    r"""Check if the current access token contains certain scope values.

    :param \*scopes: One or multiple scope values to check in the form of
        ``"<object>.<action>"``.
    :param operator: (optional) The operator the given scope values should be combined
        with. One of ``"and"`` or ``"or"``.
    :return: ``True`` if the access token either contains all given scope values, has
        full access or the current request contains no valid access token at all,
        ``False`` otherwise or if the given operator is invalid.
    """
    if operator not in ["and", "or"]:
        return False

    access_token = get_access_token()

    # Either no access token is supplied in the current request or it has full access
    # (i.e. no scope).
    if access_token is None or access_token.scope is None:
        return True

    current_scopes = access_token.scope.split()
    valid_scopes = [scope in current_scopes for scope in scopes]

    if (operator == "and" and all(valid_scopes)) or (
        operator == "or" and any(valid_scopes)
    ):
        return True

    return False


def scopes_required(*scopes, operator="and"):
    r"""Decorator to add required access token scope values to an API endpoint.

    The scopes are only checked if the current request actually contains a valid access
    token. Therefore, this decorator usually only makes sense for public API endpoints
    that can be accessed by using an access token.

    The scope values are also used when generating the API documentation.

    **Example:**

    .. code-block:: python3

        @blueprint.route("/records")
        @login_required
        @scopes_required("record.read")
        def get_records():
            pass

    :param \*scopes: See :func:`check_access_token_scopes`.
    :param operator: (optional) See :func:`check_access_token_scopes`.
    """

    def decorator(func):
        apidoc_meta = get_apidoc_meta(func)
        apidoc_meta[const.APIDOC_SCOPES_KEY] = {"scopes": scopes, "operator": operator}

        @wraps(func)
        def wrapper(*args, **kwargs):
            if not check_access_token_scopes(*scopes, operator=operator):
                abort(
                    json_error_response(
                        401,
                        description="Access token has insufficient scope.",
                        scopes=scopes,
                    )
                )

            return func(*args, **kwargs)

        return wrapper

    return decorator


def internal(func):
    """Decorator to mark an API endpoint as internal.

    The information about an endpoint being internal is also used when generating the
    API documentation.

    Internal endpoints can only be accessed via the session, not via access tokens. This
    is not to be confused with :func:`kadi.lib.api.utils.is_internal_api_request`.
    """
    apidoc_meta = get_apidoc_meta(func)
    apidoc_meta[const.APIDOC_INTERNAL_KEY] = True

    @wraps(func)
    def wrapper(*args, **kwargs):
        access_token = get_access_token()

        if access_token is not None:
            abort(404)

        return func(*args, **kwargs)

    return wrapper


def experimental(func):
    """Decorator to mark an API endpoint as experimental.

    The information about an endpoint being experimental is also used when generating
    the API documentation.

    Experimental endpoints can only be called if the ``EXPERIMENTAL_FEATURES`` flag in
    the application's configuration is set.
    """
    apidoc_meta = get_apidoc_meta(func)
    apidoc_meta[const.APIDOC_EXPERIMENTAL_KEY] = True

    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_app.config["EXPERIMENTAL_FEATURES"]:
            abort(404)

        return func(*args, **kwargs)

    return wrapper
