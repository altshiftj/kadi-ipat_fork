from flask_login import current_user

from kadi.ext.db import db
from kadi.lib.api.utils import get_scopes
from kadi.lib.api.models import AccessToken, AccessTokenScope


def create_access_token(*, name, user=None, expires_at=None, token=None,
                        scopes=None):
    """Convenience function tc reate a new access token including its scopes.

    Uses :meth:`.AccessToken.create` to create the access token and also
    creates and links all given scopes.

    :param user: The user the access token belongs to.
    :param name: The name of the access token.
    :param expires_at: (optional) The xxpiration date of the access token.
    :param token: (optional) The actual token. Defaults to a token created by
        :meth:`.AccessToken.new_token`.
    :param scopes: (optional) List of scopes in the form of
        ``'<object>.<action>'``.
    :return: The created access token.
    """
    user = user if user is not None else current_user
    scopes = scopes if scopes is not None else []

    access_token = AccessToken.create(
        user=user,
        name=name,
        expires_at=expires_at,
        token=token,
    )
    db.session.flush()

    api_scopes = get_scopes()

    for scope in scopes:
        parts = scope.split('.', 1)
        if len(parts) != 2:
            continue

        object_name, action = parts

        if action in api_scopes.get(object_name, []):
            access_token_scope = AccessTokenScope.create(
                access_token=access_token,
                object=object_name,
                action=action,
            )

    return access_token
