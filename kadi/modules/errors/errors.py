from flask import current_app, json, request
from werkzeug.exceptions import default_exceptions
from werkzeug.http import HTTP_STATUS_CODES

def get_error_message(status_code):
    return HTTP_STATUS_CODES.get(status_code, 'Unknown error')

def get_error_description(status_code):
    exc = default_exceptions.get(status_code, None)
    if exc:
        return exc.description
    return 'An unknown error occured.'

def request_wants_type(type):
    best = request.accept_mimetypes.best_match([type, 'text/html'])
    return best == type and request.accept_mimetypes[best] > \
        request.accept_mimetypes['text/html']

def json_error_response(status_code, message=None, description=None, errors=None):
    payload = {
        'code': status_code,
        'message': message if message is not None \
            else get_error_message(status_code),
        'description': (description if description is not None else
            get_error_description(status_code)),
    }

    if errors is not None:
        payload['errors'] = errors

    response = current_app.response_class(
        response=json.dumps(payload),
        status=status_code,
        mimetype='application/json',
    )
    return response
