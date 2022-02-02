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
import os

from authlib.common.urls import add_params_to_qs
from flask import Blueprint
from flask import render_template
from flask_babel import gettext as _
from flask_babel import lazy_gettext as _l
from werkzeug.datastructures import MultiDict
from zipstream import ZipStream

import kadi.lib.constants as const
from kadi.ext.db import db
from kadi.lib.conversion import markdown_to_html
from kadi.lib.forms import BooleanField
from kadi.lib.forms import JSONField
from kadi.lib.forms import KadiForm
from kadi.lib.forms import SelectField
from kadi.lib.storage.core import get_storage
from kadi.modules.records.export import get_export_data
from kadi.modules.records.files import open_file
from kadi.plugins import get_config
from kadi.plugins import hookimpl


# Also used as the name of the blueprint and the OAuth2/publication providers.
PLUGIN_NAME = "zenodo"


# Currently only used for the custom template folder.
bp = Blueprint(PLUGIN_NAME, __name__, template_folder="templates")


@hookimpl
def kadi_register_blueprints(app):
    app.register_blueprint(bp)


@hookimpl
def kadi_get_translations_paths():
    return os.path.join(os.path.dirname(__file__), "translations")


def _compliance_fix(session):
    def _refresh_token_request(url, headers, body):
        # Zenodo requires sending the client ID and secret each time a token is
        # requested, even for the refresh token grant type.
        config = get_config(PLUGIN_NAME)

        client_id = config.get("client_id")
        client_secret = config.get("client_secret")

        body = add_params_to_qs(
            body, {"client_id": client_id, "client_secret": client_secret}
        )
        return url, headers, body

    session.register_compliance_hook("refresh_token_request", _refresh_token_request)


@hookimpl
def kadi_register_oauth2_providers(registry):
    config = get_config(PLUGIN_NAME)

    client_id = config.get("client_id")
    client_secret = config.get("client_secret")
    base_url = config.get("base_url", "https://zenodo.org")

    registry.register(
        name=PLUGIN_NAME,
        client_id=client_id,
        client_secret=client_secret,
        access_token_url=f"{base_url}/oauth/token",
        access_token_params={"client_id": client_id, "client_secret": client_secret},
        authorize_url=f"{base_url}/oauth/authorize",
        api_base_url=f"{base_url}/api/",
        client_kwargs={"scope": "deposit:write"},
        compliance_fix=_compliance_fix,
    )


@hookimpl
def kadi_get_oauth2_providers():
    config = get_config(PLUGIN_NAME)
    base_url = config.get("base_url", "https://zenodo.org")

    return {
        "name": PLUGIN_NAME,
        "title": "Zenodo",
        "website": base_url,
        "description": render_template("zenodo/description_oauth.html"),
    }


@hookimpl
def kadi_get_publication_providers():
    return {
        "name": PLUGIN_NAME,
        "description": render_template("zenodo/description_publication.html"),
    }


class ExportFilterField(JSONField):
    """Custom field to process and validate export filter data.

    Only performs some basic validation to make sure the overall structure of the filter
    is valid.
    """

    def __init__(self, *args, **kwargs):
        kwargs["default"] = {}
        super().__init__(*args, **kwargs)

    def process_formdata(self, valuelist):
        super().process_formdata(valuelist)

        if valuelist:
            if not isinstance(self.data, dict):
                raise ValueError(_("Invalid data structure."))


class ZenodoForm(KadiForm):
    """A form for customizing the publishing of records via Zenodo."""

    class Meta:
        """Container to store meta class attributes."""

        csrf = False

    package_files = BooleanField(
        _l("Package record files"),
        description=_l(
            "Upload all record files in a single ZIP archive rather than invidiually,"
            " using the record identifier as base name."
        ),
    )

    export_type = SelectField(
        _l("Include export data"),
        choices=[
            ("", _l("No")),
            ("json", "JSON"),
            ("pdf", "PDF"),
            ("both", _l("Both")),
        ],
        description=_l(
            "Upload exported record data in different formats as additional files,"
            " using the record identifier as base name."
        ),
    )

    export_filter = ExportFilterField()


@hookimpl
def kadi_get_publication_form(provider, record):
    if provider != PLUGIN_NAME:
        return None

    form = ZenodoForm()
    return render_template("zenodo/publication_form.html", form=form, record=record)


class UploadCanceledException(Exception):
    """For exceptions related to canceled uploads."""


class BaseStreamGenerator:
    """Base helper class to handle streamed uploads.

    Offers functionality to register a callback that is periodically invoked each time a
    certain amount of data has been streamed.
    """

    def __init__(self, size, callback, threshold=10 * const.ONE_MB):
        self.size = size
        self.callback = callback
        self.threshold = threshold

        # Current size of the data that was streamed since the last time a check of the
        # task was performed.
        self._current_size = 0
        # Total size of the data that was streamed so far.
        self._total_size = 0

    def _update_size(self, size):
        self._current_size += size
        self._total_size += size

        if self._current_size >= self.threshold:
            self._current_size = 0
            self.callback(self._total_size)

    def __len__(self):
        return self.size


class ZipStreamGenerator(BaseStreamGenerator):
    """Helper class to handle ZIP stream uploads."""

    def __init__(self, record, task):
        # The ZIP stream needs to keep track of its size, since we need to specify the
        # "Content-Length" header for the Zenodo upload to work correctly (see also
        # https://github.com/zenodo/zenodo/issues/1986). Unfortunately, the archive
        # cannot be compressed when doing this.
        self.zip_stream = ZipStream(sized=True)

        for file in record.active_files:
            storage = get_storage(file.storage_type)
            filepath = storage.create_filepath(str(file.id))

            if filepath is not None:
                self.zip_stream.add_path(filepath, arcname=file.name)

        self.task = task

        super().__init__(len(self.zip_stream), self._callback)

    def _callback(self, total_size):
        if self.task is not None:
            if self.task.is_revoked:
                raise UploadCanceledException

            self.task.update_progress(total_size / len(self) * 100)
            db.session.commit()

    def __iter__(self):
        for chunk in self.zip_stream:
            self._update_size(len(chunk))

            yield chunk


class FileStreamGenerator(BaseStreamGenerator):
    """Helper class to handle file stream uploads."""

    def __init__(self, file, size, task):
        self.file = file
        self.task = task

        super().__init__(size, self._callback)

    def _callback(self, total_size):
        if self.task is not None:
            if self.task.is_revoked:
                raise UploadCanceledException

    def __iter__(self):
        while True:
            chunk = self.file.read(8192)

            if not chunk:
                break

            self._update_size(len(chunk))

            yield chunk


def _make_error_template(message=None, response=None):
    status = response.status_code if response is not None else None

    if message is None:
        try:
            # If the email address of the account is not confirmed yet, no deposits can
            # be created. Unfortunately, Zenodo only returns an HTML response in this
            # case, so we try to catch that.
            if (
                response.status_code == 403
                and response.headers["Content-Type"] == "text/html; charset=utf-8"
            ):
                message = _("Please verify your email address first.")
            else:
                message = response.json()["message"]
        except:
            message = _("Unknown error.")

    return render_template("zenodo/upload_error.html", message=message, status=status)


def _delete_deposit(deposit, client, token):
    try:
        client.delete(deposit["links"]["self"], token=token)
    except:
        pass


@hookimpl
def kadi_publish_record(provider, record, form_data, user, client, token, task):
    if provider != PLUGIN_NAME:
        return None

    # Zenodo requires at least 4 characters for the description.
    description = (
        record.description if len(record.description) >= 4 else "*No description.*"
    )
    metadata = {
        "metadata": {
            "upload_type": "dataset",
            "title": record.title,
            "creators": [{"name": user.identity.displayname}],
            "description": markdown_to_html(description),
            "license": record.license.name if record.license else "notspecified",
            "keywords": [tag.name for tag in record.tags],
        }
    }

    form = ZenodoForm(formdata=MultiDict(form_data))

    if not form.validate():
        return False, _("Invalid form data.")

    deposit = None

    try:
        # Create a new deposit with the record metadata, which we can then use for
        # uploading files.
        response = client.post("deposit/depositions", token=token, json=metadata)

        if response.status_code != 201:
            return False, _make_error_template(response=response)

        deposit = response.json()
        bucket_url = deposit["links"]["bucket"]

        # Either upload all record files as a single ZIP archive or individually.
        if form.package_files.data:
            stream = ZipStreamGenerator(record, task)
            response = client.put(
                f"{bucket_url}/{record.identifier}.zip", token=token, data=stream
            )

            if response.status_code != 200:
                _delete_deposit(deposit, client, token)
                return False, _make_error_template(response=response)
        else:
            num_files = record.active_files.count()

            for index, file in enumerate(record.active_files):
                with open_file(file) as f:
                    if f is None:
                        continue

                    stream = FileStreamGenerator(f, file.size, task)
                    response = client.put(
                        f"{bucket_url}/{file.name}", token=token, data=stream
                    )

                if task is not None:
                    # This is not nearly as accurate as using the size of each file, but
                    # it should suffice for now.
                    task.update_progress((index + 1) / num_files * 100)
                    db.session.commit()

                if response.status_code != 200:
                    _delete_deposit(deposit, client, token)
                    return False, _make_error_template(response=response)

        # Check whether exported record data should be uploaded as well.
        if form.export_type.data:
            export_types = (
                [form.export_type.data]
                if form.export_type.data != "both"
                else ["json", "pdf"]
            )

            for export_type in export_types:
                export_data = get_export_data(
                    record,
                    export_type,
                    export_filter=form.export_filter.data,
                    user=user,
                )
                response = client.put(
                    f"{bucket_url}/{record.identifier}.{export_type}",
                    token=token,
                    data=export_data,
                )

                if response.status_code != 200:
                    _delete_deposit(deposit, client, token)
                    return False, _make_error_template(response=response)

    except UploadCanceledException:
        _delete_deposit(deposit, client, token)
        return False, _("Upload canceled.")

    except Exception as e:
        if deposit is not None:
            _delete_deposit(deposit, client, token)

        return False, _make_error_template(message=repr(e))

    return True, render_template(
        "zenodo/upload_success.html", deposit_url=deposit["links"]["html"]
    )
