from flask_login import current_user

from kadi.ext.db import db
from kadi.lib.api.models import AccessToken, AccessTokenScope
from kadi.modules.permissions.utils import get_permission_scopes


def create_access_token(*, name, user=None, expires_at=None, token=None,
                        scopes=None):
    """Create a new access token including its scopes.

    :param user: User the access token belongs to.
    :param name: Name of the access token.
    :param expires_at: (optional) Expiration date of the access token.
    :param token: (optional) The actual token. Defaults to a token created by
        :meth:`.AccessToken.new_token`.
    :param scopes: (optional) List of scopes in the form of
        ``'<object>.<action>'``.
    :return: New AccessToken instance.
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

    for scope in scopes:
        parts = scope.split('.', 1)
        if len(parts) != 2:
            continue

        tablename, action = parts
        permission_scopes = get_permission_scopes(tablename)

        if action in permission_scopes:
            access_token_scope = AccessTokenScope.create(
                access_token=access_token,
                object=tablename,
                action=action,
            )

    return access_token
