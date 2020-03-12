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


from functools import partial

import pytest
from flask.testing import FlaskClient

from kadi.lib.api.core import create_access_token
from kadi.lib.api.models import AccessToken


@pytest.fixture
def api_client(app):
    """Fixture to create a client for testing API request.

    The client has to be instantiated with a personal API access token.
    """
    class _APIClient:
        methods = ['get', 'post', 'put', 'patch', 'delete']

        def __init__(self, token=None, **kwargs):
            self.client = FlaskClient(app, app.response_class, **kwargs)
            self.token = token

        def __getattr__(self, attr):
            if attr in self.methods:
                return partial(
                    getattr(self.client, attr),
                    headers={'Authorization': 'Bearer {}'.format(self.token)},
                )

            return getattr(self.client, attr)

    return _APIClient


@pytest.fixture
def new_access_token(app, db):
    """Fixture to create a new personal API access token."""
    def _new_token(user, name=None, token=None, **kwargs):
        name = name if name is not None else 'test'
        token = token if token is not None else AccessToken.new_token()

        create_access_token(
            name='test',
            user=user,
            token=token,
            **kwargs
        )
        db.session.commit()

        return token

    yield _new_token
