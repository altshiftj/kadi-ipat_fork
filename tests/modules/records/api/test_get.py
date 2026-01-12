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
from io import BytesIO

import pytest
from flask import json

import kadi.lib.constants as const
from kadi.lib.permissions.core import add_role
from kadi.lib.resources.utils import add_link
from kadi.lib.tasks.models import TaskState
from kadi.lib.web import url_for
from kadi.modules.records.links import create_record_link
from kadi.modules.records.uploads import save_chunk_data
from tests.utils import check_api_response


def _get_export_mimetype(export_type, download=True):
    if export_type == const.EXPORT_TYPE_RDF:
        return f"{const.MIMETYPE_TTL}; charset=utf-8"

    if export_type == const.EXPORT_TYPE_RO_CRATE:
        if download:
            return const.MIMETYPE_ZIP

        return const.MIMETYPE_JSONLD

    if download:
        if export_type == const.EXPORT_TYPE_PDF:
            return const.MIMETYPE_PDF
        if export_type == const.EXPORT_TYPE_QR:
            return const.MIMETYPE_PNG

    return const.MIMETYPE_JSON


@pytest.mark.parametrize("export_type", const.EXPORT_TYPES["record"])
@pytest.mark.parametrize("download", [True, False])
def test_get_record_export_internal(
    export_type, download, client, dummy_record, user_session
):
    """Test the internal "api.get_record_export_internal" endpoint."""
    with user_session():
        response = client.get(
            url_for(
                "api.get_record_export_internal",
                id=dummy_record.id,
                export_type=export_type,
                download=download,
            )
        )

        content_type = _get_export_mimetype(export_type, download)

        check_api_response(response, content_type=content_type)
        response.close()


def test_get_record_links_graph(client, dummy_record, user_session):
    """Test the internal "api.get_record_links_graph" endpoint."""
    with user_session():
        response = client.get(url_for("api.get_record_links_graph", id=dummy_record.id))
        check_api_response(response)


def test_get_file_preview(client, dummy_file, dummy_record, user_session):
    """Test the internal "api.get_file_preview" endpoint."""
    with user_session():
        response = client.get(
            url_for(
                "api.get_file_preview", record_id=dummy_record.id, file_id=dummy_file.id
            )
        )
        check_api_response(response)


def test_preview_file(client, dummy_file, dummy_record, user_session):
    """Test the internal "api.preview_file" endpoint."""
    with user_session():
        response = client.get(
            url_for(
                "api.preview_file", record_id=dummy_record.id, file_id=dummy_file.id
            )
        )
        check_api_response(response, content_type=dummy_file.magic_mimetype)
        response.close()


@pytest.mark.parametrize(
    "endpoint",
    [
        "select_records",
        "select_record_types",
        "select_mimetypes",
        "select_files",
        "select_link_names",
    ],
)
def test_select_endpoints(endpoint, client, user_session):
    """Test the internal "api.select_*" endpoints."""
    with user_session():
        response = client.get(url_for(f"api.{endpoint}"))
        check_api_response(response)


def test_get_records(api_client, dummy_personal_token):
    """Test the "api.get_records" endpoint."""
    response = api_client(dummy_personal_token).get(url_for("api.get_records"))
    check_api_response(response)


def test_get_record_by_identifier(api_client, dummy_personal_token, dummy_record):
    """Test the "api.get_record_by_identifier" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for("api.get_record_by_identifier", identifier=dummy_record.identifier)
    )
    check_api_response(response)


def test_get_record_link(
    api_client, dummy_personal_token, dummy_record, dummy_user, new_record
):
    """Test the "api.get_record_link" endpoint."""
    record_link = create_record_link(
        name="test",
        record_from=dummy_record,
        record_to=new_record(),
        creator=dummy_user,
    )

    response = api_client(dummy_personal_token).get(
        url_for(
            "api.get_record_link", record_id=dummy_record.id, link_id=record_link.id
        )
    )
    check_api_response(response)


def test_get_record_link_by_id(
    api_client, dummy_personal_token, dummy_record, dummy_user, new_record
):
    """Test the "api.get_record_link_by_id" endpoint."""
    record_link = create_record_link(
        name="test",
        record_from=dummy_record,
        record_to=new_record(),
        creator=dummy_user,
    )

    response = api_client(dummy_personal_token).get(
        url_for("api.get_record_link_by_id", id=record_link.id)
    )
    check_api_response(response)


def test_get_record_revision(api_client, dummy_personal_token, dummy_record):
    """Test the "api.get_record_revision" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for(
            "api.get_record_revision",
            record_id=dummy_record.id,
            revision_id=dummy_record.ordered_revisions.first().id,
        )
    )
    check_api_response(response)


@pytest.mark.parametrize("export_type", const.EXPORT_TYPES["record"])
def test_get_record_export(export_type, client, dummy_record, user_session):
    """Test the "api.get_record_export" endpoint."""
    with user_session():
        response = client.get(
            url_for(
                "api.get_record_export", id=dummy_record.id, export_type=export_type
            )
        )
        content_type = _get_export_mimetype(export_type)

        check_api_response(response, content_type=content_type)
        response.close()


@pytest.mark.parametrize("export_type", const.EXPORT_TYPES["extras"])
def test_get_extras_export(export_type, client, dummy_record, user_session):
    """Test the "api.get_extras_export" endpoint."""
    with user_session():
        response = client.get(
            url_for(
                "api.get_extras_export", id=dummy_record.id, export_type=export_type
            )
        )
        content_type = _get_export_mimetype(export_type)

        check_api_response(response, content_type=content_type)
        response.close()


@pytest.mark.parametrize(
    "endpoint,args",
    [
        ("get_record", {}),
        ("get_record_links", {"direction": "out"}),
        ("get_record_links", {"direction": "in"}),
        ("get_record_collections", {}),
        ("get_record_user_roles", {}),
        ("get_record_group_roles", {}),
        ("get_record_revisions", {}),
    ],
)
def test_get_record_endpoints(
    endpoint, args, api_client, dummy_personal_token, dummy_record
):
    """Test the remaining "api.get_record*" endpoints."""
    response = api_client(dummy_personal_token).get(
        url_for(f"api.{endpoint}", id=dummy_record.id, **args)
    )
    check_api_response(response)


def test_get_record_user_roles_marks_inherited(
    api_client, dummy_personal_token, dummy_user, new_collection, new_record, new_user
):
    """Test that inherited record roles are labeled in the API."""
    collection = new_collection()
    record = new_record(creator=dummy_user)
    member = new_user()

    add_link(collection.records, record, user=dummy_user)
    add_role(member, "collection", collection.id, "member")

    response = api_client(dummy_personal_token).get(
        url_for("api.get_record_user_roles", id=record.id)
    )
    check_api_response(response)
    data = json.loads(response.data)

    role_item = next(item for item in data["items"] if item["user"]["id"] == member.id)
    assert role_item.get("inherited") is True


def test_get_files(api_client, dummy_personal_token, dummy_record):
    """Test the "api.get_files" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for("api.get_files", id=dummy_record.id)
    )
    check_api_response(response)


def test_get_file(api_client, dummy_file, dummy_personal_token, dummy_record):
    """Test the "api.get_file" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for("api.get_file", record_id=dummy_record.id, file_id=dummy_file.id)
    )
    check_api_response(response)


def test_get_file_by_name(api_client, dummy_file, dummy_personal_token, dummy_record):
    """Test the "api.get_file_by_name" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for(
            "api.get_file_by_name", record_id=dummy_record.id, filename=dummy_file.name
        )
    )
    check_api_response(response)


def test_get_file_by_id(api_client, dummy_file, dummy_personal_token):
    """Test the "api.get_file_by_id" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for("api.get_file_by_id", id=dummy_file.id)
    )
    check_api_response(response)


def test_download_file(api_client, dummy_file, dummy_personal_token, dummy_record):
    """Test the "api.download_file" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for("api.download_file", record_id=dummy_record.id, file_id=dummy_file.id)
    )
    check_api_response(response, content_type=dummy_file.mimetype)
    response.close()


def test_download_files(api_client, dummy_personal_token, dummy_record):
    """Test the "api.download_files" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for("api.download_files", id=dummy_record.id)
    )
    check_api_response(response, content_type=const.MIMETYPE_ZIP)
    response.close()


def test_get_file_revisions(api_client, dummy_personal_token, dummy_record):
    """Test the "api.get_file_revisions" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for("api.get_file_revisions", id=dummy_record.id)
    )
    check_api_response(response)


def test_get_file_revision(api_client, dummy_file, dummy_personal_token, dummy_record):
    """Test the "api.get_file_revision" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for(
            "api.get_file_revision",
            record_id=dummy_record.id,
            revision_id=dummy_file.ordered_revisions.first().id,
        )
    )
    check_api_response(response)


def test_get_uploads(api_client, dummy_personal_token, dummy_record):
    """Test the "api.get_uploads" endpoint."""
    response = api_client(dummy_personal_token).get(
        url_for("api.get_uploads", id=dummy_record.id)
    )
    check_api_response(response)


def test_get_upload(api_client, dummy_personal_token, dummy_record, dummy_upload):
    """Test the "api.get_upload" endpoint."""
    client = api_client(dummy_personal_token)
    endpoint = url_for(
        "api.get_upload", record_id=dummy_record.id, upload_id=dummy_upload.id
    )

    response = api_client(dummy_personal_token).get(endpoint)

    check_api_response(response)
    assert "task" not in response.get_json()["_meta"]

    save_chunk_data(dummy_upload, BytesIO(b""), index=0, size=0)
    client.post(
        url_for(
            "api.finish_upload", record_id=dummy_record.id, upload_id=dummy_upload.id
        )
    )

    response = api_client(dummy_personal_token).get(endpoint)

    check_api_response(response)

    task_data = response.get_json()["_meta"]["task"]

    assert task_data["state"] == TaskState.SUCCESS
    assert task_data["file"]
