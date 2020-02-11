# pylint: disable=missing-function-docstring

from functools import partial

from flask import abort
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.models import AccessToken
from kadi.lib.api.utils import json_response, scopes_required
from kadi.modules.settings.models import MetadataTemplate


api = partial(api.route, methods=['DELETE'])


@api('/settings/metadata_templates/<int:id>')
@login_required
@scopes_required()
def remove_metadata_template(id):
    template = MetadataTemplate.query.get_or_404(id)
    if template.creator != current_user:
        abort(404)

    db.session.delete(template)
    db.session.commit()

    return json_response(204)


@api('/settings/access_tokens/<int:id>')
@login_required
@scopes_required()
def remove_access_token(id):
    token = AccessToken.query.get_or_404(id)
    if token.user != current_user:
        abort(404)

    db.session.delete(token)
    db.session.commit()

    return json_response(204)
