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
from werkzeug.exceptions import default_exceptions
from werkzeug.http import HTTP_STATUS_CODES

from kadi.lib.api.utils import json_response


def get_error_message(status_code):
    """Get an error message corresponding to an HTTP status code.

    :param status_code: The HTTP status code.
    :return: The error message.
    """
    return HTTP_STATUS_CODES.get(status_code, "Unknown error")


def get_error_description(status_code):
    """Get an error description corresponding to an HTTP status code.

    :param status_code: The HTTP status code.
    :return: The error description.
    """
    exc = default_exceptions.get(status_code, None)
    if exc is not None:
        return exc.description

    return "An unknown error occured."


def json_error_response(
    status_code, message=None, description=None, errors=None, headers=None
):
    """Return a JSON error response to a client.

    Uses :func:`kadi.lib.api.utils.json_response` with the given headers and a body in
    the following form, assuming no additional error information was provided:

    .. code-block:: js

        {
            "code": 404,
            "message": "<message>",
            "description": "<description>",
        }

    :param status_code: The HTTP status code.
    :param message: (optional) The error message. Defaults to the result of
        :func:`get_error_message` using the given status code.
    :param description: (optional) The error description. Defaults to the result of
        :func:`get_error_description` using the given status code.
    :param errors: (optional): Additional error information that needs to be
        serializable. This is mostly useful for forms and schemas, e.g. by using a
        dictionary mapping each field to respective error messages.
    :param headers: (optional) A list of additional response headers.
    :return: The JSON response.
    """
    body = {
        "code": status_code,
        "message": (message if message is not None else get_error_message(status_code)),
        "description": (
            description
            if description is not None
            else get_error_description(status_code)
        ),
    }

    if errors is not None:
        body["errors"] = errors

    return json_response(status_code, body=body, headers=headers)
