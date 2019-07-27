from kadi.lib.auth.providers import AuthProviderBase

class ShibProvider(AuthProviderBase):
    class Meta():
        name = 'shib'
        defaults = {
            'title': 'Login with Shibboleth',
            'institutions': [],
            'default_system_role': 'member',
        }

    @classmethod
    def get_choices(cls):
        config = cls.get_provider_config(cls.Meta.name)

        choices = []
        choices.insert(0, ('', 'Please select your institution...'))
        return choices

    def register(self, **kwargs):
        config = self.get_provider_config(self.Meta.name)
        return None

    def authenticate(self, **kwargs):
        config = self.get_provider_config(self.Meta.name)
        return None
