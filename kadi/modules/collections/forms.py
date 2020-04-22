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


from flask_wtf import FlaskForm
from wtforms import SelectField, StringField, SubmitField
from wtforms.validators import DataRequired, Length

from kadi.lib.conversion import lower, normalize, strip
from kadi.lib.forms import (
    check_duplicate_identifier,
    DynamicMultiSelectField,
    LFTextAreaField,
    TagsField,
    validate_identifier,
)
from kadi.lib.tags.models import Tag

from .models import Collection


class BaseCollectionForm(FlaskForm):
    """Base form class for creating or updating collections."""

    title = StringField(
        'Title',
        filters=[strip, normalize],
        validators=[
            DataRequired(),
            Length(max=Collection.Meta.constraints['title']['length']['max']),
        ],
    )

    identifier = StringField(
        'Identifier',
        filters=[strip, lower],
        validators=[
            DataRequired(),
            Length(max=Collection.Meta.constraints
                       ['identifier']['length']['max']),
            validate_identifier,
        ],
        description='Unique identifier of this collection.',
    )

    description = LFTextAreaField(
        'Description',
        validators=[Length(max=Collection.Meta.constraints
                               ['description']['length']['max'])],
    )

    visibility = SelectField(
        'Visibility',
        choices=[(v, v.capitalize()) for v in
                 Collection.Meta.constraints['visibility']['values']],
        description=('Public visibility makes the content of this collection'
                     ' visible to every logged in user.')
    )

    tags = TagsField(
        'Tags',
        max_len=Tag.Meta.constraints['name']['length']['max'],
        description='Select from existing tags or create new ones.'
    )


class NewCollectionForm(BaseCollectionForm):
    """A form for use in creating new collections."""

    submit = SubmitField('Create Collection')

    def validate_identifier(self, identifier):
        # pylint: disable=missing-function-docstring
        check_duplicate_identifier(identifier, Collection)


class EditCollectionForm(BaseCollectionForm):
    """A form for use in editing existing collections.

    :param collection: The collection to edit, used for prefilling the form.
    """

    def __init__(self, collection, *args, **kwargs):
        self.collection = collection
        super().__init__(*args, obj=collection, **kwargs)
        if not self.is_submitted():
            # Prepopulate the tags field using the tag names.
            self._fields['tags'].data = [tag.name for tag in
                                         collection.tags.order_by('name')]

    submit = SubmitField('Save changes')

    def validate_identifier(self, identifier):
        # pylint: disable=missing-function-docstring
        check_duplicate_identifier(identifier, Collection, self.collection)


class LinkObjectsForm(FlaskForm):
    """A form for use in linking collections with records or groups."""

    records = DynamicMultiSelectField(
        'Records',
        coerce=int,
    )

    groups = DynamicMultiSelectField(
        'Groups',
        coerce=int,
    )

    submit = SubmitField('Link resources')

    def validate(self, extra_validators=None):
        success = super().validate(extra_validators=extra_validators)

        if success and (self.records.data or self.groups.data):
            return True

        return False


class AddPermissionsForm(FlaskForm):
    """A form for use in adding user or group roles to a collection."""

    users = DynamicMultiSelectField(
        'Users',
        coerce=int,
    )

    groups = DynamicMultiSelectField(
        'Groups',
        coerce=int,
    )

    role = SelectField(
        'Role',
        choices=[(r, r.capitalize())
                 for r, _ in Collection.Meta.permissions['roles']],
    )

    submit = SubmitField('Add permissions')

    def validate(self, extra_validators=None):
        success = super().validate(extra_validators=extra_validators)

        if success and (self.users.data or self.groups.data):
            return True

        return False
