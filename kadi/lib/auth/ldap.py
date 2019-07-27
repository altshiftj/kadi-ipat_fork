from collections import namedtuple

import ldap3 as ldap

def make_servers(hosts, timeout=10, strategy='FIRST', active=True, exhaust=60):
    if not isinstance(hosts, list):
        hosts = [hosts]

    servers = []
    for host in hosts:
        try:
            server = ldap.Server(
                host,
                connect_timeout=timeout,
            )
            servers.append(server)
        except ldap.core.exceptions.LDAPInvalidServerError:
            pass

    if not servers:
        return None

    return ldap.ServerPool(
        servers,
        getattr(ldap, strategy, ldap.FIRST),
        active=active,
        exhaust=exhaust,
    )

def make_connection(servers, user=None, password=None, version=3,
                    authentication=None):
    authentication = getattr(ldap, authentication, ldap.ANONYMOUS)

    return ldap.Connection(
        servers,
        user=user,
        password=password,
        version=version,
        authentication=authentication,
        read_only=True,
        check_names=True,
    )

def unbind(connection):
    try:
        connection.unbind()
    except Exception:
        pass

def bind(connection):
    try:
        return connection.bind()
    except Exception:
        unbind(connection)
        return False

def authenticate(servers, user, password, authentication='SIMPLE', **kwargs):
    connection = make_connection(
        servers,
        user=user,
        password=password,
        authentication=authentication,
        **kwargs,
    )

    authenticated = bind(connection)

    unbind(connection)
    return authenticated

def search(servers, search_base, search_filter, attributes={},
           keep_list_attrs=False, authentication='ANONYMOUS', **kwargs):
    ldap_info = None

    connection = make_connection(
        servers,
        authentication=authentication,
        **kwargs,
    )

    if bind(connection):
        connection.search(
            search_base,
            search_filter,
            attributes=ldap.ALL_ATTRIBUTES,
        )

        if len(connection.entries) != 1:
            return None

        entry = connection.entries[0]

        results = []
        for _, ldap_attr in attributes.items():
            try:
                value = entry[ldap_attr].value
                if isinstance(value, list) and not keep_list_attrs:
                    value = value[0]

                results.append(value)
            except ldap.core.exceptions.LDAPKeyError:
                results.append(None)

        LDAPInfo = namedtuple('LDAPInfo', list(attributes.keys()))
        ldap_info = LDAPInfo(*results)

    unbind(connection)
    return ldap_info
