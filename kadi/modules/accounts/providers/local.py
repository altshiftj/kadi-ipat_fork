from sqlalchemy.exc import IntegrityError

from kadi.ext.db import db
from kadi.lib.auth.providers import AuthProviderBase
from kadi.modules.accounts.models import LocalIdentity, User
from kadi.modules.permissions.models import Role

class LocalProvider(AuthProviderBase):
    class Meta():
        name = 'local'

        defaults = {
            'title': 'Login with credentials',
            'allow_registration': False,
            'email_confirmation_required': False,
            'default_system_role': 'member',
        }

    @classmethod
    def registration_allowed(cls):
        config = cls.get_provider_config(cls.Meta.name)
        return config is not None and config.get('allow_registration', False)

    @classmethod
    def email_confirmation_required(cls):
        config = cls.get_provider_config(cls.Meta.name)
        return (config is not None
                and config.get('email_confirmation_required', False))

    @classmethod
    def needs_email_confirmation(cls, user):
        return (user.identity.type == cls.Meta.name
                and not user.identity.is_email_confirmed
                and cls.email_confirmation_required())

    def register(self, username=None, email=None, password=None,
                 system_role=None, **kwargs):
        config = self.get_provider_config(self.Meta.name)

        system_role = (system_role if system_role is not None
                       else config['default_system_role'])

        role = Role.query.filter_by(
            name=system_role,
            object=None,
            object_id=None,
        ).first()

        user = User.create()
        user.roles.append(role)

        identity = LocalIdentity.create(
            user=user,
            username=username,
            email=email,
            password=password,
        )

        try:
            db.session.flush()
        except IntegrityError:
            db.session.rollback()
            return None

        user.identity = identity

        return identity

    def authenticate(self, username=None, password=None, **kwargs):
        identity = LocalIdentity.query.filter_by(username=username).first()

        if identity and identity.check_password(password):
            return self.UserInfo(True, identity)

        return self.UserInfo(False)
