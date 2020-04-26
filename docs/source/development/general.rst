General
=======

This section describes some generally useful information for development.
Before reading, make sure you have a working :ref:`development environment
<installation-development>`.

Tools
-----

.. _development-general-cli:

Command line interfaces
~~~~~~~~~~~~~~~~~~~~~~~

There are two command line interfaces for running different tools or utility
functions. These can be used running the following commands (again with an
active virtual environment):

.. code-block:: bash

  flask # Flask CLI
  kadi # Kadi CLI

Running them will give a list of all available subcommands. The first CLI comes
from Flask itself (see `Command Line Interface
<https://flask.palletsprojects.com/en/1.1.x/cli/>`__ and also `Working with the
Shell <https://flask.palletsprojects.com/en/1.1.x/shell/>`__) and also includes
commands added by Flask extensions, while the Kadi CLI contains all
application-specific commands (see also :ref:`cli
<apiref-project_structure-cli>`).

The Kadi CLI also ensures that each command runs inside an application context,
i.e. all commands will have access to the application's configuration, which
can be modified as usual by changing the environment or overriding default
configuration values (see :ref:`Configuring Kadi4Mat
<installation-development-configuration-kadi4mat>`). For this reason, some
(sub)commands are simply wrappers over existing ones, making their use easier
in certain scenarios or environments.

.. _development-tools-editorconfig:

Scripts
~~~~~~~

Some additional utility scripts that are not part of the CLI can be found in
the :file:`bin` directory in the project's root directory. Generally, each
script should offer a helpful description when running it with ``--help``, for
example:

.. code-block:: bash

  bin/apply_license.py --help

Note that running a script might also require having an active virtual
environment.

EditorConfig
~~~~~~~~~~~~

For general editor settings related to coding style, line endings etc. (also
concerning other languages used in the application), the :file:`.editorconfig`
file can be used in combination with an editor/plugin that supports it. For
more information, take a look at the `EditorConfig
<https://editorconfig.org/>`__ documentation. Also take a look at the
:ref:`Style guide <development-style_guide>`.

Pylint
~~~~~~

`Pylint <https://www.pylint.org/>`__ is a static code analysis tool for Python,
which is also included as a dev dependency in :file:`setup.py`. It can be used
on the command line to aid with detecting some common programming or style
guide mistakes, even if not using an IDE that already does that. It can be used
for the whole ``kadi`` package by running the following:

.. code-block:: bash

  pylint kadi --disable=fixme

Pylint will use the configuration specified in the :file:`.pylintrc` file in
the application's root directory. The most interesting value in there is the
``disable`` key found in the ``[MESSAGES CONTROL]`` section, which suppresses
some messages that we generally propably do not need to care about. This list
can be extended as seen in the example call above, which would exclude all
messages about 'TODO'-comments. The inverse operation can be achieved by using
the ``--enable`` option.

Some modules also contain code that should never be checked for certain things.
Using certain comments, one can instruct Pylint to skip such code, e.g. the
following line will not raise a message for an unused import statement:

.. code-block:: python3

  import something # pylint: disable=unused-import

Backend
-------

Adjusting or adding database models
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When adding a new model or adjusting an existing one, a new migration script
has to be created to update the database schema (see also :ref:`migrations
<apiref-project_structure-migrations>`). To automatically generate such a
script, the following command can be used:

.. code-block:: bash

  flask db migrate -m "Add some new table"

The resulting code of the migration script should be checked and adjusted
accordingly. Afterwards, the database can be upgraded by running the following
command:

.. code-block:: bash

  flask db upgrade

Note that when adjusting existing models further steps may be necessary to
potentially migrate any existing data as well.

Frontend
--------

Using npm
~~~~~~~~~

When using npm, e.g. for installing new packages, it is recommended to use the
npm wrapper provided by the Kadi CLI:

.. code-block:: bash

  kadi npm install <library>

This is just a convenience command which ensures that the correct prefix is
being used for the directory the assets reside in, i.e. all subcommands needing
access to things like the :file:`package.json` file should then work without
telling them where to find it.

Writing frontend code
~~~~~~~~~~~~~~~~~~~~~

When writing frontend code, it is recommended to run the following in a
separate terminal:

.. code-block:: bash

  kadi assets watch

This way, changes to existing files will be detected and the resulting bundles
will be rebuilt automatically. When adding new files, the command might have to
be restarted to pick them up, depending on which directory the files reside in.
