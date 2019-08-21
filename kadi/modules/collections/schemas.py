from flask import g
from marshmallow import fields, post_load
from marshmallow.exceptions import ValidationError
from marshmallow.validate import Length, OneOf

from .models import Collection
from kadi.lib.conversion import lower, strip
from kadi.lib.flask import g, url_for
from kadi.lib.schemas import (
    check_duplicate_identifier,
    KadiSchema,
    NonEmptyStr,
    validate_identifier,
)
from kadi.modules.accounts.schemas import UserSchema
from kadi.modules.accounts.users import get_permitted_users

class CollectionSchema(KadiSchema):
    _constraints = Collection.Meta.constraints

    id = fields.Integer(required=True)

    identifier = NonEmptyStr(
        required=True,
        filters=[lower, strip],
        validate=[
            Length(max=_constraints['identifier']['length']['max']),
            validate_identifier,
        ],
    )

    title = NonEmptyStr(
        required=True,
        filters=[strip],
        validate=Length(max=_constraints['title']['length']['max']),
    )

    visibility = fields.Str(
        required=True,
        validate=OneOf(_constraints['visibility']['values']),
    )

    description = fields.Str(
        validate=Length(max=_constraints['description']['length']['max']),
    )

    plain_description = fields.Str(dump_only=True)

    created_at = fields.Date(dump_only=True)

    last_modified = fields.Date(dump_only=True)

    state = fields.Str(dump_only=True)

    creator = fields.Method('generate_creator')

    _links = fields.Method('generate_links')

    _actions = fields.Method('generate_actions')

    def __init__(self, *args, collection=None, record=None, group=None,
                 **kwargs):
        super().__init__(*args, **kwargs)
        self.collection = collection
        self.record = record
        self.group = group
        self.permissions = [u.id for u in get_permitted_users()]

    @post_load
    def post_load(self, data):
        check_duplicate_identifier(data, Collection, self.collection)

    def generate_creator(self, obj):
        if obj.user_id in self.permissions:
            return UserSchema().dump(obj.creator).data
        raise ValidationError('')

    def generate_links(self, obj):
        links = {
            'self': url_for('api.get_collection', id=obj.id,),
            'records': url_for('api.get_collection_records', id=obj.id),
            'groups': url_for('api.get_collection_groups', id=obj.id),
            'user_roles': url_for('api.get_collection_user_roles', id=obj.id),
            'group_roles': url_for(
                'api.get_collection_group_roles',
                id=obj.id,
            ),
            'revisions': url_for('api.get_collection_revisions', id=obj.id),
        }

        if g.internal_api_call:
            links['view'] = url_for(
                'collections.view_collection',
                 id=obj.id,
                _external=True,
            )

        return links

    def generate_actions(self, obj):
        actions = {
            'edit': url_for('api.edit_collection', id=obj.id),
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
