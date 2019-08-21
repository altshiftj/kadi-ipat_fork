import warnings

from flask import current_app
from werkzeug.datastructures import MultiDict, OrderedMultiDict

from kadi.lib.utils import import_class

class AuthProviderBase():
    class Meta():
        name = None
        defaults = {}

    class UserInfo():
        def __init__(self, is_authenticated, data=None):
            self.is_authenticated = is_authenticated
            self.data = data

    @staticmethod
    def get_provider_config(provider):
        return current_app.config['AUTH_PROVIDERS'].get(provider)

    @classmethod
    def set_defaults(cls, app):
        config = app.config['AUTH_PROVIDERS'].get(cls.Meta.name)
        for key, value in cls.Meta.defaults.items():
            config.setdefault(key, value)

    def register(self, **kwargs):
        return None

    def authenticate(self, **kwargs):
        return None

class Auth():
    def __init__(self, app=None):
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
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

            provider_type_config = provider_types[provider_type]

            provider_class = import_class(provider_type_config['provider'])
            model_class = import_class(provider_type_config['model'])

            config['provider_class'] = provider_class
            config['model_class'] = model_class

            app.config['AUTH_PROVIDERS'][config['type']] = MultiDict(config)

            provider_class.set_defaults(app)

    def register(self, provider, **kwargs):
        config = current_app.config['AUTH_PROVIDERS'].get(provider)
        if config is None:
            return None

        return config['provider_class']().register(**kwargs)

    def authenticate(self, provider, **kwargs):
        config = current_app.config['AUTH_PROVIDERS'].get(provider)
        if config is None:
            return None

        return config['provider_class']().authenticate(**kwargs)

auth = Auth()
