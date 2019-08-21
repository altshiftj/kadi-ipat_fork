from functools import partial

from flask import abort
from flask_login import current_user, login_required

from kadi.api.blueprint import api
from kadi.api.utils import json_response
from kadi.ext.db import db
from kadi.modules.settings.models import MetadataTemplate
from kadi.modules.settings.schemas import MetadataTemplateSchema

api = partial(api.route, methods=['PATCH'])

@api('/settings/metadata_templates/<int:id>')
@login_required
def edit_metadata_template(id):
    template = MetadataTemplate.query.get_or_404(id)
    if template.creator != current_user:
        abort(404)

    schema = MetadataTemplateSchema(
        exclude=['id'],
        required=[],
    )

    for key, value in data.items():
        setattr(template, key, value)
    db.session.commit()

    template = MetadataTemplateSchema().dump(template).data
    return json_response(200, template)
