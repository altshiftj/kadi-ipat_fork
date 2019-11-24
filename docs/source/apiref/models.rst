Models
======

This project uses `SQLAlchemy <https://www.sqlalchemy.org>`__ as it’s ORM, as
already described in the previous section, so all database models have
corresponding python classes. The models can be found either in :mod:`kadi.lib`
or inside their respective module inside :mod:`kadi.modules`, depending on how
general the model is.

General
-------

.. automodule:: kadi.lib.api.models
   :members:

.. automodule:: kadi.lib.revisions.models
   :members:

.. automodule:: kadi.lib.tags.models
   :members:

.. automodule:: kadi.lib.tasks.models
   :members:

Modules
-------

.. automodule:: kadi.modules.accounts.models
   :members:

.. automodule:: kadi.modules.collections.models
   :members:

.. automodule:: kadi.modules.groups.models
   :members:

.. automodule:: kadi.modules.notifications.models
   :members:

.. automodule:: kadi.modules.permissions.models
   :members:

.. automodule:: kadi.modules.records.models
   :members:

.. automodule:: kadi.modules.settings.models
   :members:
