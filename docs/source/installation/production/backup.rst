.. _installation-production-backup:

Backing up the application
==========================

Aside from backing up the installed application and configuration files itself, it is
important to regularly create backups of the database and locally stored files in
production environments. The following sections highlight some useful tools and the
relevant configuration values of Kadi4Mat in order to get started.

.. warning::
    In order to keep the database and file system used to store local files in sync,
    both backups should always be performed simultaneously.

Database backups
----------------

As PostgreSQL is used as database system, the ``pg_dump`` utility provided by PostgreSQL
can be used to create backups of the database, which can later be restored again using
``pg_restore``. The concrete backup command to run depends on the specific way the
backup should be performed and on the installed version of PostgreSQL.

The following commands show just one example of how to use ``pg_dump``, including some
initial setup, assuming the directory ``/mnt/backups/kadi`` exists and has the correct
permissions to be used by the ``kadi`` user:

.. code-block:: bash

    sudo su - kadi                                                          # Switch to the kadi user
    echo "<host>:<port>:<database>:<user>:<password>" > ~/.pgpass           # Create a PostgreSQL password file
    chmod 600 ~/.pgpass                                                     # Give the password file the correct permissions
    pg_dump -Fc -h <host> -U <user> -f /mnt/backups/kadi/db.dump <database> # Perform the actual backup

The PostgreSQL password file and the actual backup command require some parameters that
depend on the ``SQLALCHEMY_DATABASE_URI`` configuration value as specified in the Kadi
configuration file. Please see :ref:`Configuration <installation-configuration>` for
details. Based on the example above, the following command could be used to restore the
backed up database contents, assuming the specified database has been created as usual
and is still empty:

.. code-block:: bash

    pg_restore -h <host> -U <user> -d <database> /mnt/backups/kadi/db.dump

For more details about ``pg_dump`` and ``pg_restore``, please see the official
documentation, e.g. the `following
<https://www.postgresql.org/docs/current/backup-dump.html>`__ for the current PostgreSQL
version.

When restoring from backup, the search indices may need to be recreated based on the
database contents, unless Elasticsearch is hosted or backed up separately. The following
command can be used to perform this task:

.. code-block:: bash

    sudo su - kadi      # Switch to the kadi user
    kadi search reindex # Recreate and -populate the search indices

In case any old indices still exist, these should still be searchable until the command
finishes (in case the application is already running while performing the operation).
Once the command finishes, the old indices are deleted and switched with the new ones
afterwards. Note that interrupting the command may lead to orphaned indices being
created, which can be deleted manually by using:

.. code-block:: bash

    sudo su - kadi             # Switch to the kadi user
    kadi search ls             # List all search indices
    kadi search remove <index> # Remove all search indices specified by <index>

For more detailed information, please also refer to the official `Elasticsearch
<https://www.elastic.co/elasticsearch>`__ documentation.

File backups
------------

In order to backup the actual files, namely all locally stored files as well as
miscellaneous uploads (e.g. profile or group pictures), the contents stored in
``STORAGE_PATH`` and ``MISC_UPLOADS_PATH`` are relevant. Both configuration values are
again specified in the Kadi configuration file, please see :ref:`Configuration
<installation-configuration>` for details.

When restoring from backup, in order to check for file-related inconsistencies, the
following command may be used:

.. code-block:: bash

    sudo su - kadi   # Switch to the kadi user
    kadi files check # Check for any inconsistencies

Running this command will check each file, upload and temporary file stored in the
database as well as the configured local storage path (``STORAGE_PATH``) for
inconsistencies. Note that running it might take a while to complete, depending on the
amount of data.
