# pylint: disable=missing-function-docstring

from functools import partial

from flask import request
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response, scopes_required
from kadi.modules.settings.models import MetadataTemplate
from kadi.modules.settings.schemas import MetadataTemplateSchema


api = partial(api.route, methods=['POST'])


@api('/settings/metadata_templates')
@login_required
@scopes_required()
def new_metadata_template():
    schema = MetadataTemplateSchema(exclude=['id'])
    data = schema.load_or_400(request.get_json())

    template = MetadataTemplate.create(creator=current_user, **data)
    db.session.commit()

    template = MetadataTemplateSchema().dump(template)
    return json_response(201, template)
