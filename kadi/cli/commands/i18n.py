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
import subprocess

import click
from flask import current_app

from kadi.cli.main import kadi
from kadi.cli.utils import ensure_not_prod
from kadi.cli.utils import success
from kadi.cli.utils import warning


@kadi.group()
def i18n():
    """Utility commands for managing translations."""


def _run_extract(translations_path):
    babel_cfg = os.path.join(translations_path, "babel.cfg")
    messages_pot = os.path.join(translations_path, "messages.pot")

    command = [
        "pybabel",
        "extract",
        "-F",
        babel_cfg,
        "-k",
        "lazy_gettext",
        "-o",
        messages_pot,
        "--copyright-holder",
        "Karlsruhe Institute of Technology",
        "--project",
        "Kadi4Mat",
        "kadi",
    ]
    subprocess.call(command)


@i18n.command()
@click.argument("lang")
@click.option("--i-am-sure", is_flag=True)
@ensure_not_prod()
def init(lang, i_am_sure):
    """Add a new language to the translations.

    Will recursively extract all strings from files found in the current directory.

    Cannot be used in production environments.
    """
    if not i_am_sure:
        warning(
            "This might replace existing translations for language '{}'. If you are"
            " sure you want to do this, use the flag --i-am-sure.".format(lang)
        )
        return

    translations_path = current_app.config["TRANSLATIONS_PATH"]
    messages_pot = os.path.join(translations_path, "messages.pot")

    _run_extract(translations_path)

    command = [
        "pybabel",
        "init",
        "-i",
        messages_pot,
        "-d",
        translations_path,
        "-l",
        lang,
    ]
    subprocess.call(command)

    success("Initialization completed successfully.")


@i18n.command()
@ensure_not_prod()
def update():
    """Update all existing translations.

    Will recursively extract all strings from files found in the current directory.

    Cannot be used in production environments.
    """
    translations_path = current_app.config["TRANSLATIONS_PATH"]
    messages_pot = os.path.join(translations_path, "messages.pot")

    _run_extract(translations_path)

    command = ["pybabel", "update", "-i", messages_pot, "-d", translations_path]
    subprocess.call(command)

    success("Update completed successfully.")


@i18n.command()
def compile():
    """Compile all existing translations."""
    translations_path = current_app.config["TRANSLATIONS_PATH"]

    command = ["pybabel", "compile", "-d", translations_path]
    subprocess.call(command)

    success("Compilation completed successfully.")
