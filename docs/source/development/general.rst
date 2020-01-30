General development
===================

This section describes some generally useful information when writing new code
for either backend or frontend. Before reading, make sure you have a working
:ref:`development environment <installation-development>`.

Backend
-------

Command line interfaces
~~~~~~~~~~~~~~~~~~~~~~~

There are actually two command line interfaces for running different utility
functions useful for development, generating configuration, etc. These can be
used running the following commands (again with an active virtual environment):

.. code-block:: bash

  flask # Flask CLI
  kadi # Kadi CLI

Running them will give a list of all available subcommands. The first CLI comes
from Flask itself (see `Command Line Interface
<https://flask.palletsprojects.com/en/1.1.x/cli/>`__ and also `Working with the
Shell <https://flask.palletsprojects.com/en/1.1.x/shell>`__), while the other
one contains all application specific commands (see also
:ref:`cli <apiref-project_structure-cli>`).

Some (sub)commands will be identical, see the next section for an example and
an explanation.

Adjusting or adding database models
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When adding a new model or adjusting an existing one, a new migration script
has to be created to update the database schema (see also :ref:`migrations
<apiref-project_structure-migrations>`). To automatically generate such a
script, the following command can be used:

.. code-block:: bash

  flask db migrate -m "Add some new table"

The resulting code of the migration script should be checked and adjusted
accordingly. Afterwards, the database can be upgraded by running either of the
following commands:

.. code-block:: bash

  flask db upgrade
  # or
  kadi db upgrade

The second command is simply a wrapper of the upgrade command for ease of use
in production environments, since it automatically uses the correct application
object normally specified using ``FLASK_APP`` with all its configuration.

Note that when adjusting existing models further steps may be necessary to
potentially migrate any data as well.

Frontend
--------

Writing frontend code
~~~~~~~~~~~~~~~~~~~~~

When writing frontend code, it is recommended to run the following in a
separate terminal:

.. code-block:: bash

  kadi assets watch

This way, changes to existing files will be detected and the resulting bundles
will be rebuilt automatically. When adding new files, the command might have to
be restarted to pick them up, depending on which directory the files reside in.

Adding new dependencies
~~~~~~~~~~~~~~~~~~~~~~~

When adding new frontend dependencies using npm, the correct prefix needs to be
specified like the following:

.. code-block:: bash

  npm install <library> --prefix kadi/assets

This assures that the dependency will be installed in the correct directory and
added to the existing :file:`package.json` file. The same needs to be done for
all other npm subcommands needing access to :file:`package.json` or
:file:`package-lock.json` (see also :ref:`assets
<apiref-project_structure-assets>`).

Tools
-----

EditorConfig
~~~~~~~~~~~~

For general editor settings related to coding style, line endings etc. (also
concerning other languages used in the application), the :file:`.editorconfig`
file can be used in combination with an editor/plugin that supports it. For
more information, take a look at `EditorConfig <https://editorconfig.org/>`__.
See also the :ref:`Style guide <development-style_guide>`.

Pylint
~~~~~~

`Pylint <https://www.pylint.org/>`__ is a static code analysis tool for Python,
which is also included as a dev dependency in :file:`setup.py`. It can be used
on the command line to aid with detecting common programming mistakes, even if
not using an IDE that already does that. For example, the following can be used
to detect unused import statements (marked as W0611 in pylint) in the whole
``kadi`` package:

.. code-block:: bash

  pylint --disable=all --enable=W0611 kadi
