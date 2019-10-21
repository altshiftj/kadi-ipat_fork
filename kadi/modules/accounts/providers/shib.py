from kadi.lib.auth.providers import AuthProviderBase


class ShibProvider(AuthProviderBase):
    class Meta:
        provider_type = {
            'type': 'shib',
            'name': 'Shibboleth',
        }

        defaults = {
            'title': 'Login with Shibboleth',
            'institutions': [],
            'default_system_role': 'member',
        }

    @classmethod
    def get_choices(cls):
        choices = []
        choices.insert(0, ('', 'Please select your institution'))
        return choices

    @classmethod
    def register(cls, **kwargs):
        return None

    @classmethod
    def authenticate(cls, **kwargs):
        return None
