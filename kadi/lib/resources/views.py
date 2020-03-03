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
from kadi.modules.accounts.models import User
from kadi.modules.permissions.utils import add_role

from .utils import add_link


def add_links(model, relationship, resource_ids):
    """Convenience function to link multiple resources together.

    For use in view functions offering bulk operations (e.g. by using a form
    allowing multiple selections).

    Uses :func:`kadi.lib.resources.utils.add_link` but silently ignores any
    errors.

    :param model: The model of which the resources to append are instances of,
        one of :class:`.Record`, :class:`.Collection` or :class:`.Group`.
    :param relationship: The many-to-many relationship to append the new
        resources to. Should be an instance of
        ``sqlalchemy.orm.dynamic.AppenderBaseQuery``.
    :param resource_ids: A list of resource IDs that should be linked referring
        to instances of the given model.
    """
    resources = model.query.filter(
        model.id.in_(resource_ids),
        model.state == 'active',
    )

    for resource in resources:
        try:
            add_link(relationship, resource)
        except KadiPermissionError:
            pass


def add_roles(model, subject_ids, resource, role_name):
    """Covenience function to add an existing role to multiple users or groups.

    For use in view functions offering bulk operations (e.g. by using a form
    allowing multiple selections).

    Uses :func:`kadi.modules.permissions.utils.add_role` but silently ignores
    any errors.

    :param model: The model of the subject, one of :class:`.User` or
        :class:`.Group`.
    :param subject_ids: A list of subject IDs that the role should be added to.
    :param resource: The resource the role refers to, an instance of
        :class:`.Record`, :class:`.Collection` or :class:`.Group`.
    :param role_name: The name of the role to add.
    """
    subjects = model.query.filter(model.id.in_(subject_ids))
    for subject in subjects:
        if model != User or subject != resource.creator:
            try:
                add_role(
                    subject,
                    resource.__tablename__,
                    resource.id,
                    role_name,
                )
            except ValueError:
                pass
