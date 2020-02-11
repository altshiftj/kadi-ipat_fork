# pylint: disable=missing-function-docstring

from functools import partial

from flask import abort, request
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response, scopes_required
from kadi.lib.db import update_object
from kadi.modules.settings.models import MetadataTemplate
from kadi.modules.settings.schemas import MetadataTemplateSchema


api = partial(api.route, methods=['PATCH'])


@api('/settings/metadata_templates/<int:id>')
@login_required
@scopes_required()
def edit_metadata_template(id):
    template = MetadataTemplate.query.get_or_404(id)
    if template.creator != current_user:
        abort(404)

    schema = MetadataTemplateSchema(partial=True)
    data = schema.load_or_400(request.get_json())

    update_object(template, **data)
    db.session.commit()

    schema = MetadataTemplateSchema()
    template = schema.dump(template)

    return json_response(200, template)
