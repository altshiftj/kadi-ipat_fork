#!/usr/bin/env bash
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
set -e

cd "$(dirname $(readlink -f $0))/.."

# Install Node.js.
apt update
apt install -y curl
curl -fsSL https://deb.nodesource.com/setup_16.x | bash -
apt install -y nodejs

# Install the application with all development requirements.
pip3 install -e .[dev]

# Use the development environment to pass the config value validation when
# using the Kadi CLI.
export FLASK_ENV="development"

# Compile the assets and translations.
kadi assets build
kadi i18n compile

# Build the wheel.
python3 -m build --wheel

# Upload the wheel to PyPI.
twine upload dist/*
