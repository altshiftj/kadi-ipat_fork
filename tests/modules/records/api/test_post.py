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
from collections import OrderedDict
from io import BytesIO

import pytest
from flask import current_app

import kadi.lib.constants as const
from .utils import initiate_upload
from .utils import upload_chunk
from .utils import upload_file
from kadi.lib.web import url_for
from kadi.modules.records.core import delete_record
from kadi.modules.records.models import Record
from kadi.modules.records.models import RecordLink
from kadi.modules.records.models import RecordState
from tests.modules.utils import check_api_post_subject_resource_role
from tests.utils import check_api_response


def test_new_record(api_client, dummy_access_token):
    """Test the "api.new_record" endpoint."""
    response = api_client(dummy_access_token).post(
        url_for("api.new_record"), json={"identifier": "test", "title": "test"}
    )

    check_api_response(response, status_code=201)
    assert Record.query.filter_by(identifier="test").one()


def test_add_record_link(api_client, dummy_access_token, dummy_record, new_record):
    """Test the "api.add_record_link" endpoint."""
    record = new_record()

    response = api_client(dummy_access_token).post(
        url_for("api.add_record_link", id=dummy_record.id),
        json={"name": "test", "record_to": {"id": record.id}},
    )

    check_api_response(response, status_code=201)
    assert dummy_record.links_to.filter(RecordLink.name == "test").one()


def test_add_record_collection(
    api_client, dummy_access_token, dummy_collection, dummy_record
):
    """Test the "api.add_record_collection" endpoint."""
    response = api_client(dummy_access_token).post(
        url_for("api.add_record_collection", id=dummy_record.id),
        json={"id": dummy_collection.id},
    )

    check_api_response(response, status_code=201)
    assert dummy_record.collections.one() == dummy_collection


def test_add_record_user_role(api_client, dummy_access_token, dummy_record, new_user):
    """Test the "api.add_record_user_role" endpoint."""
    check_api_post_subject_resource_role(
        api_client(dummy_access_token),
        url_for("api.add_record_user_role", id=dummy_record.id),
        new_user(),
        dummy_record,
    )


def test_add_record_group_role(
    api_client, dummy_access_token, dummy_record, dummy_group
):
    """Test the "api.add_record_group_role" endpoint."""
    check_api_post_subject_resource_role(
        api_client(dummy_access_token),
        url_for("api.add_record_group_role", id=dummy_record.id),
        dummy_group,
        dummy_record,
    )


def test_restore_record(api_client, db, dummy_access_token, dummy_record, user_context):
    """Test the "api.restore_record" endpoint."""
    with user_context():
        delete_record(dummy_record)

        response = api_client(dummy_access_token).post(
            url_for("api.restore_record", id=dummy_record.id)
        )

        check_api_response(response)
        assert dummy_record.state == RecordState.ACTIVE


def test_purge_record(api_client, db, dummy_access_token, dummy_record, user_context):
    """Test the "api.purge_record" endpoint."""
    with user_context():
        delete_record(dummy_record)

        response = api_client(dummy_access_token).post(
            url_for("api.purge_record", id=dummy_record.id)
        )

        check_api_response(response, status_code=202)
        assert Record.query.get(dummy_record.id) is None


@pytest.mark.parametrize("user_quota,status_code", [(10, 201), (5, 413)])
def test_new_upload(
    user_quota, status_code, monkeypatch, api_client, dummy_access_token, dummy_record
):
    """Test the "api.new_upload" endpoint."""
    monkeypatch.setitem(current_app.config, "MAX_UPLOAD_USER_QUOTA", user_quota)

    response = initiate_upload(
        api_client(dummy_access_token),
        url_for("api.new_upload", id=dummy_record.id),
        file_data=10 * b"x",
    )
    check_api_response(response, status_code=status_code)


@pytest.mark.parametrize(
    "file_data,status_code",
    [
        (10 * b"x", 202),
        # Number of sent chunks won't match expected chunk count.
        (11 * b"x", 400),
    ],
)
def test_finish_upload(
    file_data,
    status_code,
    monkeypatch,
    api_client,
    dummy_access_token,
    dummy_record,
):
    """Test the "api.finish_upload" endpoint."""
    monkeypatch.setitem(current_app.config, "UPLOAD_CHUNK_SIZE", 10)

    client = api_client(dummy_access_token)

    response = initiate_upload(
        client, url_for("api.new_upload", id=dummy_record.id), file_data=file_data
    )
    data = response.get_json()

    upload_chunk(client, data["_actions"]["upload_chunk"], chunk_data=file_data[:10])

    response = client.post(data["_actions"]["finish_upload"])
    check_api_response(response, status_code=status_code)


@pytest.mark.parametrize("user_quota,status_code", [(10, 201), (5, 413)])
def test_direct_upload(
    user_quota, status_code, monkeypatch, api_client, dummy_access_token, dummy_record
):
    """Test the general "api.upload_file" endpoint."""
    monkeypatch.setitem(current_app.config, "MAX_UPLOAD_USER_QUOTA", user_quota)

    client = api_client(dummy_access_token)

    response = upload_file(
        client=client,
        endpoint=url_for("api.upload_file", id=dummy_record.id),
        file_data=10 * b"x",
    )
    check_api_response(response, status_code=status_code)


@pytest.mark.parametrize("replace_file,status_code", [(False, 409), (True, 201)])
def test_direct_upload_replace_file(
    replace_file,
    status_code,
    api_client,
    dummy_access_token,
    dummy_file,
    dummy_record,
):
    """Test the "api.upload_file" endpoint when replacing files."""
    client = api_client(dummy_access_token)

    response = upload_file(
        client,
        url_for("api.upload_file", id=dummy_record.id),
        file_name=dummy_file.name,
        replace_file=replace_file,
    )
    check_api_response(response, status_code=status_code)


@pytest.mark.parametrize(
    "file_data,upload_size,checksum,description",
    [
        (b"xx", 1, None, "File size mismatch"),
        (b"x", 1, "test", "File checksum mismatch"),
    ],
)
def test_direct_upload_complete_file_upload(
    file_data,
    upload_size,
    checksum,
    description,
    api_client,
    dummy_access_token,
    dummy_file,
    dummy_record,
):
    """Test the "api.upload_file" endpoint when finishing invalid uploads."""
    client = api_client(dummy_access_token)

    response = upload_file(
        client,
        url_for("api.upload_file", id=dummy_record.id),
        file_data=file_data,
        size=upload_size,
        checksum=checksum,
    )

    check_api_response(response, status_code=400)
    assert description in response.get_json()["description"]


@pytest.mark.parametrize(
    "fields,status_code",
    [
        # Success. Only required fields.
        (["name", "size", "blob"], 201),
        # Success. All fields.
        (
            [
                "storage_type",
                "replace_file",
                "mimetype",
                "checksum",
                "name",
                "size",
                "blob",
            ],
            201,
        ),
        # Success. All fields, but optional fields in different order.
        (
            [
                "checksum",
                "mimetype",
                "replace_file",
                "storage_type",
                "name",
                "size",
                "blob",
            ],
            201,
        ),
        # Error. Empty form.
        ([], 400),
        # Error. Only required fields, but in wrong order.
        (["size", "name", "blob"], 400),
        # Error. All fields, but in wrong order.
        (
            [
                "storage_type",
                "size",
                "mimetype",
                "replace_file",
                "name",
                "checksum",
                "blob",
            ],
            400,
        ),
        # Error. Missing required field at the beginning.
        (["size", "blob"], 400),
        # Error. Missing required field in the middle.
        (["name", "blob"], 400),
        # Error. Missing required field at the end.
        (["name", "size"], 400),
    ],
)
def test_direct_upload_form(
    fields,
    status_code,
    api_client,
    dummy_access_token,
    dummy_record,
):
    """Test the general form handling of the "api.upload_file" endpoint."""
    default_form_data = {
        "storage_type": const.STORAGE_TYPE_LOCAL,
        "replace_file": False,
        "mimetype": "text/plain",
        "checksum": "9dd4e461268c8034f5c8564e155c67a6",
        "name": "test.txt",
        "size": 1,
        "blob": BytesIO(b"x"),
    }
    form_data = OrderedDict([(field, default_form_data[field]) for field in fields])

    client = api_client(dummy_access_token)

    response = client.post(
        url_for("api.upload_file", id=dummy_record.id),
        data=form_data,
        content_type="multipart/form-data",
    )
    check_api_response(response, status_code=status_code)
