from marshmallow import fields, post_dump, post_load
from marshmallow.validate import Length, OneOf

from .models import Group
from kadi.lib.api.utils import is_internal_api_call
from kadi.lib.conversion import lower, normalize, strip
from kadi.lib.flask import url_for
from kadi.lib.schemas import (
    check_duplicate_identifier,
    KadiSchema,
    NonEmptyStr,
    validate_identifier,
)
from kadi.modules.accounts.schemas import UserSchema
from kadi.modules.accounts.users import get_permitted_users


class GroupSchema(KadiSchema):
    """Schema to represent groups.

    See :class:`.Group`.
    """

    id = fields.Integer(required=True)

    identifier = NonEmptyStr(
        required=True,
        filters=[lower, strip],
        validate=[
            Length(max=Group.Meta.constraints['identifier']['length']['max']),
            validate_identifier,
        ],
    )

    title = NonEmptyStr(
        required=True,
        filters=[strip, normalize],
        validate=Length(max=Group.Meta.constraints['title']['length']['max']),
    )

    description = fields.Str(
        validate=Length(max=Group.Meta.constraints
                            ['description']['length']['max']),
    )

    visibility = fields.Str(
        validate=OneOf(Group.Meta.constraints['visibility']['values']),
    )

    plain_description = fields.Str(dump_only=True)

    created_at = fields.DateTime(dump_only=True)

    last_modified = fields.DateTime(dump_only=True)

    state = fields.Str(dump_only=True)

    creator = fields.Nested(UserSchema, dump_only=True)

    _links = fields.Method('_generate_links')

    _actions = fields.Method('_generate_actions')

    def __init__(self, group=None, record=None, collection=None, **kwargs):
        super().__init__(**kwargs)
        self.group = group
        self.record = record
        self.collection = collection
        self.permitted_users = [u.id for u in get_permitted_users()]

    @post_load
    def _post_load(self, data, **kwargs):
        check_duplicate_identifier(data, Group, self.group)
        return data

    @post_dump
    def _post_dump(self, data, **kwargs):
        if ('creator' in data and data['creator']['id']
                not in self.permitted_users):
            del data['creator']
        return data

    def _generate_links(self, obj):
        links = {
            'self': url_for('api.get_group', id=obj.id),
            'records': url_for('api.get_group_records', id=obj.id),
            'collections': url_for('api.get_group_collections', id=obj.id),
            'members': url_for('api.get_group_members', id=obj.id),
            'revisions': url_for('api.get_group_revisions', id=obj.id),
        }

        if obj.image_name:
            links['image'] = url_for('api.preview_group_image', id=obj.id)

        if is_internal_api_call():
            links['view'] = url_for(
                'groups.view_group',
                 id=obj.id,
                _external=True,
            )

        return links

    def _generate_actions(self, obj):
        actions = {
            'edit': url_for('api.edit_group', id=obj.id),
            'delete': url_for('api.delete_group', id=obj.id),
            'link_record': url_for('api.add_group_record', id=obj.id),
            'link_collection': url_for('api.add_group_collection', id=obj.id),
            'add_member': url_for('api.add_group_member', id=obj.id),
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
