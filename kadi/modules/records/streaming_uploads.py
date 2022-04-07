# Copyright 2021 Karlsruhe Institute of Technology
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

from flask import abort
from flask import json
from flask_login import current_user
from streaming_form_data.parser import StreamingFormDataParser
from streaming_form_data.targets import BaseTarget
from streaming_form_data.targets import ValueTarget

from kadi.ext.db import db
from kadi.lib.api.core import json_error_response
from kadi.lib.db import update_object
from kadi.lib.exceptions import KadiFilesizeExceededError
from kadi.lib.format import filesize
from kadi.lib.storage.core import get_storage
from kadi.lib.storage.core import get_storages
from kadi.lib.storage.local import LocalStorage
from kadi.modules.records.api.utils import check_file_exists
from kadi.modules.records.api.utils import check_max_upload_size
from kadi.modules.records.api.utils import check_storage_compatibility
from kadi.modules.records.api.utils import check_upload_user_quota
from kadi.modules.records.models import File
from kadi.modules.records.models import Upload
from kadi.modules.records.schemas import UploadSchema
from kadi.modules.records.uploads import complete_file_upload


class KadiValueTarget(ValueTarget):
    r"""Extended ``ValueTarget`` for use in streaming form data parsers.

    :param \*args: Additional arguments to pass to the ``ValueTarget``.
    :param on_finish: (optional) A callback that will be invoked with the parsed value
        once the parser is done processing the respective input.
    :param \**kwargs: Additional keyword arguments to pass to the ``ValueTarget``.
    """

    def __init__(self, *args, on_finish=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.index = 0
        self.name = None
        self._on_finish = on_finish

    def to_string(self):
        """Converts a value from a ``ValueTarget`` to string.

        :return: The value as string.
        """
        return self.value.decode()

    def to_int(self):
        """Converts a value from a ``ValueTarget`` to int.

        :return: The value as int.
        """
        return int(self.to_string())

    def on_finish(self):
        if self._on_finish is not None:
            self._on_finish(self)


class StorageTarget(BaseTarget):
    r"""Extended ``BaseTarget`` for use in streaming form data parsers.

    For use in file uploads to directly store received file data in a storage.

    :param file_factory: A factory function that needs to return a tuple containing a
        storage, an open file handle and the maximum allowed size of the file.
    :param \*args: Additional arguments to pass to the ``BaseTarget``.
    :param on_data_received: (optional) A callback that will be invoked with each
        received chunk of the uploaded file.
    :param on_upload_finished: (optional) A callback that will be invoked with the final
        size of the uploaded file.
    :param on_error: (optional) A callback that will be invoked with an error response
        if an error during the upload occured.
    :param \**kwargs: Additional keyword arguments to pass to the ``BaseTarget``.
    """

    def __init__(
        self,
        file_factory,
        *args,
        on_data_received=None,
        on_upload_finished=None,
        on_error=None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        self.index = 0
        self.name = None
        self.file_factory = file_factory
        self.size_uploaded = 0
        self._response = None
        self._on_data_received = on_data_received
        self._on_upload_finished = on_upload_finished
        self._on_error = on_error

    def on_start(self):
        self.storage, self.file, self.max_size = self.file_factory(self)

    def on_data_received(self, chunk):
        self.size_uploaded += len(chunk)

        # Check if the file size exceeds the size provided in the form (which is already
        # validated at this point), especially since we directly write to the file
        # rather than letting the storage check this for us.
        if self.size_uploaded > self.max_size:
            description = f"Maximum upload size exceeded ({filesize(self.max_size)})."

            # Store the response as the parser catches the raised exception. The
            # response is passed later to the caller.
            self._response = json_error_response(413, description=description)

            raise KadiFilesizeExceededError

        self.file.write(chunk)

        if self._on_data_received is not None:
            self._on_data_received(chunk)

    def on_finish(self):
        self.storage.close(self.file)

        # Error occured.
        if self._response is not None and self._on_error is not None:
            self._on_error(self._response)
            return

        if self._on_upload_finished is not None:
            self._on_upload_finished(self.size_uploaded)


class StreamingForm:
    """Holds all values submitted by the form.

    Is filled continuously as the form is parsed value by value.
    """

    def __init__(self):
        self.storage_type = LocalStorage.storage_type
        self.replace_file = False
        self.name = None
        self.size = 0
        self.mimetype = "application/octet-stream"
        self.checksum = None


class StreamingContext:
    """Container class used to pass information between the single parsing stages."""

    def __init__(self):
        self.form = StreamingForm()
        self.upload_started = False
        self.replaced_file = None
        self.record = None
        self.upload = None
        self.file = None
        self.file_exists = False
        self.calculated_checksum = hashlib.md5()
        self.target_order = []


def abort_if_not_none(response):
    """Checks if the response is ``None``, if not the request is aborted.

    :param response: The potential response.
    """
    if response is not None:
        abort(response)


def validate_storage_type(streaming_context):
    """Checks if the used storage type is registered.

    :param streaming_context: The :class:`.StreamingContext`.
    """

    def _validate_storage_type(target):
        storage_type = target.to_string()
        streaming_context.form.storage_type = storage_type

        response = (
            None
            if storage_type in get_storages()
            else json_error_response(
                400, description=f"Selected storage '{storage_type}' is not registered."
            )
        )

        abort_if_not_none(response)

    return _validate_storage_type


def validate_filename(streaming_context):
    """Checks if the file name is valid.

    :param streaming_context: The :class:`.StreamingContext`.
    """

    def _validate_filename(target):
        name = target.to_string()
        name = UploadSchema(only=["name"]).load_or_400({"name": name})["name"]
        streaming_context.form.name = name

        response = check_file_exists(streaming_context.record, name)

        if response is not None:
            streaming_context.file_exists = True
            replaced_file = json.loads(response.data)["file"]

            abort_if_not_none(
                check_storage_compatibility(
                    get_storage(replaced_file["storage"]["storage_type"]),
                    get_storage(streaming_context.form.storage_type),
                )
            )

            if not streaming_context.form.replace_file:
                abort_if_not_none(response)
            else:
                # Store the replaced file so in the case of a force replace we can show
                # that a file is replaced.
                streaming_context.replaced_file = replaced_file

    return _validate_filename


def validate_filesize(streaming_context):
    """Checks if any limits for the file size are exceeded.

    :param streaming_context: The :class:`.StreamingContext`.
    """

    def _validate_filesize(target):
        size = target.to_int()
        size = UploadSchema(only=["size"]).load_or_400({"size": size})["size"]

        streaming_context.form.size = size
        additional_size = size

        if streaming_context.replaced_file is not None:
            additional_size -= streaming_context.replaced_file["size"]

        abort_if_not_none(check_max_upload_size(size))
        abort_if_not_none(check_upload_user_quota(additional_size=additional_size))

    return _validate_filesize


def validate_mimetype(streaming_context):
    """Checks if the mimetype is valid.

    :param streaming_context: The :class:`.StreamingContext`.
    """

    def _validate_mimetype(target):
        streaming_context.form.mimetype = UploadSchema(only=["mimetype"]).load_or_400(
            {"mimetype": target.to_string()}
        )["mimetype"]

    return _validate_mimetype


def validate_checksum(streaming_context):
    """Checks if the checksum is valid.

    :param streaming_context: The :class:`.StreamingContext`.
    """

    def _validate_checksum(target):
        streaming_context.form.checksum = UploadSchema(only=["checksum"]).load_or_400(
            {"checksum": target.to_string()}
        )["checksum"]

    return _validate_checksum


def file_factory(streaming_context):
    """Factory to create a storage and corresponding file.

    :param streaming_context: The :class:`.StreamingContext`.
    """

    def _file_factory(target):
        storage_type = streaming_context.form.storage_type
        file_name = streaming_context.form.name
        file_size = streaming_context.form.size

        storage = get_storage(storage_type)

        upload = Upload.create(
            creator=current_user,
            record=streaming_context.record,
            name=file_name,
            size=file_size,
            storage=storage,
            upload_type="direct",
            mimetype=streaming_context.form.mimetype,
            checksum=streaming_context.form.checksum,
        )

        # Associate the upload with the existing file, if there is one.
        if streaming_context.replaced_file:
            upload.file = streaming_context.record.active_files.filter(
                File.name == file_name
            ).first()

        db.session.commit()

        streaming_context.upload = upload

        filepath = storage.create_filepath(str(streaming_context.upload.id))
        storage.ensure_filepath_exists(filepath)

        streaming_context.upload_started = True

        return (storage, storage.open(filepath, "wb"), file_size)

    return _file_factory


def finish_upload(streaming_context):
    """Updates the remaining information of the file after the upload finished.

    Uses :func:`complete_file_upload` to complete the file upload process.

    :param streaming_context: The :class:`.StreamingContext`.
    """

    def _finish_upload(size_uploaded):
        streaming_context.form.size = size_uploaded

        upload = streaming_context.upload
        checksum = upload.checksum or streaming_context.calculated_checksum.hexdigest()

        update_object(
            upload,
            size=size_uploaded,
            calculated_checksum=streaming_context.calculated_checksum.hexdigest(),
            checksum=checksum,
        )

        streaming_context.upload_started = False

        streaming_context.file = complete_file_upload(streaming_context.upload)

    return _finish_upload


def check_order(on_field_received, streaming_context):
    """Check if the order of the received field is correct.

    When a required field is missing or a field is out of order, the request is aborted
    with a status code of 400.

    :param on_field_received: Function that should be called when the field is received.
    :param streaming_context: The :class:`.StreamingContext`.
    """

    def _check_order(target):

        for i in range(0, target.index):
            info = streaming_context.target_order[i]

            if info["required"] and not info["received"]:
                if not info["received"]:
                    abort(
                        json_error_response(
                            400,
                            description=f"The field '{info['name']}' is missing",
                        )
                    )

                abort(
                    json_error_response(
                        400,
                        description=f"The field '{target.name}' is in wrong order",
                    )
                )

        streaming_context.target_order[target.index]["received"] = True
        return on_field_received(target)

    return _check_order


def check_required_fields_received(streaming_context):
    """Check if all required fields are received.

    :param streaming_context: The :class:`.StreamingContext`.
    :return: An error response or ``None`` if all required fields are received.
    """
    for info in streaming_context.target_order:
        if info["required"] and not info["received"]:
            return json_error_response(
                400,
                description=f"The field '{info['name']}' is missing",
            )


def create_streaming_parser(headers, streaming_context):
    """Creates a `StreamingFormDataParser` suitable to handle direct file uploads.

    Note that during the file streaming one or more database commits are issued.

    :param headers: The HTTP-headers of the request the parser is used in.
    :param streaming_context: The :class:`.StreamingContext`.
    """

    def on_replace_file_received(target):
        streaming_context.form.replace_file = target.to_string().lower() == "true"

    def on_data_received(chunk):
        streaming_context.calculated_checksum.update(chunk)

    def on_error(response):
        abort_if_not_none(response)

    parser = StreamingFormDataParser(headers=headers)

    def register_target(name, target, required):
        parser.register(name, target)

        target.index = len(streaming_context.target_order)
        target.name = name

        streaming_context.target_order.append(
            {"name": name, "required": required, "received": False}
        )

    # Order of registration matters.

    register_target(
        "storage_type",
        KadiValueTarget(
            on_finish=check_order(
                validate_storage_type(streaming_context), streaming_context
            )
        ),
        required=False,
    )
    register_target(
        "replace_file",
        KadiValueTarget(
            on_finish=check_order(on_replace_file_received, streaming_context)
        ),
        required=False,
    )
    register_target(
        "mimetype",
        KadiValueTarget(
            on_finish=check_order(
                validate_mimetype(streaming_context), streaming_context
            )
        ),
        required=False,
    )
    register_target(
        "checksum",
        KadiValueTarget(
            on_finish=check_order(
                validate_checksum(streaming_context), streaming_context
            )
        ),
        required=False,
    )
    register_target(
        "name",
        KadiValueTarget(
            on_finish=check_order(
                validate_filename(streaming_context), streaming_context
            )
        ),
        required=True,
    )
    register_target(
        "size",
        KadiValueTarget(
            on_finish=check_order(
                validate_filesize(streaming_context), streaming_context
            )
        ),
        required=True,
    )

    register_target(
        "blob",
        StorageTarget(
            check_order(file_factory(streaming_context), streaming_context),
            on_data_received=on_data_received,
            on_upload_finished=finish_upload(streaming_context),
            on_error=on_error,
        ),
        required=True,
    )

    return parser
