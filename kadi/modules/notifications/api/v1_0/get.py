from functools import partial

from flask import abort, jsonify
from flask_login import current_user, login_required

from kadi.api.blueprint import api
from kadi.modules.notifications.models import Notification
from kadi.modules.notifications.schemas import NotificationSchema
from kadi.modules.notifications.notifications import create_user_notification

api = partial(api.route, methods=['GET'])

@api('/notifications')
@login_required
def get_notifications():
    notifications = Notification.query \
        .filter(Notification.user == current_user) \
        .order_by(Notification.created_at)
    notifications = NotificationSchema(many=True).dump(notifications).data
    return jsonify(notifications), 200

@api('/notifications/<int:id>')
@login_required
def get_notification(id):
    notification = Notification.query.get_or_404(id)
    if notification.user != current_user:
        abort(404)

    notification = NotificationSchema().dump(notification).data
    return jsonify(notification), 200
