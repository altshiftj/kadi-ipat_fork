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

from flask import request
from flask_login import current_user
from flask_login import login_required

from kadi.lib.api.blueprint import api
from kadi.lib.api.core import internal_endpoint
from kadi.lib.api.core import json_response
from kadi.lib.resources.api import get_selected_resources
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.records.models import Record


api = partial(api.route, methods=["GET"])


@api("/records/select", v=None)
@login_required
@internal_endpoint
def select_records():
    """Search records in a dynamic selections.

    See :func:`kadi.lib.resources.api.get_selected_resources`.
    """
    return get_selected_resources(Record)


@api("/records/select/types", v=None)
@login_required
@internal_endpoint
def select_record_types():
    """Search record types in a dynamic selections.

    Similar to :func:`kadi.lib.resources.api.get_selected_resources` but specifically
    for record types. Does not support the ``action`` and ``exclude`` query parameters.
    """
    page = request.args.get("page", 1, type=int)
    term = request.args.get("term", "")

    record_types = (
        get_permitted_objects(current_user, "read", "record")
        .filter(
            Record.state == "active",
            Record.type != None,
            Record.type.ilike(f"%{term}%"),
        )
        .with_entities(Record.type)
        .distinct()
        .order_by(Record.type)
        .paginate(page, 10, False)
    )

    data = {"results": [], "pagination": {"more": record_types.has_next}}
    record_types = [record_type[0] for record_type in record_types.items]

    for record_type in record_types:
        data["results"].append({"id": record_type, "text": record_type})

    return json_response(200, data)
