from marshmallow import fields

from kadi.lib.flask import url_for
from kadi.lib.schemas import KadiSchema

from .core import create_user_notification


class NotificationSchema(KadiSchema):
    """Schema to represent notifications.

    See :class:`.Notification`.
    """

    id = fields.Integer(dump_only=True)

    name = fields.Str(dump_only=True)

    created_at = fields.DateTime(dump_only=True)

    data = fields.Method('_generate_data')

    _links = fields.Method('_generate_links')

    _actions = fields.Method('_generate_actions')

    def _generate_data(self, obj):
        title, body = create_user_notification(obj)
        return {
            'title': title,
            'body': body,
        }

    def _generate_links(self, obj):
        links = {
            'self': url_for('api.get_notification', id=obj.id),
            'user': url_for('api.get_user', id=obj.user_id),
        }

        return links

    def _generate_actions(self, obj):
        actions = {
            'dismiss': url_for('api.dismiss_notification', id=obj.id)
        }

        return actions
