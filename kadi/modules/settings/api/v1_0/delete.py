from functools import partial

from flask import abort
from flask_login import current_user, login_required

from kadi.api.util import json_response
from kadi.ext.db import db
from kadi.api.blueprint import api
from kadi.api.models import AccessToken

api = partial(api.route, methods=['DELETE'])

@api('/settings/access_tokens/<int:id>')
@login_required
def remove_access_token(id):
    token = AccessToken.query.get_or_404(id)
    if token.user != current_user:
        abort(404)

    db.session.delete(token)
    db.session.commit()
    return json_response(204)
