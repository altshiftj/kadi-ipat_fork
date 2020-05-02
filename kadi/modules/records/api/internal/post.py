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
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import internal_endpoint
from kadi.lib.api.utils import json_response
from kadi.modules.errors.utils import json_error_response
from kadi.modules.records.core import restore_record as _restore_record
from kadi.modules.records.models import Record
from kadi.modules.records.schemas import RecordSchema
from kadi.modules.records.tasks import start_purge_record_task


api = partial(api.route, methods=['POST'])


@api('/records/<int:id>/restore', v=None)
@login_required
@internal_endpoint
def restore_record(id):
    record = Record.query.get_or_404(id)

    if record.state != 'deleted' or current_user != record.creator:
        abort(404)

    _restore_record(record)
    db.session.commit()

    schema = RecordSchema()
    record = schema.dump(record)

    return json_response(200, record)


@api('/records/<int:id>/purge', v=None)
@login_required
@internal_endpoint
def purge_record(id):
    record = Record.query.get_or_404(id)

    if record.state != 'deleted' or current_user != record.creator:
        abort(404)

    # In case it takes longer to actually purge the record, this way it will
    # not show up as a deleted resource anymore.
    record.state = 'purged'

    if not start_purge_record_task(record):
        return json_error_response(
            503,
            description='Error starting purge record task.',
        )

    db.session.commit()
    return json_response(202)
