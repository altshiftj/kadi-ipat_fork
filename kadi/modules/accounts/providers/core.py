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


import warnings
from abc import ABC, abstractmethod

from flask import current_app
from sqlalchemy.exc import IntegrityError
from werkzeug.datastructures import MultiDict, OrderedMultiDict

from kadi.ext.db import db
from kadi.lib.utils import get_class_by_name
from kadi.modules.accounts.models import User
from kadi.modules.permissions.models import Role


class AuthProviderBase(ABC):
    """Base class for authentication providers.

    Each provider should override :meth:`register` and :meth:`authenticate` and
    specify its meta attributes in :class:`Meta`. Those methods should return
    an identity object subclassing :class:`.Identity` or a :class:`UserInfo`
    object respectively.

    The function :func:`init_auth_providers` needs to be called beforehand to
    initialize the application's configuration for use with the registered
    authentication providers.
    """

    class Meta:
        """Container to store meta class attributes."""

        provider_type = {
            'type': None,
            'name': None,
        }
        """The type and full name of a provider."""

        defaults = {}
        """The default configuration values of a provider.

        Each provider should at least specify a ``title`` alongside all other
        provider-specific configuration.
        """

    class UserInfo:
        """Wrapper class to store user information.

        Should be returned by :meth:`authenticate`.

        :param is_authenticated: Flag to indicate if the represented user is
            authenticated or not.
        :param data: (optional) The wrapped user data. This should generally be
            an object-like type representing the user information or the actual
            user.
        """
        def __init__(self, is_authenticated, data=None):
            self.is_authenticated = is_authenticated
            self.data = data

    @classmethod
    def _create_identity(cls, *, system_role, identity_model, **kwargs):
        role = Role.query.filter_by(
            name=system_role,
            object=None,
            object_id=None,
        ).first()

        user = User.create()
        user.roles.append(role)

        identity = identity_model.create(user=user, **kwargs)

        try:
            db.session.flush()
        except IntegrityError:
            db.session.rollback()
            return None

        user.identity = identity
        return identity

    @classmethod
    def _set_defaults(cls, app):
        auth_providers = app.config['AUTH_PROVIDERS']
        config = auth_providers.get(cls.Meta.provider_type['type'])

        for key, value in cls.Meta.defaults.items():
            config.setdefault(key, value)

    @classmethod
    def is_registered(cls):
        """Check if a provider is registered in the application.

        :return: ``True`` if the provider is registered, ``False`` otherwise.
        """
        auth_providers = current_app.config['AUTH_PROVIDERS']
        return cls.Meta.provider_type['type'] in auth_providers

    @classmethod
    def get_config(cls):
        """Get a provider's config from the current application object.

        :return: The provider's configuration dictionary.
        """
        auth_providers = current_app.config['AUTH_PROVIDERS']
        return auth_providers.get(cls.Meta.provider_type['type'])

    @classmethod
    @abstractmethod
    def register(cls, **kwargs):
        # pylint: disable=missing-function-docstring
        raise NotImplementedError()

    @classmethod
    @abstractmethod
    def authenticate(cls, **kwargs):
        # pylint: disable=missing-function-docstring
        raise NotImplementedError()


def init_auth_providers(app):
    """Initialize all authentication providers for use in the application.

    This function will make use of and modify the following configuration
    values in the application's configuration (so all necessary state will be
    stored in the application configuration object itself):

    - ``AUTH_PROVIDER_TYPES``: A dictionary specifying all valid authentication
      provider types, including their provider, model and form class for
      logging in. An example as defined in the application's base
      configuration:

      .. code-block:: python3

        AUTH_PROVIDER_TYPES = {
            'local': {
                'provider': 'kadi.modules.accounts.providers.LocalProvider',
                'identity': 'kadi.modules.accounts.models.LocalIdentity',
                'form': 'kadi.modules.accounts.forms.CredentialsLoginForm',
            },
            'ldap': {
                'provider': 'kadi.modules.accounts.providers.LDAPProvider',
                'identity': 'kadi.modules.accounts.models.LDAPIdentity',
                'form': 'kadi.modules.accounts.forms.CredentialsLoginForm',
            },
            'shib': {
                'provider': 'kadi.modules.accounts.providers.ShibProvider',
                'identity': 'kadi.modules.accounts.models.ShibIdentity',
                'form': 'kadi.modules.accounts.forms.ShibLoginForm',
            },
        }

    - ``AUTH_PROVIDERS``: A list of dictionaries specyfing the registered
      provider types to use in the application. Each dictionary has to specify
      the provider type to use as well as any configuration that should be
      overridden from the provider's defaults. Example as defined in the
      application's base configuration, specifying a single ``'local'``
      provider with default configuration:

      .. code-block:: python3

        AUTH_PROVIDERS = [
            {'type': 'local'},
        ]

      Since the example above does not contain any further configuration
      values, all default values of the respective provider will be used
      instead (see :attr:`AuthProviderBase.Meta.defaults`). This will also be
      reflected in the above dictionary, which will be updated with the
      corresponding key/value pairs. Additionally, each provider dictionary
      will contain references to the provider and identity classes as specified
      in ``AUTH_PROVIDER_TYPES`` for convenient access, using the keys
      ``'provider_class'`` and ``'identity_class'`` respectively.

    :param app: The application object.
    """
    auth_providers = app.config['AUTH_PROVIDERS']
    auth_provider_types = app.config['AUTH_PROVIDER_TYPES']

    # Rebuild the configuration using an ordered dict including additional
    # data.
    app.config['AUTH_PROVIDERS'] = OrderedMultiDict()

    for config in auth_providers:
        provider_type = config.get('type')
        if provider_type not in auth_provider_types:
            warnings.warn("The provider type '{}' does not exist."
                          .format(provider_type))
            continue

        auth_classes = auth_provider_types[provider_type]

        provider_class = get_class_by_name(auth_classes['provider'])
        config['provider_class'] = provider_class

        identity_class = get_class_by_name(auth_classes['identity'])
        config['identity_class'] = identity_class

        form_class = get_class_by_name(auth_classes['form'])
        config['form_class'] = form_class

        app.config['AUTH_PROVIDERS'][config['type']] = MultiDict(config)

        provider_class._set_defaults(app)
