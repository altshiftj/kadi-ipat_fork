.. _installation-production-updating:

Updating the application
========================

This section describes how to update an existing Kadi4Mat installation. It is
highly recommended to always keep a productive Kadi4Mat installation up to
date.

Preparations
------------

.. warning::
    It is generally recommended to create an up-to-date :ref:`backup
    <installation-production-backup>` of at least the database before updating
    the application.

Before performing the update, it is highly recommended to take a look at the
:ref:`release history <release-history>` to be informed about any (potentially
breaking) changes between versions. The current version that a Kadi4Mat
installation uses can be retrieved in different ways:

* Via the *Information* tab in the sysadmin web interface, which will also show
  whether the current version is up to date. See :ref:`Configuration
  <installation-configuration>` for more information about this interface.
* Via the web interface at the bottom left of the *About* page when being
  logged in.
* Via the Kadi API using the ``/api/info`` endpoint. See also :ref:`HTTP API
  <httpapi>`.
* Via the Kadi CLI directly on the server:

    .. code-block:: bash

        sudo su - kadi # Switch to the kadi user
        kadi --version # Get the current Kadi version

Performing the update
---------------------

When updating Kadi4Mat, it is recommended to first stop the celery services and
afterwards the web and application server:

.. code-block:: bash

    sudo systemctl stop kadi-celery kadi-celerybeat
    sudo systemctl stop apache2 uwsgi

Afterwards, the application can be updated:

.. code-block:: bash

    sudo su - kadi      # Switch to the kadi user
    pip install kadi -U # Update the application code
    kadi db upgrade     # Upgrade the database schema

Finally, all services can be started again:

.. code-block:: bash

    sudo systemctl start apache2 uwsgi kadi-celery kadi-celerybeat
