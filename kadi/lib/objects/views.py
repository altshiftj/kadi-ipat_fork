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


from kadi.lib.exceptions import KadiPermissionError
from kadi.lib.objects.utils import add_link
from kadi.modules.accounts.models import User
from kadi.modules.permissions.utils import add_role


def add_links(model, relationship, object_ids):
    """Convenience function to link multiple objects together.

    For use in view functions offering bulk operations (e.g. by using a form
    allowing multiple selections).

    Uses :func:`kadi.lib.objects.utils.add_link` but silently ignores any
    errors.

    :param model: The model of which the object's to append are instances of,
        one of :class:`.Record`, :class:`.Collection` or :class:`.Group`.
    :param relationship: The many-to-many relationship to append the new object
        to. Should be an instance of
        ``sqlalchemy.orm.dynamic.AppenderBaseQuery``.
    :param object_ids: A list of object IDs that should be linked referring to
        instances of the given model.
    """
    objects = model.query.filter(
        model.id.in_(object_ids),
        model.state == 'active',
    )

    for obj in objects:
        try:
            add_link(relationship, obj)
        except KadiPermissionError:
            pass


def add_roles(model, subject_ids, obj, role_name):
    """Covenience function to add an existing role to multiple users or groups.

    For use in view functions offering bulk operations (e.g. by using a form
    allowing multiple selections).

    Uses :func:`kadi.modules.permissions.utils.add_role` but silently ignores
    any errors.

    :param model: The model of the subject, one of :class:`.User` or
        :class:`.Group`.
    :param subject_ids: A list of subject IDs that the role should be added to.
    :param obj: The object the role refers to, an instance of :class:`.Record`,
        :class:`.Collection` or :class:`.Group`.
    :param role_name: The name of the role to add.
    """
    subjects = model.query.filter(model.id.in_(subject_ids))
    for subject in subjects:
        if model != User or subject != obj.creator:
            try:
                add_role(subject, obj.__tablename__, obj.id, role_name)
            except ValueError:
                pass
