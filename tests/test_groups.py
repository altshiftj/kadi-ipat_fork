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
# pylint: disable=missing-function-docstring
from kadi.lib.resources.utils import add_link
from kadi.modules.collections.models import Collection
from kadi.modules.groups.core import delete_group
from kadi.modules.groups.core import purge_group
from kadi.modules.groups.core import restore_group
from kadi.modules.groups.models import Group
from kadi.modules.permissions.utils import add_role
from kadi.modules.records.models import Record


def test_purge_group(db, new_resource, new_user, user_context):
    creator = new_user()
    test_user = new_user()
    user_context(creator)

    group = new_resource(Group, creator)
    record = new_resource(Record, creator)
    collection = new_resource(Collection, creator)

    add_link(group.records, record)
    add_link(group.collections, collection)
    add_role(test_user, "group", group.id, "member")

    # TODO: Also add an image to the group, once setting an image has been tested
    # separately

    db.session.commit()

    # Create some revisions.
    delete_group(group)
    db.session.commit()

    restore_group(group)
    db.session.commit()

    purge_group(group)
    db.session.commit()

    assert Group.query.get(group.id) is None
    assert record.groups.count() == 0
    assert collection.groups.count() == 0
    # Only the system role should remain.
    assert test_user.roles.count() == 1
