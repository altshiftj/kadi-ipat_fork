Modules
=======

This section is intended to give a brief overview about the different modules
found in :mod:`kadi.modules`. All modules follow a similar structure and many
modules also contain similar directories and files, which are described briefly
below:

api
    This directory contains the implementation of the HTTP API endpoints of a
    module. Each ``api`` directory can contain multiple subdirectories
    specifying the version of the API (see ``API_VERSIONS`` in ``config.py``
    for all possible values) in the form of
    ``v{MAJOR_VERSION}_{MINOR_VERSION}``. API versioning only becomes necessary
    for backwards incompatible changes once the first public version of the API
    has been released, which should generally be avoided if possible. However,
    the basic infrastructure to make versioning specific endpoints easier is
    implemented nonetheless in :class:`.APIBlueprint`.

    Each subdirectory contains the actual implementation of the API endpoints.
    For the sake of clarity, the code is split into multiple modules, each one
    named after which HTTP method the contained endpoints respond to.

templates
    This directory contains the HTML templates relating to each module. Some
    parts of those templates will be rendered on the server side as implemented
    in the endpoints in ``views.py``, while some other parts are rendered on
    the client side in a user's web browser.

    Any potential snippets that will be reused by multiple templates can be
    found in the ``snippets`` directory.

blueprint.py
    A `Blueprint <https://flask.palletsprojects.com/en/1.1.x/blueprints/>`__ is
    a concept of the Flask web framework to group routes, templates and static
    files together to aid with organization and reusability. Each blueprint has
    to be registered in the application and can have its own URL prefix (e.g.
    /records), template folder, etc.

core.py
    These files contain most of the logic that directly relates to each module,
    so it can be easily shared between view functions, API endpoints or other
    python modules.

forms.py
    Many of the forms rendered in the templates are static, at least partially.
    For those forms we use the `Flask-WTF
    <https://flask-wtf.readthedocs.io/en/stable/>`__ library which makes it
    easier to deal with rendering such forms in the templates as well as
    validating or converting the values sent to the server when a form is
    submitted.

    Note that some forms can contain special inputs or dynamic elements, which
    are not always easy to handle like this. Therefore the forms might not
    always include all possible inputs, instead they may be handled separately.
    Also, client-side validation (besides the basic built-in HTML5 validation)
    has to be implemented separately, if necessary.

models.py
    These files contain the different relational database models for each
    module. Each of those models is implemented as a normal python class using
    the `SQLAlchemy <https://www.sqlalchemy.org>`__ ORM library. This allows us
    to (mostly) interact with the resulting objects as if they were normal
    python objects, while any resulting SQL statements are generated
    automatically.

    Each class contains multiple attributes, which correspond to database
    columns, as well as metadata (organized inside an inner ``Meta`` class) and
    simple helper functions.

schemas.py
    The schemas are mostly used by the HTTP API to serialize or deserialize
    database models into JSON. To make this easier, the `Marshmallow
    <https://marshmallow.readthedocs.io/en/stable/>`__ is used, which makes it
    easier to automatically convert the attributes/database columns of models
    in a suitable representation, especially when relationships are involved.

views.py
    The views contain all endpoints that return HTML and/or receive data that
    was sent in an HTML form by a client. Each view function is attached to the
    respective blueprint of the module. Most view functions only get executed
    if some specific criteria for the current user is met, e.g. in the simplest
    whether the user is logged in or not.

Accounts
--------

.. automodule:: kadi.modules.accounts.providers.core
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.accounts.providers.ldap
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.accounts.providers.local
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.accounts.providers.shib
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.accounts.core
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.accounts.forms
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.accounts.schemas
   :members:
   :show-inheritance:

Collections
-----------

.. automodule:: kadi.modules.collections

Errors
------

.. automodule:: kadi.modules.errors

Groups
------

.. automodule:: kadi.modules.groups

Main
----

.. automodule:: kadi.modules.main

Notifications
-------------

.. automodule:: kadi.modules.notifications

Permissions
-----------

.. automodule:: kadi.modules.permissions

.. automodule:: kadi.modules.permissions.core
   :members:
   :show-inheritance:

Records
-------

.. automodule:: kadi.modules.records

Settings
--------

.. automodule:: kadi.modules.settings
