from functools import partial

from flask_login import current_user, login_required

from kadi.api.blueprint import api
from kadi.api.models import AccessToken
from kadi.api.schemas import AccessTokenSchema
from kadi.api.util import json_response

api = partial(api.route, methods=['GET'])

@api('/settings/access_tokens')
@login_required
def get_access_tokens():
    tokens = AccessToken.query \
        .filter_by(user=current_user) \
        .order_by(AccessToken.created_at)

    tokens = AccessTokenSchema(many=True).dump(tokens).data
    return json_response(200, tokens)
