"""This package contains all code relevant for user accounts.

Users can have one or multiple identities that they can log in with. Each
identity has to be of a specific type (e.g. local, ldap, shibboleth) where each
type has a model as well as a provider, which are configured as
``AUTH_PROVIDER_TYPES`` in ``config.py`` (the models are called *identity*
here). All providers can be found in :mod:`kadi.modules.accounts.providers`).
Each provider contains functionality to register and authenticate a user (at
the least), while the corresponding models (defined in ``models.py``) represent
the necessary attributes like username or email address as stored in the
database.
"""
