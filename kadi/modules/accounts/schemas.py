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


from marshmallow import fields, post_dump

from kadi.lib.api.utils import is_internal_api_call
from kadi.lib.flask import url_for
from kadi.lib.schemas import KadiSchema


class IdentitySchema(KadiSchema):
    """Schema to represent identities.

    See :class:`.Identity`.
    """

    type = fields.Str(dump_only=True, data_key='identity_type')

    displayname = fields.Str(dump_only=True)

    username = fields.Str(dump_only=True)

    identity_name = fields.Method('_get_identity_name')

    email = fields.Method('_get_email')

    @post_dump
    def _post_dump(self, data, **kwargs):
        if 'email' in data and data['email'] is None:
            del data['email']

        return data

    def _get_identity_name(self, obj):
        return obj.Meta.identity_type['name']

    def _get_email(self, obj):
        if not obj.user.email_is_private:
            return obj.email

        return None


class UserSchema(KadiSchema):
    """Schema to represent users.

    See :class:`.User`.
    """

    id = fields.Integer(required=True)

    about = fields.Str(dump_only=True)

    created_at = fields.DateTime(dump_only=True)

    last_modified = fields.DateTime(dump_only=True)

    identity = fields.Nested(IdentitySchema, dump_only=True)

    _links = fields.Method('_generate_links')

    def _generate_links(self, obj):
        links = {
            'self': url_for('api.get_user', id=obj.id),
            'identities': url_for('api.get_user_identities', id=obj.id),
            'groups': url_for('api.get_user_groups', id=obj.id),
            'records': url_for('api.get_user_records', id=obj.id),
            'collections': url_for('api.get_user_collections', id=obj.id),
        }

        if obj.image_name:
            links['image'] = url_for('api.preview_user_image', id=obj.id)

        if is_internal_api_call():
            links['view'] = url_for(
                'accounts.view_user',
                 id=obj.id,
                _external=True,
            )

        return links
