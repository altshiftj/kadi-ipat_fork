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
from functools import partial

from flask import abort
from flask_login import current_user
from flask_login import login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.core import internal_endpoint
from kadi.lib.api.utils import json_response
from kadi.modules.notifications.core import (
    dismiss_notification as _dismiss_notification,
)
from kadi.modules.notifications.models import Notification


api = partial(api.route, methods=["DELETE"])


@api("/notifications/<int:id>", v=None)
@login_required
@internal_endpoint
def dismiss_notification(id):
    """Dismiss the personal notification with the given ID.

    :status 204: Notification dismissed.
    """
    notification = Notification.query.get_or_404(id)
    if notification.user != current_user:
        abort(404)

    _dismiss_notification(notification, revoke_tasks=True)
    db.session.commit()

    return json_response(204)
