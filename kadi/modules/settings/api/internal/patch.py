# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# pylint: disable=missing-function-docstring
from functools import partial

from flask import abort
from flask import request
from flask_login import current_user
from flask_login import login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import internal_endpoint
from kadi.lib.api.utils import json_response
from kadi.lib.db import update_object
from kadi.modules.settings.models import MetadataTemplate
from kadi.modules.settings.schemas import MetadataTemplateSchema


api = partial(api.route, methods=["PATCH"])


@api("/settings/metadata_templates/<int:id>", v=None)
@login_required
@internal_endpoint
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
