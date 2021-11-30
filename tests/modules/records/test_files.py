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
import os
import zipfile
from io import BytesIO

from kadi.lib.storage.local import LocalStorage
from kadi.modules.records.files import delete_file
from kadi.modules.records.files import get_custom_mimetype
from kadi.modules.records.files import get_permitted_files
from kadi.modules.records.files import open_file
from kadi.modules.records.files import package_files
from kadi.modules.records.files import remove_files
from kadi.modules.records.files import remove_temporary_files
from kadi.modules.records.files import update_file
from kadi.modules.records.models import File
from kadi.modules.records.models import TemporaryFile
from kadi.modules.records.models import Upload
from kadi.modules.records.uploads import save_chunk


def test_update_file(dummy_file, dummy_record, user_context):
    """Test if updating files works correctly."""
    prev_timestamp = dummy_record.last_modified

    with user_context():
        update_file(dummy_file, name="test.txt")

        assert dummy_file.name == "test.txt"
        assert dummy_file.revisions.count() == 2
        assert dummy_record.last_modified != prev_timestamp


def test_delete_file(dummy_file, dummy_record, new_upload, user_context):
    """Test if deleting files works correctly."""
    prev_timestamp = dummy_record.last_modified
    upload = new_upload(file=dummy_file)

    with user_context():
        delete_file(dummy_file)

        assert dummy_file.state == "inactive"
        assert dummy_file.revisions.count() == 2
        assert dummy_record.last_modified != prev_timestamp
        assert upload.state == "inactive"


def test_remove_files(tmp_path, db, new_file, new_upload, patch_local_storage_path):
    """Test if removing files works correctly."""
    patch_local_storage_path(tmp_path)

    file_data = 10 * b"x"

    file = new_file()
    upload = new_upload(file=file, size=len(file_data))
    save_chunk(
        upload=upload, file_object=BytesIO(file_data), index=0, size=len(file_data)
    )
    db.session.commit()

    remove_files(file, delete_from_db=False)
    db.session.commit()

    assert file.state == "deleted"
    assert file.revisions.count() == 1
    assert not Upload.query.all()
    assert not os.listdir(tmp_path)

    remove_files(file, delete_from_db=True)
    db.session.commit()

    assert not File.query.all()


def test_open_file(dummy_file, dummy_image, patch_local_storage_path, tmp_path):
    """Test if opening files works correctly."""
    patch_local_storage_path(tmp_path)

    with open_file(dummy_file) as f:
        assert f.read() == dummy_image.getvalue()


def test_get_custom_mimetype(tmp_path, new_file, patch_local_storage_path):
    """Test if determining custom MIME types works correctly.

    Based on the builtin custom MIME types.
    """
    patch_local_storage_path(tmp_path)

    file = new_file(file_data=b'{"nodes":[], "connections":[]}')
    assert get_custom_mimetype(file) == "application/x-flow+json"

    file = new_file(
        file_data=b"""
        <program name="test">
            <param name="test" type="test"></param>
        </program>
        """
    )
    assert get_custom_mimetype(file) == "application/x-tool+xml"


def test_package_files(
    dummy_file, dummy_record, dummy_user, tmp_path, patch_local_storage_path
):
    """Test if packaging files works correctly."""
    patch_local_storage_path(tmp_path)
    temporary_file = package_files(dummy_record, dummy_user)
    filepath = LocalStorage(root_directory=tmp_path).create_filepath(
        str(temporary_file.id)
    )

    with zipfile.ZipFile(filepath) as zip_file:
        entries = zip_file.infolist()

        assert len(entries) == 1
        assert entries[0].filename == dummy_file.name
        assert entries[0].file_size == dummy_file.size

    # Test if the archive is "cached" correctly if no files of the record changed.
    temporary_file2 = package_files(dummy_record, dummy_user)

    assert temporary_file == temporary_file2

    # Test if a new archive is created after a file of the record changed.
    dummy_file.name = "test"
    temporary_file2 = package_files(dummy_record, dummy_user)

    assert temporary_file != temporary_file2


def test_get_permitted_files(dummy_file, dummy_user, new_user):
    """Test if permitted files are determined correctly."""
    user = new_user()

    assert (
        get_permitted_files(filter_term=dummy_file.name, user=dummy_user).one()
        == dummy_file
    )
    assert not get_permitted_files(user=user).all()


def test_remove_temporary_files(tmp_path, db, dummy_record, dummy_user):
    """Test if removing temporary files works correctly."""
    file_data = 10 * b"x"

    temporary_file = TemporaryFile.create(
        creator=dummy_user,
        record=dummy_record,
        name="test.txt",
        size=len(file_data),
        state="active",
    )
    db.session.commit()

    storage = LocalStorage(root_directory=tmp_path)
    dst = storage.create_filepath(str(temporary_file.id))
    storage.save(dst, BytesIO(file_data))

    remove_temporary_files(temporary_file)
    db.session.commit()

    assert not TemporaryFile.query.all()
    assert not os.listdir(tmp_path)
