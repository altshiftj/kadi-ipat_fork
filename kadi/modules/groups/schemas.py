from flask import g
from flask_login import current_user
from marshmallow import fields, post_load, pre_load, Schema
from marshmallow.validate import Length, OneOf, ValidationError

from kadi.lib.conversion import lower, strip
from kadi.lib.flask import url_for
from kadi.lib.schemas import String, validate_identifier
from kadi.modules.groups.models import Group
from kadi.modules.permissions.permissions import get_permitted_objects

class GroupSchema(Schema):
    _constraints = Group.Meta.constraints

    id = fields.Integer(required=True)

    identifier = String(
        required=True,
        filters=[lower, strip],
        validate=[
            Length(max=_constraints['identifier']['length']['max']),
            validate_identifier,
        ],
    )

    title = String(
        required=True,
        filters=[strip],
        validate=Length(max=_constraints['title']['length']['max']),
    )

    description = String(
        validate=Length(max=_constraints['description']['length']['max']),
    )

    visibility = fields.Str(
        required=True,
        validate=OneOf(_constraints['visibility']['values']),
    )

    created_at = fields.Date(dump_only=True)

    last_modified = fields.Date(dump_only=True)

    _links = fields.Method('generate_links')

    _actions = fields.Method('generate_actions')

    def __init__(self, *args, **kwargs):
        self.group = kwargs.pop('group', None)
        self.record = kwargs.pop('record', None)
        self.collection = kwargs.pop('collection', None)
        super().__init__(*args, **kwargs)

        self.permissions = {
            'users': [u.id for u in get_permitted_objects(
                      current_user, 'read', 'user')],
        }

    @pre_load
    def pre_load(self, data):
        if self.group:
            if data.get('identifier', None) is None:
                data['identifier'] = self.group.identifier
            if data.get('title', None) is None:
                data['title'] = self.group.title
            if data.get('visibility', None) is None:
                data['visibility'] = self.group.visibility

    @post_load
    def post_load(self, data):
        group = Group.query.filter_by(identifier=data['identifier']).first()
        if (group and (not self.group or
                self.group.identifier != group.identifier)):
            raise ValidationError('Identifier is already in use.')

    def generate_links(self, obj):
        links = {
            'self': url_for('api.get_group', id=obj.id),
            'records': url_for('api.get_group_records', id=obj.id),
            'collections': url_for('api.get_group_collections', id=obj.id),
            'members': url_for('api.get_group_members', id=obj.id),
        }

        if (current_user.id == obj.user_id or
                obj.user_id in self.permissions['users']):
            links['creator'] = url_for('api.get_user', id=obj.user_id)

        if obj.image_name:
            links['image'] = url_for(
                'groups.group_image',
                id=obj.id,
                _external=True,
            )

        if g.internal_api_call:
            links['view'] = url_for(
                'groups.view_group',
                 id=obj.id,
                _external=True,
            )

        return links

    def generate_actions(self, obj):
        actions = {
            'link_record': url_for('api.add_group_record', id=obj.id),
            'link_collection': url_for('api.add_group_collection', id=obj.id),
        }

        if self.record:
            actions['remove_link'] = url_for(
                'api.remove_record_group',
                record_id=self.record.id,
                group_id=obj.id,
            )

        if self.collection:
            actions['remove_link'] = url_for(
                'api.remove_collection_group',
                collection_id=self.collection.id,
                group_id=obj.id,
            )

        return actions
