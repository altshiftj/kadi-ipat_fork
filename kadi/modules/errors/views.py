from flask import render_template, request

from .blueprint import bp
from .utils import get_error_message, json_error_response
from kadi.ext.db import db
from kadi.lib.flask import request_wants_type

@bp.app_errorhandler(400)
@bp.app_errorhandler(401)
@bp.app_errorhandler(403)
@bp.app_errorhandler(404)
@bp.app_errorhandler(405)
@bp.app_errorhandler(408)
@bp.app_errorhandler(409)
@bp.app_errorhandler(410)
@bp.app_errorhandler(413)
def error_response(e):
    if (request_wants_type('application/json') or
            request.path.startswith('/api')):
        return json_error_response(
            e.code,
            message=get_error_message(e.code),
            description=e.description,
        )

    return render_template(
        'errors/error.html',
        status_code=e.code,
        message=get_error_message(e.code),
        description=e.description,
    ), e.code

@bp.app_errorhandler(500)
def internal_error(e):
    # To make sure database errors do not interfere with any potential
    # subsequent database accesses.
    db.session.rollback()
    return error_response(e)
