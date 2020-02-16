# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


from marshmallow import fields, post_load
from marshmallow.validate import Length, OneOf

from kadi.lib.api.utils import is_internal_api_call
from kadi.lib.conversion import lower, normalize, strip
from kadi.lib.flask import url_for
from kadi.lib.schemas import (
    check_duplicate_identifier,
    KadiSchema,
    NonEmptyStr,
    SortedPluck,
    validate_identifier,
)
from kadi.lib.tags.schemas import TagSchema
from kadi.modules.accounts.schemas import UserSchema

from .models import Collection


class CollectionSchema(KadiSchema):
    """Schema to represent collections.

    See :class:`.Collection`.
    """

    id = fields.Integer(required=True)

    identifier = NonEmptyStr(
        required=True,
        filters=[lower, strip],
        validate=[
            Length(max=Collection.Meta.constraints
                       ['identifier']['length']['max']),
            validate_identifier,
        ],
    )

    title = NonEmptyStr(
        required=True,
        filters=[strip, normalize],
        validate=Length(max=Collection.Meta.constraints
                            ['title']['length']['max']),
    )

    description = fields.Str(
        validate=Length(max=Collection.Meta.constraints
                            ['description']['length']['max']),
    )

    visibility = fields.Str(
        validate=OneOf(Collection.Meta.constraints['visibility']['values']),
    )

    tags = SortedPluck(TagSchema, 'name', many=True)

    plain_description = fields.Str(dump_only=True)

    created_at = fields.DateTime(dump_only=True)

    last_modified = fields.DateTime(dump_only=True)

    state = fields.Str(dump_only=True)

    creator = fields.Nested(UserSchema, dump_only=True)

    _links = fields.Method('_generate_links')

    _actions = fields.Method('_generate_actions')

    def __init__(self, collection=None, record=None, group=None, **kwargs):
        super().__init__(**kwargs)
        self.collection = collection
        self.record = record
        self.group = group

    @post_load
    def _post_load(self, data, **kwargs):
        check_duplicate_identifier(data, Collection, self.collection)
        return data

    def _generate_links(self, obj):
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

        if is_internal_api_call():
            links['view'] = url_for(
                'collections.view_collection',
                 id=obj.id,
                _external=True,
            )

        return links

    def _generate_actions(self, obj):
        actions = {
            'edit': url_for('api.edit_collection', id=obj.id),
            'delete': url_for('api.delete_collection', id=obj.id),
            'link_record': url_for('api.add_collection_record', id=obj.id),
            'link_group': url_for('api.add_collection_group', id=obj.id),
            'add_user_role': url_for(
                'api.add_collection_user_role',
                id=obj.id,
            ),
            'add_group_role': url_for(
                'api.add_collection_group_role',
                id=obj.id,
            ),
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
