import warnings

from flask import current_app
from werkzeug.datastructures import MultiDict, OrderedMultiDict

from kadi.lib.utils import import_class


class AuthProviderBase:
    class Meta:
        provider_type = None
        defaults = {}

    class UserInfo:
        def __init__(self, is_authenticated, data=None):
            self.is_authenticated = is_authenticated
            self.data = data

    @classmethod
    def is_active(cls):
        return cls.Meta.provider_type in current_app.config['AUTH_PROVIDERS']

    @classmethod
    def get_config(cls):
        return current_app.config['AUTH_PROVIDERS'].get(cls.Meta.provider_type)

    @classmethod
    def set_defaults(cls, app):
        config = app.config['AUTH_PROVIDERS'].get(cls.Meta.provider_type)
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

    provider_types = app.config['AUTH_PROVIDER_TYPES']
    providers = app.config['AUTH_PROVIDERS']

    app.config['AUTH_PROVIDERS'] = OrderedMultiDict()

    for config in providers:
        provider_type = config.get('type')
        if provider_type not in provider_types:
            warnings.warn("The provider type '{}' does not exist."
                          .format(provider_type))
            continue

        provider_config = provider_types[provider_type]

        provider_class = import_class(provider_config['provider'])
        config['provider_class'] = provider_class

        identity_class = import_class(provider_config['identity'])
        config['identity_class'] = identity_class

        app.config['AUTH_PROVIDERS'][config['type']] = MultiDict(config)

        provider_class.set_defaults(app)
