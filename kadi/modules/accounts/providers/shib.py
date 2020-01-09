from flask import request

from kadi.lib.auth.providers import AuthProviderBase
from kadi.lib.conversion import recode_string
from kadi.lib.db import update_object
from kadi.lib.utils import find_dict_in_list, named_tuple
from kadi.modules.accounts.models import ShibIdentity


class ShibProvider(AuthProviderBase):
    class Meta:
        provider_type = {
            'type': 'shib',
            'name': 'Shibboleth',
        }

        defaults = {
            'title': 'Login with Shibboleth',
            'env_encoding': 'latin-1',
            'sp_entity_id': '/shibboleth',
            'sp_session_initiator': '/Shibboleth.sso/Login',
            'sp_logout_initiator': '/Shibboleth.sso/Logout',
            'idp_entity_id_attr': 'Shib-Identity-Provider',
            'idp_displayname_attr': 'Meta-displayName',
            'idp_support_contact_attr': 'Meta-supportContact',
            'username_attr': 'eppn',
            'email_attr': 'mail',
            'displayname_attr': 'displayName',
            'firstname_attr': 'givenName',
            'lastname_attr': 'sn',
            'default_system_role': 'member',
            'idps': [],
        }

    @classmethod
    def _get_current_environment(cls):
        try:
            return request.environ
        except Exception:
            return {}

    @classmethod
    def _get_env_var(cls, key):
        config = cls.get_config()
        environ = cls._get_current_environment()

        value = environ.get(key)

        env_encoding = config['env_encoding']
        if env_encoding != 'utf-8':
            # Environment variables may not be utf-8 encoded (at least those
            # coming from Apache are not).
            value = recode_string(value, env_encoding)

        return value

    @classmethod
    def get_choices(cls):
        config = cls.get_config()

        choices = []
        for idp in config.getlist('idps'):
            choices.append((idp['entity_id'], idp['name']))

        choices = sorted(choices, key=lambda x: x[1])
        choices.insert(0, ('', ''))
        return choices

    @classmethod
    def get_session_initiator(cls, entity_id, target):
        config = cls.get_config()
        sp_session_initiator = config['sp_session_initiator']

        url = ('{}?entityID={}&target={}'
               .format(sp_session_initiator, entity_id, target))
        return url

    @classmethod
    def get_logout_initiator(cls, target):
        config = cls.get_config()
        sp_logout_initiator = config['sp_logout_initiator']

        url = '{}?return={}'.format(sp_logout_initiator, target)
        return url

    @classmethod
    def contains_valid_idp(cls):
        config = cls.get_config()
        environ = cls._get_current_environment()

        entity_id = environ.get(config['idp_entity_id_attr'])
        if entity_id is not None:
            idp = find_dict_in_list(
                config.getlist('idps'),
                'entity_id',
                entity_id,
            )
            return idp is not None

        return False

    @classmethod
    def get_metadata(cls):
        config = cls.get_config()

        sp_entity_id = config['sp_entity_id']
        idp_entity_id = cls._get_env_var(config['idp_entity_id_attr'])
        idp_displayname = cls._get_env_var(config['idp_displayname_attr'])
        idp_support_contact = cls._get_env_var(
            config['idp_support_contact_attr'],
        )

        if idp_support_contact is not None:
            parts = idp_support_contact.split(':', 1)
            if len(parts) > 1:
                idp_support_contact = parts[1]

        return named_tuple(
            'ShibMeta',
            sp_entity_id=sp_entity_id,
            idp_entity_id=idp_entity_id,
            idp_displayname=idp_displayname,
            idp_support_contact=idp_support_contact,
        )

    @classmethod
    def get_required_attributes(cls):
        config = cls.get_config()

        attrs = {}
        for attr in ['username_attr', 'email_attr']:
            attrs[config[attr]] = cls._get_env_var(config[attr])

        return attrs

    @classmethod
    def register(cls, *, username, email, displayname, system_role=None,
                 **kwargs):
        config = cls.get_config()
        identity = ShibIdentity.query.filter_by(username=username).first()

        if identity:
            update_object(
                identity,
                username=username,
                email=email,
            )
            return identity
        else:
            system_role = (system_role if system_role is not None
                           else config['default_system_role'])
            return cls._create_identity(
                system_role=system_role,
                identity_model=ShibIdentity,
                username=username,
                email=email,
                displayname=displayname,
            )

    @classmethod
    def authenticate(cls, **kwargs):
        config = cls.get_config()

        username = cls._get_env_var(config['username_attr'])
        email = cls._get_env_var(config['email_attr'])
        if username is None or email is None:
            return cls.UserInfo(False)

        displayname = cls._get_env_var(config['displayname_attr'])
        if displayname is None:
            firstname = cls._get_env_var(config['firstname_attr'])
            lastname = cls._get_env_var(config['lastname_attr'])

            if firstname is not None and lastname is not None:
                displayname = '{} {}'.format(firstname, lastname)

        if displayname is None:
            displayname = username

        ShibInfo = named_tuple(
            'ShibInfo',
            username=username,
            email=email,
            displayname=displayname,
        )

        return cls.UserInfo(True, ShibInfo)
