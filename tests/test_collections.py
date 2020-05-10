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
from kadi.modules.collections.core import delete_collection
from kadi.modules.collections.core import purge_collection
from kadi.modules.collections.core import restore_collection
from kadi.modules.collections.models import Collection
from kadi.modules.groups.models import Group
from kadi.modules.permissions.utils import add_role
from kadi.modules.records.models import Record


def test_purge_collection(db, new_resource, new_user, user_context):
    creator = new_user()
    test_user = new_user()
    user_context(creator)

    collection = new_resource(Collection, creator)
    record = new_resource(Record, creator)
    group = new_resource(Group, creator)

    add_link(collection.records, record)
    add_link(collection.groups, group)
    add_role(test_user, "collection", collection.id, "member")

    db.session.commit()

    # Create some revisions.
    delete_collection(collection)
    db.session.commit()

    restore_collection(collection)
    db.session.commit()

    purge_collection(collection)
    db.session.commit()

    assert Collection.query.get(collection.id) is None
    assert record.collections.count() == 0
    assert group.collections.count() == 0
    # Only the system role should remain.
    assert test_user.roles.count() == 1
