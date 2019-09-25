from kadi.ext.db import db
from kadi.lib.auth.providers import AuthProviderBase
from kadi.lib.db import update_object
from kadi.lib.auth.ldap import (
    bind,
    make_connection,
    make_server,
    search,
    unbind,
)
from kadi.modules.accounts.models import LDAPIdentity, User
from kadi.modules.permissions.models import Role


class LDAPProvider(AuthProviderBase):
    class Meta:
        provider_type = 'ldap'

        # TODO: Configurable mapping of roles to attribute values and groups
        defaults = {
            'title': 'Login with LDAP',
            'hosts': [],
            'auth_method': 'SIMPLE',
            'version': 3,
            'uid': 'uid',
            'users_dn': '',
            'email_attr': 'mail',
            'firstname_attr': 'givenName',
            'lastname_attr': 'sn',
            'default_system_role': 'member',
        }

    @classmethod
    def register(cls, username=None, email=None, displayname=None,
                 system_role=None, **kwargs):
        if not cls.is_active():
            return None

        config = cls.get_config()
        identity = LDAPIdentity.query.filter_by(username=username).first()

        if identity:
            update_object(
                identity,
                username=username,
                email=email,
                displayname=displayname,
            )
        else:
            system_role = (system_role if system_role is not None
                           else config['default_system_role'])

            role = Role.query.filter_by(
                name=system_role,
                object=None,
                object_id=None,
            ).first()

            user = User.create()
            user.roles.append(role)

            identity = LDAPIdentity.create(
                user=user,
                username=username,
                email=email,
                displayname=displayname,
            )
            db.session.flush()

            user.identity = identity

        return identity

    @classmethod
    def authenticate(cls, username=None, password=None, **kwargs):
        if not cls.is_active():
            return None

        config = cls.get_config()
        server = make_server(config.getlist('hosts'))

        user = '{uid}={username},{users_dn}'.format(
            uid=config['uid'],
            username=username,
            users_dn=config['users_dn'],
        )

        connection = make_connection(
            server,
            user=user,
            password=password,
            authentication=config['auth_method'],
        )

        if bind(connection):
            search_filter = '({uid}={username})'.format(
                uid=config['uid'],
                username=username,
            )

            ldap_info = search(
                connection,
                config['users_dn'],
                search_filter, {
                    'username': config['uid'],
                    'email': config['email_attr'],
                    'firstname': config['firstname_attr'],
                    'lastname': config['lastname_attr'],
                },
            )

            unbind(connection)

            if ldap_info is not None:
                return cls.UserInfo(True, ldap_info)

        return cls.UserInfo(False)
