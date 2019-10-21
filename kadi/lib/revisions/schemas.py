from collections import OrderedDict

from flask import g
from marshmallow import fields, post_dump

from .utils import get_revision_columns
from kadi.lib.flask import url_for
from kadi.lib.schemas import KadiSchema
from kadi.modules.accounts.schemas import UserSchema
from kadi.modules.accounts.users import get_permitted_users


class RevisionSchema(KadiSchema):
    timestamp = fields.DateTime(dump_only=True)

    transaction_type = fields.String(dump_only=True)

    user = fields.Nested(UserSchema, dump_only=True)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.permitted_users = [u.id for u in get_permitted_users()]

    @post_dump
    def post_dump(self, data, **kwargs):
        if 'user' in data and data['user']['id'] not in self.permitted_users:
            del data['user']
        return data


class ObjectRevisionSchema(KadiSchema):
    id = fields.Integer(dump_only=True)

    revision = fields.Nested(RevisionSchema, dump_only=True)

    object_id = fields.Method('generate_object_id')

    data = fields.Method('generate_data')

    diff = fields.Method('generate_diff')

    _links = fields.Method('generate_links')

    def __init__(self, schema=None, api_endpoint=None, view_endpoint=None,
                 endpoint_args=None, object_url=None, **kwargs):
        super().__init__(**kwargs)
        self.schema = schema
        self.api_endpoint = api_endpoint
        self.view_endpoint = view_endpoint
        self.endpoint_args = endpoint_args if endpoint_args is not None else {}
        self.object_url = object_url

    @post_dump
    def post_dump(self, data, **kwargs):
        if 'data' in data and data['data'] is None:
            del data['data']
        if 'diff' in data and data['diff'] is None:
            del data['diff']
        if '_links' in data and data['_links'] is None:
            del data['_links']
        return data

    def generate_object_id(self, obj):
        return getattr(obj, obj._model_class.__tablename__ + '_id')

    def generate_data(self, obj):
        if self.schema:
            cols, rels = get_revision_columns(obj._model_class)
            data = self.schema(only=cols + [rel[0] for rel in rels]).dump(obj)
            return data

        return None

    def _ordered_rel_keys(self, obj, rel):
        """Order the keys of JSON columns.

        Necessary to always get predictable (and therefore comparable) results.
        """
        values = getattr(obj, rel)

        if isinstance(values, list):
            data = []
            for value in values:
                data.append(OrderedDict(sorted(value.items())))
            return data

        return OrderedDict(sorted(values.items()))

    def generate_diff(self, obj):
        if self.schema:
            cols, rels = get_revision_columns(obj._model_class)
            schema = self.schema(only=cols + [rel[0] for rel in rels])

            data = schema.dump(obj)
            prev_data = schema.dump(obj.parent) if obj.parent else {}

            diff = {}
            for key, value in data.items():
                prev_value = prev_data.get(key)

                # Now that everything is a string, just do a simple string
                # comparison.
                if value != prev_value:
                    diff[key] = {
                        'new': value,
                        'prev': prev_value,
                    }

            return diff

        return None

    def generate_links(self, obj):
        if (self.api_endpoint or (g.internal_api_call
                and (self.view_endpoint or self.object_url))):
            links = {}

            if self.api_endpoint:
                links['self'] = url_for(
                    self.api_endpoint,
                    revision_id=obj.id,
                    **self.endpoint_args,
                )

            if g.internal_api_call:
                if self.view_endpoint:
                    links['view'] = url_for(
                        self.view_endpoint,
                        revision_id=obj.id,
                        _external=True,
                        **self.endpoint_args,
                    )

                if self.object_url:
                    links['view_object'] = self.object_url

            return links
        return None
