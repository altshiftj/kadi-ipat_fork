import warnings

from flask import current_app
from werkzeug.datastructures import MultiDict, OrderedMultiDict

from kadi.lib.utils import import_class


class AuthProviderBase:
    class Meta:
        provider_type = {
            'type': None,
            'name': None,
        }

        defaults = {}

    class UserInfo:
        def __init__(self, is_authenticated, data=None):
            self.is_authenticated = is_authenticated
            self.data = data

    @classmethod
    def is_active(cls):
        auth_providers = current_app.config['AUTH_PROVIDERS']
        return cls.Meta.provider_type['type'] in auth_providers

    @classmethod
    def get_config(cls):
        auth_providers = current_app.config['AUTH_PROVIDERS']
        return auth_providers.get(cls.Meta.provider_type['type'])

    @classmethod
    def set_defaults(cls, app):
        auth_providers = app.config['AUTH_PROVIDERS']
        config = auth_providers.get(cls.Meta.provider_type['type'])

        for key, value in cls.Meta.defaults.items():
            config.setdefault(key, value)

    @classmethod
    def register(cls, **kwargs):
        return None

    @classmethod
    def authenticate(cls, **kwargs):
        return None


def init_providers(app):
    app.config.setdefault('AUTH_PROVIDERS', [{'type': 'local'}])

    auth_provider_types = app.config['AUTH_PROVIDER_TYPES']
    auth_providers = app.config['AUTH_PROVIDERS']

    # Remake the configuration with an ordered dict and additional information.
    app.config['AUTH_PROVIDERS'] = OrderedMultiDict()

    for config in auth_providers:
        provider_type = config.get('type')
        if provider_type not in auth_provider_types:
            warnings.warn("The provider type '{}' does not exist."
                          .format(provider_type))
            continue

        auth_classes = auth_provider_types[provider_type]

        provider_class = import_class(auth_classes['provider'])
        config['provider_class'] = provider_class

        identity_class = import_class(auth_classes['identity'])
        config['identity_class'] = identity_class

        app.config['AUTH_PROVIDERS'][config['type']] = MultiDict(config)

        provider_class.set_defaults(app)
