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

from kadi.lib.web import url_for
from kadi.modules.records.core import delete_record
from kadi.modules.records.models import Record
from kadi.modules.records.models import RecordLink
from tests.modules.records.utils import initiate_upload
from tests.modules.records.utils import upload_chunk
from tests.modules.records.utils import upload_file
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


def test_new_upload_success(api_client, dummy_access_token, dummy_record):
    """Test the success behaviour of the "api.new_upload" endpoint."""
    response = initiate_upload(
        api_client(dummy_access_token), url_for("api.new_upload", id=dummy_record.id)
    )
    check_api_response(response, status_code=201)


@pytest.mark.parametrize(
    "filename,conf_key",
    [("test.txt", "MAX_UPLOAD_SIZE"), ("test.txt", "MAX_UPLOAD_USER_QUOTA")],
)
def test_new_upload_error(
    filename,
    conf_key,
    monkeypatch,
    api_client,
    dummy_access_token,
    dummy_record,
):
    """Test the error behaviour of the "api.new_upload" endpoint."""
    monkeypatch.setitem(current_app.config, conf_key, 10)

    response = initiate_upload(
        api_client(dummy_access_token),
        url_for("api.new_upload", id=dummy_record.id),
        name=filename,
        file_data=11 * b"x",
    )
    check_api_response(response, status_code=413)


def test_finish_upload_success(api_client, dummy_access_token, dummy_record):
    """Test the success behaviour of the "api.finish_upload" endpoint."""
    client = api_client(dummy_access_token)

    data = initiate_upload(
        client, url_for("api.new_upload", id=dummy_record.id)
    ).get_json()
    upload_chunk(client, data["_actions"]["upload_chunk"])

    response = client.post(data["_actions"]["finish_upload"])
    check_api_response(response, status_code=202)

    client = api_client(dummy_access_token)


@pytest.mark.parametrize(
    "file_data,error_description",
    [
        (11 * b"x", "Number of chunks does not match expected chunk count."),
        (b"x", "Total chunk size does not match upload size."),
    ],
)
def test_finish_upload_error(
    file_data,
    error_description,
    monkeypatch,
    api_client,
    dummy_access_token,
    dummy_record,
):
    """Test the error behaviour of the "api.finish_upload" endpoint."""
    monkeypatch.setitem(current_app.config, "UPLOAD_CHUNK_SIZE", 10)

    client = api_client(dummy_access_token)

    data = initiate_upload(
        client, url_for("api.new_upload", id=dummy_record.id), file_data=10 * b"x"
    ).get_json()
    response = upload_chunk(
        client, data["_actions"]["upload_chunk"], chunk_data=file_data
    )

    response = client.post(data["_actions"]["finish_upload"])

    check_api_response(response, status_code=400)
    assert error_description == response.get_json()["description"]


def test_restore_record(api_client, db, dummy_access_token, dummy_record, user_context):
    """Test the "api.restore_record" endpoint."""
    with user_context():
        delete_record(dummy_record)

        response = api_client(dummy_access_token).post(
            url_for("api.restore_record", id=dummy_record.id)
        )

        check_api_response(response)
        assert dummy_record.state == "active"


def test_purge_record(api_client, db, dummy_access_token, dummy_record, user_context):
    """Test the "api.purge_record" endpoint."""
    with user_context():
        delete_record(dummy_record)

        response = api_client(dummy_access_token).post(
            url_for("api.purge_record", id=dummy_record.id)
        )

        check_api_response(response, status_code=202)
        assert Record.query.get(dummy_record.id) is None


def test_direct_upload_success(
    api_client, dummy_access_token, dummy_storage, dummy_record
):
    """Test the success behaviour of the "api.upload_file" endpoint."""
    client = api_client(dummy_access_token)

    response = upload_file(
        client=client,
        endpoint=url_for("api.upload_file", id=dummy_record.id),
        storage_type=dummy_storage.storage_type,
        file_name="test-file",
        data=b"Kadi direct upload test",
    )

    check_api_response(response, status_code=201)


@pytest.mark.parametrize(
    "storage_type, file_name, file_data, file_size, status_code",
    [
        # Storage-type. Does not exist.
        ("not-existing-storage", "test-file", b"x", 1, 400),
        # File name. No value specified.
        ("local", "", b"x", 1, 400),
        # File size. Zero.
        ("local", "", b"x", 0, 400),
        # File size. Negative.
        ("local", "", b"x", -1, 400),
        # Max-upload size. Data too big.
        ("local", "test-file", b"xxxxx", 5, 413),
        # Max-upload size. Data too big, size fits.
        ("local", "test-file", b"xxxxx", 1, 413),
        # Max-upload size. Data fits, size exceeds max.
        ("local", "test-file", b"xxxx", 5, 413),
        # Everything wrong.
        ("not-existing-storage", "", b"xxxxxx", 5, 400),
    ],
)
def test_direct_upload_error(
    storage_type,
    file_name,
    file_data,
    file_size,
    status_code,
    monkeypatch,
    api_client,
    dummy_access_token,
    dummy_storage,
    dummy_record,
):
    """Test the error behaviour of the "api.upload_file" endpoint."""
    client = api_client(dummy_access_token)

    monkeypatch.setitem(current_app.config, "MAX_UPLOAD_SIZE", 4)
    monkeypatch.setattr(dummy_storage, "max_size", 4)

    response = upload_file(
        client,
        url_for("api.upload_file", id=dummy_record.id),
        storage_type,
        file_name,
        data=file_data,
        size=file_size,
    )

    check_api_response(response, status_code=status_code)


@pytest.mark.parametrize("replace_file, status_code", [(False, 409), (True, 201)])
def test_direct_upload_file_exists(
    replace_file,
    status_code,
    api_client,
    dummy_access_token,
    dummy_storage,
    dummy_record,
):
    """Test the behaviour of the "api.upload_file" endpoint for existing files."""
    client = api_client(dummy_access_token)

    # Upload a file so that it exists later.
    response = upload_file(
        client,
        url_for("api.upload_file", id=dummy_record.id),
        dummy_storage.storage_type,
        "test-file",
        b"Kadi direct upload test",
    )

    check_api_response(response, status_code=201)

    # File already exists.
    response = upload_file(
        client,
        url_for("api.upload_file", id=dummy_record.id),
        dummy_storage.storage_type,
        "test-file",
        b"Kadi direct upload test",
        replace_file=replace_file,
    )

    check_api_response(response, status_code=status_code)


@pytest.mark.parametrize(
    "checksum, status_code",
    [
        # Correct checksum.
        ("ea416ed0759d46a8de58f63a59077499", 201),
        # Wrong checksum.
        ("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa", 500),
        # No checksum.
        (None, 201),
    ],
)
def test_direct_upload_checksum(
    checksum,
    status_code,
    api_client,
    dummy_access_token,
    dummy_storage,
    dummy_record,
):
    """Test the checksum handling of the "api.upload_file" endpoint."""
    client = api_client(dummy_access_token)

    response = upload_file(
        client,
        url_for("api.upload_file", id=dummy_record.id),
        dummy_storage.storage_type,
        "test_file",
        data=b"xxxx",
        checksum=checksum,
    )

    check_api_response(response, status_code=status_code)


@pytest.mark.parametrize(
    "form, status_code",
    [
        # Success. Only required fields.
        (
            OrderedDict(
                [("name", "test.txt"), ("size", 4), ("blob", BytesIO(b"xxxx"))]
            ),
            201,
        ),
        # Success. All fields.
        (
            OrderedDict(
                [
                    ("storage_type", "local"),
                    ("replace_file", False),
                    ("mimetype", "application/octet-stream"),
                    ("checksum", "ea416ed0759d46a8de58f63a59077499"),
                    ("name", "test.txt"),
                    ("size", 4),
                    ("blob", BytesIO(b"xxxx")),
                ]
            ),
            201,
        ),
        # Success. All fields, but optional fields in arbitary order.
        (
            OrderedDict(
                [
                    ("checksum", "ea416ed0759d46a8de58f63a59077499"),
                    ("mimetype", "application/octet-stream"),
                    ("replace_file", False),
                    ("storage_type", "local"),
                    ("name", "test.txt"),
                    ("size", 4),
                    ("blob", BytesIO(b"xxxx")),
                ]
            ),
            201,
        ),
        # Fail. Empty form.
        (None, 400),
        # Fail. Only required fields, but in wrong order.
        (
            OrderedDict(
                [("size", 4), ("name", "test.txt"), ("blob", BytesIO(b"xxxx"))]
            ),
            400,
        ),
        # Fail. All fields, but in wrong order.
        (
            OrderedDict(
                [
                    ("storage_type", "local"),
                    ("size", 4),
                    ("mimetype", "application/octet-stream"),
                    ("replace_file", False),
                    ("name", "test.txt"),
                    ("checksum", "ea416ed0759d46a8de58f63a59077499"),
                    ("blob", BytesIO(b"xxxx")),
                ]
            ),
            400,
        ),
        # Fail. Missing required field at the beginning.
        (
            OrderedDict([("size", 4), ("blob", BytesIO(b"xxxx"))]),
            400,
        ),
        # Fail. Missing required field in the middle.
        (
            OrderedDict([("name", "test.txt"), ("blob", BytesIO(b"xxxx"))]),
            400,
        ),
        # Fail. Missing required field at the end
        (
            OrderedDict([("name", "test.txt"), ("size", 4)]),
            400,
        ),
    ],
)
def test_direct_upload_form(
    api_client,
    dummy_access_token,
    dummy_record,
    form,
    status_code,
):
    """Test the general form handling of the "api.upload_file" endpoint."""
    client = api_client(dummy_access_token)

    response = client.post(
        url_for("api.upload_file", id=dummy_record.id),
        data=form,
        content_type="multipart/form-data",
    )

    check_api_response(response, status_code=status_code)
