Models
======

This project uses `SQLAlchemy <https://www.sqlalchemy.org>`__ as it’s ORM, as
already described in the previous section, so all database models have
corresponding python classes. The models can be found either in :mod:`kadi.lib`
or inside their respective module inside :mod:`kadi.modules`, depending on how
general the model is, but always in a ``models.py`` file.

General
-------

.. automodule:: kadi.lib.api.models
   :members:
   :show-inheritance:

.. automodule:: kadi.lib.revisions.models
   :members:
   :show-inheritance:

.. automodule:: kadi.lib.tags.models
   :members:
   :show-inheritance:

.. automodule:: kadi.lib.tasks.models
   :members:
   :show-inheritance:

Modules
-------

.. automodule:: kadi.modules.accounts.models
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.collections.models
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.groups.models
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.notifications.models
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.permissions.models
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.records.models
   :members:
   :show-inheritance:

.. automodule:: kadi.modules.settings.models
   :members:
   :show-inheritance:
