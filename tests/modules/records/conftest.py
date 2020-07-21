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
import pytest

from kadi.lib.tasks.models import Task
from kadi.modules.records.uploads import merge_chunks


@pytest.fixture(autouse=True)
def _merge_chunks_task(monkeypatch, db):
    """Fixture to patch the task "kadi.records.merge_chunks".

    Will simulate the code the actual Celery task would run. The function to lanch the
    task will be patched in all relevant modules where it is used.

    Executed automatically for each test.
    """

    def _start_merge_chunks_task(upload, user):
        task = Task.create(
            name="kadi.records.merge_chunks",
            creator=user,
            args=[str(upload.id)],
            state="running",
        )

        file = merge_chunks(upload)

        task.state = "success"
        task.result = {"file": str(file.id)}
        db.session.commit()

        return task

    monkeypatch.setattr(
        "kadi.modules.records.api.v1_0.post.start_merge_chunks_task",
        _start_merge_chunks_task,
    )
