from flask import g
from flask_login import current_user
from marshmallow import fields, post_load, pre_load, Schema
from marshmallow.validate import Length, OneOf, ValidationError

from .models import Collection
from kadi.lib.conversion import lower, strip
from kadi.lib.flask import g, url_for
from kadi.lib.schemas import String, validate_identifier
from kadi.modules.permissions.permissions import get_permitted_objects

class CollectionSchema(Schema):
    _constraints = Collection.Meta.constraints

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
        self.collection = kwargs.pop('collection', None)
        self.record = kwargs.pop('record', None)
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)

        self.permissions = {
            'users': [u.id for u in get_permitted_objects(
                      current_user, 'read', 'user')],
        }

    @pre_load
    def pre_load(self, data):
        if self.collection:
            if data.get('identifier', None) is None:
                data['identifier'] = self.collection.identifier
            if data.get('title', None) is None:
                data['title'] = self.collection.title
            if data.get('visibility', None) is None:
                data['visibility'] = self.collection.visibility

    @post_load
    def post_load(self, data):
        collection = Collection.query.filter_by(
            identifier=data['identifier']).first()
        if (collection and (not self.collection or
                self.collection.identifier != collection.identifier)):
            raise ValidationError('Identifier is already in use.')

    def generate_links(self, obj):
        links = {
            'self': url_for('api.get_collection', id=obj.id,),
            'records': url_for('api.get_collection_records', id=obj.id),
            'groups': url_for('api.get_collection_groups', id=obj.id),
            'user_roles': url_for('api.get_collection_user_roles', id=obj.id),
            'group_roles': url_for('api.get_collection_group_roles', id=obj.id),
        }

        if (current_user.id == obj.user_id or
                obj.user_id in self.permissions['users']):
            links['creator'] = url_for('api.get_user', id=obj.user_id)

        if g.internal_api_call:
            links['view'] = url_for(
                'collections.view_collection',
                 id=obj.id,
                _external=True,
            )

        return links

    def generate_actions(self, obj):
        actions = {
            'link_record': url_for('api.add_collection_record', id=obj.id),
            'link_group': url_for('api.add_collection_group', id=obj.id),
        }

        if self.record:
            actions['remove_link'] = url_for(
                'api.remove_record_collection',
                record_id=self.record.id,
                collection_id=obj.id,
            )

        if self.group:
            actions['remove_link'] = url_for(
                'api.remove_group_collection',
                group_id=self.group.id,
                collection_id=obj.id,
            )

        return actions
