from flask import render_template, request
from werkzeug.exceptions import HTTPException

from kadi.lib.flask import request_wants_type

from .blueprint import bp
from .utils import get_error_message, json_error_response


@bp.app_errorhandler(HTTPException)
def _app_errorhandler(e):
    if (request_wants_type('application/json') or
            request.path.startswith('/api')):
        return json_error_response(
            e.code,
            message=get_error_message(e.code),
            description=e.description,
        )

    return render_template(
        'errors/error.html',
        title=e.code,
        status_code=e.code,
        message=get_error_message(e.code),
        description=e.description,
    ), e.code
