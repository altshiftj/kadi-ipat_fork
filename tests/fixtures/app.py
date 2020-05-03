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


import pytest

from kadi.app import create_app


@pytest.fixture(scope='session')
def app():
    """Fixture to create a new application using the 'testing' environment."""
    return create_app('testing')


@pytest.fixture
def client(app):
    """Fixture to create a new client for testing requests."""
    return app.test_client()


@pytest.fixture(autouse=True)
def app_context(app):
    """Fixture to push a new application context.

    Executed automatically for each test.
    """
    with app.app_context():
        yield app


@pytest.fixture
def request_context(app):
    """Fixture to push a new test request context."""
    with app.test_request_context():
        yield
