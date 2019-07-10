from flask import g
from flask_login import current_user
from marshmallow import fields, post_load, pre_load, Schema
from marshmallow.validate import Length, OneOf, ValidationError

from .files import get_preview_type
from .models import File, Record
from kadi.lib.conversion import lower, strip
from kadi.lib.flask import url_for
from kadi.lib.schemas import (
    Extras,
    String,
    validate_identifier,
    validate_mimetype,
    ValidateUUID,
)
from kadi.modules.permissions.permissions import get_permitted_objects

class RecordSchema(Schema):
    _constraints = Record.Meta.constraints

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

    extras = Extras()

    visibility = fields.Str(
        required=True,
        validate=OneOf(_constraints['visibility']['values']),
    )

    created_at = fields.Date(dump_only=True)

    last_modified = fields.Date(dump_only=True)

    _links = fields.Method('generate_links')

    _actions = fields.Method('generate_actions')

    def __init__(self, *args, **kwargs):
        self.record = kwargs.pop('record', None)
        self.collection = kwargs.pop('collection', None)
        self.group = kwargs.pop('group', None)
        super().__init__(*args, **kwargs)

        self.permissions = {
            'users': [u.id for u in get_permitted_objects(
                      current_user, 'read', 'user')],
        }

    @pre_load
    def pre_load(self, data):
        if self.record:
            if data.get('identifier', None) is None:
                data['identifier'] = self.record.identifier
            if data.get('title', None) is None:
                data['title'] = self.record.title
            if data.get('visibility', None) is None:
                data['visibility'] = self.record.visibility

    @post_load
    def post_load(self, data):
        record = Record.query.filter_by(identifier=data['identifier']).first()
        if (record and (not self.record or
                self.record.identifier != record.identifier)):
            raise ValidationError('Identifier is already in use.')

    def generate_links(self, obj):
        links = {
            'self': url_for('api.get_record', id=obj.id),
            'files': url_for('api.get_files', id=obj.id),
            'collections': url_for('api.get_record_collections', id=obj.id),
            'groups': url_for('api.get_record_groups', id=obj.id),
            'user_roles': url_for('api.get_record_user_roles', id=obj.id),
            'group_roles': url_for('api.get_record_group_roles', id=obj.id),
        }

        if (current_user.id == obj.user_id or
                obj.user_id in self.permissions['users']):
            links['creator'] = url_for('api.get_user', id=obj.user_id)

        if g.internal_api_call:
            links['view'] = url_for(
                'records.view_record',
                 id=obj.id,
                _external=True,
            )

        return links

    def generate_actions(self, obj):
        actions = {
            'link_collection': url_for('api.add_record_collection', id=obj.id),
            'link_group': url_for('api.add_record_group', id=obj.id),
        }

        if self.collection:
            actions['remove_link'] = url_for(
                'api.remove_collection_record',
                collection_id=self.collection.id,
                record_id=obj.id,
            )

        if self.group:
            actions['remove_link'] = url_for(
                'api.remove_group_record',
                group_id=self.group.id,
                record_id=obj.id,
            )

        return actions

class FileSchema(Schema):
    _constraints = File.Meta.constraints

    id = String(
        required=True,
        validate=ValidateUUID(version=4),
    )

    name = String(
        required=True,
        filters=[strip],
        validate=Length(max=_constraints['name']['length']['max']),
    )

    mimetype = String(
        required=True,
        filters=[lower, strip],
        validate=[
            Length(max=_constraints['mimetype']['length']['max']),
            validate_mimetype,
        ]
    )

    description = String(
        validators=[Length(max=_constraints['description']['length']['max'])],
    )

    size = fields.Integer(dump_only=True)

    _links = fields.Method('generate_links')

    def __init__(self, record, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.record = record

    def generate_links(self, obj):
        links = {
            'self': url_for(
                'api.get_file',
                record_id=self.record.id,
                file_id=obj.id,
            ),
            'creator': url_for('api.get_user', id=obj.user_id),
            'record': url_for('api.get_record', id=obj.record_id),
            'download': url_for(
                'records.download_file',
                record_id=self.record.id,
                file_id=obj.id,
                _external=True,
            ),
        }

        if get_preview_type(obj):
            links['preview'] = url_for(
                'api.get_file_preview',
                record_id=self.record.id,
                file_id=obj.id,
            )

        if g.internal_api_call:
            links['view'] = url_for(
                'records.view_file',
                record_id=self.record.id,
                file_id=obj.id,
                _external=True,
            )

        return links
