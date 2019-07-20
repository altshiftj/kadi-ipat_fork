from datetime import datetime

from flask import abort, request
from flask_login import LoginManager

from kadi.api.models import AccessToken
from kadi.ext.csrf import csrf
from kadi.ext.db import db
from kadi.modules.errors.util import json_error_response
from kadi.modules.users.models import User

login = LoginManager()

# Loads a user from the session.
@login.user_loader
def load_user(id):
    user = User.query.get(int(id))
    if user:
        user.last_seen = datetime.utcnow()
        db.session.commit()

    # Always use CSRF protection when using the session.
    if request.path.startswith('/api'):
        csrf.protect()

    return user

# Loads a user from a request.
@login.request_loader
def load_user_from_request(request):
    auth = request.headers.get('Authorization')
    if auth:
        auth_type, token = auth.split(None, 1)
        if auth_type == 'Bearer':
            access_token = AccessToken.filter_by_token(token).first()

            if access_token:
                if access_token.is_expired:
                    abort(json_error_response(
                        401,
                        description='Access Token has expired.',
                    ))
                else:
                    return User.query.get(access_token.user_id)

    return None

@login.unauthorized_handler
def unauthorized():
    abort(404)
