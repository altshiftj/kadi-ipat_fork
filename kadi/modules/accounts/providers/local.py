from kadi.lib.auth.providers import AuthProviderBase
from kadi.modules.accounts.models import LocalIdentity


class LocalProvider(AuthProviderBase):
    class Meta:
        provider_type = {
            'type': 'local',
            'name': 'Local',
        }

        defaults = {
            'title': 'Login with credentials',
            'allow_registration': False,
            'email_confirmation_required': False,
            'default_system_role': 'member',
        }

    @classmethod
    def registration_allowed(cls):
        config = cls.get_config()
        return cls.is_active() and config['allow_registration']

    @classmethod
    def email_confirmation_required(cls):
        config = cls.get_config()
        return cls.is_active() and config['email_confirmation_required']

    @classmethod
    def register(cls, username=None, email=None, displayname=None,
                 password=None, system_role=None, **kwargs):
        config = cls.get_config()
        system_role = (system_role if system_role is not None
                       else config['default_system_role'])

        return cls._create_identity(
            system_role=system_role,
            identity_model=LocalIdentity,
            username=username,
            displayname=displayname,
            email=email,
            password=password,
        )

    @classmethod
    def authenticate(cls, username=None, password=None, **kwargs):
        identity = LocalIdentity.query.filter_by(username=username).first()

        if identity and identity.check_password(password):
            return cls.UserInfo(True, identity)

        return cls.UserInfo(False)
