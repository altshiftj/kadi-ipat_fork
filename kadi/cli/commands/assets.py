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


import contextlib
import os
import shutil

from flask import current_app
from flask_static_digest.digester import clean as _clean, compile as _compile

from kadi.cli.main import kadi
from kadi.cli.utils import run_npm, success


@kadi.group()
def assets():
    """Utility commands for asset management."""


def _compile_assets():
    with open(os.devnull, 'w') as f:
        with contextlib.redirect_stdout(f):
            _compile(
                current_app.static_folder,
                current_app.static_folder,
                current_app.config.get('FLASK_STATIC_DIGEST_BLACKLIST_FILTER'),
                current_app.config.get('FLASK_STATIC_DIGEST_GZIP_FILES'),
            )


def _clean_assets():
    with open(os.devnull, 'w') as f:
        with contextlib.redirect_stdout(f):
            _clean(
                current_app.static_folder,
                current_app.config.get('FLASK_STATIC_DIGEST_BLACKLIST_FILTER'),
                current_app.config.get('FLASK_STATIC_DIGEST_GZIP_FILES'),
            )


def _clean_dist():
    shutil.rmtree(
        os.path.join(current_app.static_folder, 'dist'),
        ignore_errors=True,
    )


@assets.command()
def build():
    """Build assets for production."""
    _clean_dist()
    _clean_assets()

    run_npm(['install'])
    run_npm(['run', 'build'])

    _compile_assets()

    success('Assets built successfully.')


@assets.command()
def dev():
    """Build assets for development."""
    _clean_dist()

    run_npm(['install'])
    run_npm(['run', 'dev'])

    success('Assets built successfully.')


@assets.command()
def watch():
    """Build assets for development and watch them for changes."""
    run_npm(['install'])
    run_npm(['run', 'watch'])


@assets.command()
def clean():
    """Clean built assets."""
    _clean_dist()
    _clean_assets()

    success('Assets cleaned successfully.')
