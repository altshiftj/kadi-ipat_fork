from werkzeug.exceptions import default_exceptions
from werkzeug.http import HTTP_STATUS_CODES

from kadi.lib.api.utils import json_response


def get_error_message(status_code):
    return HTTP_STATUS_CODES.get(status_code, 'Unknown error')


def get_error_description(status_code):
    exc = default_exceptions.get(status_code, None)
    if exc:
        return exc.description
    return 'An unknown error occured.'


def json_error_response(status_code, message=None, description=None,
                        errors=None, headers=None):
    payload = {
        'code': status_code,
        'message': (message if message is not None
                    else get_error_message(status_code)),
        'description': (description if description is not None
                        else get_error_description(status_code)),
    }

    if errors is not None:
        payload['errors'] = errors

    return json_response(status_code, body=payload, headers=headers)
