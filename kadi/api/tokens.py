from os import urandom

from flask_login import current_user

from .models import AccessToken
from kadi.ext.db import db
from kadi.lib.auth import new_access_token

def create_access_token(user=None, name=None, expires_at=None, token=None):
    user = user if user is not None else current_user

    access_token = AccessToken(
        user=user,
        name=name,
        expires_at=expires_at,
    )

    token = token if token is not None else new_access_token()
    access_token.set_token(token)

    db.session.add(access_token)
    db.session.commit()

    return access_token
