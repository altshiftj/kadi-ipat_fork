from functools import partial

from flask import abort
from flask_login import current_user, login_required

from kadi.api.blueprint import api
from kadi.api.utils import json_response
from kadi.ext.db import db
from kadi.modules.notifications.models import Notification
from kadi.modules.notifications.notifications import (
    dismiss_notification as _dismiss_notification,
)


api = partial(api.route, methods=['DELETE'])


@api('/notifications/<int:id>')
@login_required
def dismiss_notification(id):
    notification = Notification.query.get(id)
    if notification.user != current_user:
        abort(404)

    _dismiss_notification(notification)
    db.session.commit()
    return json_response(204)
