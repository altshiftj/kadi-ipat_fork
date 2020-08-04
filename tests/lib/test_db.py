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
from kadi.lib.resources.utils import add_link
from kadi.lib.resources.utils import remove_link


def test_timestamp_mixin(db, dummy_collection, dummy_record, dummy_user):
    """Test if timestamps of database objects update correctly."""

    # Check if the timestamp gets updated when setting the state to deleted.
    prev_timestamp = dummy_record.last_modified
    dummy_record.state = "deleted"
    db.session.commit()

    assert dummy_record.last_modified != prev_timestamp

    # Check if the timestamp stays unchanged when the state is set to deleted.
    prev_timestamp = dummy_record.last_modified
    dummy_record.identifier = "test"
    db.session.commit()

    assert dummy_record.last_modified == prev_timestamp

    # Check if the timestamp gets updated again when setting the state to active.
    prev_timestamp = dummy_record.last_modified
    dummy_record.state = "active"
    db.session.commit()

    assert dummy_record.last_modified != prev_timestamp

    # Check if the timestamp gets updated when modifying a relationship.
    prev_timestamp = dummy_record.last_modified
    add_link(dummy_record.collections, dummy_collection, user=dummy_user)
    db.session.commit()

    assert dummy_record.last_modified != prev_timestamp

    # Check if the timestamp stays unchanged when modifying a relationship with a
    # deleted resource.
    prev_timestamp = dummy_record.last_modified
    dummy_collection.state = "deleted"
    remove_link(dummy_record.collections, dummy_collection, user=dummy_user)
    db.session.commit()

    assert dummy_record.last_modified == prev_timestamp
