from functools import partial

from flask import abort
from flask_login import current_user, login_required

from kadi.ext.db import db
from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response
from kadi.modules.notifications.core import (
    dismiss_notification as _dismiss_notification,
)
from kadi.modules.notifications.models import Notification


api = partial(api.route, methods=['DELETE'])


@api('/notifications/<int:id>')
@login_required
def dismiss_notification(id):
    """Dismiss the personal notification with the given ID.

    :status 204: Notification dismissed.
    """
    notification = Notification.query.get(id)
    if notification.user != current_user:
        abort(404)

    _dismiss_notification(notification, revoke_tasks=True)
    db.session.commit()

    return json_response(204)
