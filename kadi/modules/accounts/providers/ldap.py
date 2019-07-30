from kadi.ext.db import db
from kadi.lib.auth.providers import AuthProviderBase
from kadi.lib.db import update_object
from kadi.lib.auth.ldap import (
    authenticate as _authenticate,
    make_servers,
    search,
)
from kadi.modules.accounts.models import LDAPIdentity, User
from kadi.modules.permissions.models import Role

class LDAPProvider(AuthProviderBase):
    class Meta():
        name = 'ldap'
        defaults = {
            'title': 'Login with LDAP',
            'hosts': [],
            'auth_method': 'AUTH_SIMPLE',
            'version': 3,
            'timeout': 10,
            'uid': 'uid',
            'users_dn': '',
            'email_attr': 'mail',
            'firstname_attr': 'givenName',
            'lastname_attr': 'sn',
            'default_system_role': 'member',
        }
        # TODO: Configurable mapping of roles to attribute values and groups

    def register(self, username=None, email=None, displayname=None,
                 system_role=None, **kwargs):
        config = self.get_provider_config(self.Meta.name)

        identity = LDAPIdentity.query.filter_by(
            username=username,
        ).first()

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

    def authenticate(self, username=None, password=None, **kwargs):
        config = self.get_provider_config(self.Meta.name)

        servers = make_servers(
            config.getlist('hosts'),
            timeout=config['timeout'],
        )

        user = '{uid}={username},{users_dn}'.format(
            uid=config['uid'],
            username=username,
            users_dn=config['users_dn'],
        )

        if _authenticate(servers, user, password):
            search_filter = '({uid}={username})'.format(
                uid=config['uid'],
                username=username,
            )

            ldap_info = search(servers, config['users_dn'], search_filter, {
                'username': config['uid'],
                'email': config['email_attr'],
                'firstname': config['firstname_attr'],
                'lastname': config['lastname_attr'],
            })

            return self.UserInfo(True, ldap_info)

        return self.UserInfo(False)
