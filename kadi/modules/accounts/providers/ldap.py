from kadi.lib.auth.ldap import (
    bind,
    make_connection,
    make_server,
    search,
    unbind,
)
from kadi.lib.auth.providers import AuthProviderBase
from kadi.lib.db import update_object
from kadi.lib.utils import named_tuple
from kadi.modules.accounts.models import LDAPIdentity


class LDAPProvider(AuthProviderBase):
    class Meta:
        provider_type = {
            'type': 'ldap',
            'name': 'LDAP',
        }

        defaults = {
            'title': 'Login with LDAP',
            'hosts': [],
            'auth_method': 'SIMPLE',
            'version': 3,
            'users_dn': '',
            'username_attr': 'uid',
            'email_attr': 'mail',
            'displayname_attr': 'displayName',
            'firstname_attr': 'givenName',
            'lastname_attr': 'sn',
            'default_system_role': 'member',
        }

    @classmethod
    def register(cls, username=None, email=None, displayname=None,
                 system_role=None, **kwargs):
        config = cls.get_config()
        identity = LDAPIdentity.query.filter_by(username=username).first()

        if identity:
            update_object(
                identity,
                username=username,
                email=email,
                displayname=displayname,
            )
            return identity
        else:
            system_role = (system_role if system_role is not None
                           else config['default_system_role'])
            return cls._create_identity(
                system_role=system_role,
                identity_model=LDAPIdentity,
                username=username,
                email=email,
                displayname=displayname,
            )

    @classmethod
    def authenticate(cls, username=None, password=None, **kwargs):
        config = cls.get_config()
        server = make_server(config.getlist('hosts'))

        user = '{}={},{}'.format(
            config['username_attr'],
            username,
            config['users_dn'],
        )

        connection = make_connection(
            server,
            user=user,
            password=password,
            authentication=config['auth_method'],
        )

        if bind(connection):
            search_filter = '({}={})'.format(config['username_attr'], username)
            attribute_map = {
                'username': config['username_attr'],
                'email': config['email_attr'],
                'displayname': config['displayname_attr'],
                'firstname': config['firstname_attr'],
                'lastname': config['lastname_attr'],
            }

            results = search(
                connection,
                config['users_dn'],
                search_filter,
                attribute_map,
            )

            unbind(connection)

            username = results['username']
            email = results['email']
            if username is None or email is None:
                return cls.UserInfo(False)

            displayname = results['displayname']
            if displayname is None:
                firstname = results['firstname']
                lastname = results['lastname']

                if firstname is not None and lastname is not None:
                    displayname = '{} {}'.format(firstname, lastname)

            if displayname is None:
                displayname = username

            LDAPInfo = named_tuple(
                'LDAPInfo',
                username=username,
                email=email,
                displayname=displayname,
            )
            return cls.UserInfo(True, LDAPInfo)

        return cls.UserInfo(False)
