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
import hashlib
from io import BytesIO

import pytest
from flask import current_app

from kadi.lib.web import url_for
from tests.utils import check_api_response


def _checksum(data):
    return hashlib.md5(data).hexdigest()


def _initiate_upload(
    client,
    endpoint,
    file_data=b"",
    name="test.txt",
    mimetype="text/plain",
    size=None,
    checksum=None,
    replaces_file=False,
):
    size = size if size is not None else len(file_data)
    checksum = checksum if checksum is not None else _checksum(file_data)

    payload = {"mimetype": mimetype, "size": size, "checksum": checksum}

    if replaces_file:
        response = client.put(endpoint, json=payload)
    else:
        payload["name"] = name
        response = client.post(endpoint, json=payload)

    return response


def _upload_chunk(client, endpoint, chunk_data=b"", index=0, size=None, checksum=None):
    size = size if size is not None else len(chunk_data)
    checksum = checksum if checksum is not None else _checksum(chunk_data)

    response = client.put(
        endpoint,
        data={
            "blob": (BytesIO(chunk_data), f"chunk_{index}"),
            "index": str(index),
            "size": str(size),
            "checksum": checksum,
        },
        content_type="multipart/form-data",
    )

    return response


def _upload_file(
    client,
    endpoint,
    file_data=b"",
    name="test.txt",
    mimetype="text/plain",
    replaces_file=False,
):
    data = _initiate_upload(
        client, endpoint, file_data=file_data, replaces_file=replaces_file
    ).get_json()

    for index in range(data["chunk_count"]):
        chunk_size = current_app.config["UPLOAD_CHUNK_SIZE"]
        chunk_data = file_data[index * chunk_size : (index + 1) * chunk_size]

        _upload_chunk(
            client, data["_actions"]["upload_chunk"], chunk_data=chunk_data, index=index
        )

    client.post(data["_actions"]["finish_upload"])
    return client.get(data["_links"]["status"])


@pytest.mark.parametrize("file_data", [b"", b"x" * 10, b"x" * 15, b"x" * 50])
def test_upload_successful(
    file_data, monkeypatch, tmp_path, api_client, dummy_access_token, dummy_record
):
    """Test if different file contents upload correctly."""
    monkeypatch.setitem(current_app.config, "STORAGE_PATH", tmp_path)
    monkeypatch.setitem(current_app.config, "UPLOAD_CHUNK_SIZE", 10)

    response = _upload_file(
        api_client(dummy_access_token),
        url_for("api.new_upload", id=dummy_record.id),
        file_data=file_data,
    )

    data = response.get_json()

    check_api_response(response)
    assert "_meta" in data and "file" in data["_meta"]

    response = _upload_file(
        api_client(dummy_access_token),
        data["_meta"]["file"]["_actions"]["edit_data"],
        file_data=file_data,
        replaces_file=True,
    )

    data = response.get_json()

    check_api_response(response)
    assert "_meta" in data and "file" in data["_meta"]


@pytest.mark.parametrize(
    "conf_key,error_status,error_msg,chunk_size",
    [
        ("UPLOAD_CHUNK_SIZE", 400, "", 11),
        ("UPLOAD_CHUNK_SIZE", 413, "chunk size exceeded", 10),
        ("MAX_UPLOAD_SIZE", 413, "upload size exceeded", 11),
        ("MAX_UPLOAD_USER_QUOTA", 413, "upload quota exceeded", 11),
    ],
)
def test_upload_quotas_error(
    conf_key,
    error_status,
    error_msg,
    chunk_size,
    monkeypatch,
    tmp_path,
    api_client,
    dummy_access_token,
    dummy_record,
):
    """Test if different upload quota errors are triggered correctly."""
    monkeypatch.setitem(current_app.config, "STORAGE_PATH", tmp_path)
    monkeypatch.setitem(current_app.config, conf_key, 10)

    client = api_client(dummy_access_token)
    endpoint = url_for("api.new_upload", id=dummy_record.id)

    data = _initiate_upload(client, endpoint, file_data=b"").get_json()
    response = _upload_chunk(
        client, data["_actions"]["upload_chunk"], chunk_data=b"x" * 11, size=chunk_size
    )

    check_api_response(response, status_code=error_status)
    assert error_msg in response.get_json()["description"]
