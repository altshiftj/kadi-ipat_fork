from collections import namedtuple

from flask import current_app
import ldap3 as ldap

def bind(connection):
    try:
        return connection.bind()
    except Exception as e:
        current_app.logger.exception(e)
        unbind(connection)
        return False

def unbind(connection):
    try:
        connection.unbind()
    except Exception:
        pass

def make_server(hosts, strategy='FIRST', active=2, exhaust=60, **kwargs):
    if not isinstance(hosts, list):
        hosts = [hosts]

    servers = []
    for host in hosts:
        try:
            server = ldap.Server(
                host,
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

def make_connection(server, version=3, authentication='ANONYMOUS',
                    read_only=True, check_names=True, **kwargs):
    return ldap.Connection(
        server,
        version=version,
        authentication=getattr(ldap, authentication, ldap.ANONYMOUS),
        read_only=read_only,
        check_names=check_names,
        **kwargs,
    )

def search(connection, search_base, search_filter, attributes_map=None,
           keep_list_attrs=False):
    if not connection.bound and not bind(connection):
        return None

    attributes_map = attributes_map if attributes_map is not None else {}

    connection.search(
        search_base,
        search_filter,
        attributes=ldap.ALL_ATTRIBUTES,
    )

    if len(connection.entries) != 1:
        return None

    entry = connection.entries[0]

    results = []
    for _, ldap_attr in attributes_map.items():
        try:
            value = entry[ldap_attr].value
            if isinstance(value, list) and not keep_list_attrs:
                value = value[0]

            results.append(value)
        except ldap.core.exceptions.LDAPKeyError:
            results.append(None)

    LDAPInfo = namedtuple('LDAPInfo', list(attributes_map.keys()))
    return LDAPInfo(*results)
