from collections import namedtuple

import ldap3 as ldap

def make_servers(hosts, timeout=10, strategy='FIRST', active=True, exhaust=60,
                 **kwargs):
    if not isinstance(hosts, list):
        hosts = [hosts]

    servers = []
    for host in hosts:
        try:
            server = ldap.Server(
                host,
                connect_timeout=timeout,
                **kwargs,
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

def make_connection(server, user=None, password=None, version=3,
                    authentication=None, **kwargs):
    authentication = getattr(ldap, authentication, ldap.ANONYMOUS)

    return ldap.Connection(
        server,
        user=user,
        password=password,
        version=version,
        authentication=authentication,
        read_only=True,
        check_names=True,
        **kwargs,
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

def authenticate(server, user, password, authentication='SIMPLE',
                 connection=None, **kwargs):
    cleanup = False

    if not connection:
        cleanup = True
        connection = make_connection(
            server,
            user=user,
            password=password,
            authentication=authentication,
            **kwargs,
        )

    authenticated = bind(connection)

    if cleanup:
        unbind(connection)

    return authenticated

def search(server, search_base, search_filter, attributes={},
           keep_list_attrs=False, authentication='ANONYMOUS', **kwargs):
    ldap_info = None
    cleanup = False

    if not connection:
        cleanup = True
        connection = make_connection(
            server,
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

    if cleanup:
        unbind(connection)

    return ldap_info
