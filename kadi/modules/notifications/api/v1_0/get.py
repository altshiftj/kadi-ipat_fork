from functools import partial

from flask import abort
from flask_login import current_user, login_required

from kadi.lib.api.blueprint import api
from kadi.lib.api.utils import json_response
from kadi.modules.notifications.models import Notification
from kadi.modules.notifications.schemas import NotificationSchema


api = partial(api.route, methods=['GET'])


@api('/notifications')
@login_required
def get_notifications():
    notifications = Notification.query \
        .filter(Notification.user == current_user) \
        .order_by(Notification.created_at)
    notifications = NotificationSchema(many=True).dump(notifications)
    return json_response(200, notifications)


@api('/notifications/<int:id>')
@login_required
def get_notification(id):
    notification = Notification.query.get_or_404(id)
    if notification.user != current_user:
        abort(404)

    notification = NotificationSchema().dump(notification)
    return json_response(200, notification)
