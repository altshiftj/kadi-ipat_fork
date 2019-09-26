Development
===========

This section describes how to get a complete working environment running for
development and testing.

.. include:: _dependencies.rst

Installing Kadi4Mat
-------------------

To create and activate a new virtual environment for the application, the
following commands can be used:

.. code-block:: bash

  mkdir ${HOME}/kadi
  virtualenv -p python3 ${HOME}/kadi/venv
  source ${HOME}/kadi/venv/bin/activate

This will create a new virtual environment using Python 3 in the current user's
home directory (which can of course be changed if this is not desirable).
For all following steps the virtual environment is assumed to be active.

To install the application, the following command can be used (assuming the
code was checked out into the ``${HOME}/kadi/src`` directory):

.. code-block:: bash

  pip install -e ${HOME}/kadi/src[dev]

This will install the application in editable mode, which simply creates a link
to the sources so all changes are reflected in the installed package
immediately.
Using [dev] includes the development dependencies defined in ``setup.py``.

Configuration
-------------

Postgres
~~~~~~~~

To set up Postgres, a user and a database belonging to that user have to be
created:

.. code-block:: bash

  sudo -u postgres createuser -P kadi
  sudo -u postgres createdb -O kadi kadi -E utf-8

When prompted for a password, use 'kadi'. This way, the default configuration
of the application does not need to be changed later on.

RabbitMQ
~~~~~~~~

RabbitMQ uses virtual hosts to manage permissions.
Such a virtual host has to be created first, afterwards a new user can be given
the appropriate permissions for it.
It is best to delete the guest user as well that exists per default:

.. code-block:: bash

  sudo rabbitmqctl delete_user guest
  sudo rabbitmqctl add_user kadi kadi
  sudo rabbitmqctl add_vhost kadi
  sudo rabbitmqctl set_permissions -p kadi kadi ".*" ".*" ".*"

Kadi4Mat
~~~~~~~~

Some environment variables need to be set in order to use the application and
the correct configuration.
Those can be either set directly on the command line each time or in a ``.env``
file (which needs to be created first) residing in the project root path (more
details about this can be found in the `Flask CLI Documentation
<https://flask.palletsprojects.com/en/1.1.x/cli/#environment-variables-from
-dotenv>`__).

To specify how to load the application:

.. code-block:: bash

  export FLASK_APP=${HOME}/kadi/src/kadi/wsgi.py

To set the correct environment for development:

.. code-block:: bash

  export FLASK_ENV=development

To override any default configuration values:

.. code-block:: bash

  export KADI_CONFIG_FILE=${HOME}/kadi/config/development.py

The ``KADI_CONFIG_FILE`` variable needs to point to a valid configuration file
(which also needs to be created first).

Alternatively, if using an ``.env`` file instead:

.. code-block:: none

  FLASK_APP=${HOME}/kadi/src/kadi/wsgi.py
  FLASK_ENV=development
  KADI_CONFIG_FILE=${HOME}/kadi/config/development.py

For the development environment all configuration values have default values
set which correspond to the configuration values used in this documentation,
so no further changes should be necessary.
See :ref:`Configuring Kadi4Mat in a Production Environment
<production-configuration-kadi4mat>` for an example of how some configuration
values may be overridden.

Setting up the application
--------------------------

Before the application can be used, the frontend dependencies have to be
installed and the database has to be initialized using the Kadi command line
interface (CLI):

.. code-block:: bash

  kadi assets setup
  kadi db init

The Kadi CLI also includes some other commands which may be helpful for
development and testing. For example, the following can be used to set up some
initial local dummy users and data:

.. code-block:: bash

  kadi db test-data

The three main users useful for testing are:

========   =========   =================================
Username   Password    System Role
========   =========   =================================
admin      admin123    Admin  (Can do anything)
member     member123   Member (Can create new resources)
guest      guest123    Guest  (Read only access)
========   =========   =================================

Running the application
-----------------------

The application uses the Flask microframework which includes a lightweight
development server.
This server can be run using the Flask CLI (which also provides other useful
commands for development, as well as some added by extensions, as seen in the
`Flask CLI Documentation <https://flask.palletsprojects.com/en/1.1.x/cli/>`__):

.. code-block:: bash

  flask run

Afterwards the application should run locally on port 5000:

.. code-block:: bash

  firefox http://localhost:5000

To be able to run asynchronous background tasks with Celery, the following
command can be used:

.. code-block:: bash

  kadi celery worker -B --loglevel=INFO

This will start the normal Celery worker as well as Celery beat (used for
periodic tasks) in a single process, which is convenient for development.

To test sending emails without using an actual SMTP server, the following can
be used to simply print the emails on the terminal instead:

.. code-block:: bash

  python -m smtpd -n -c DebuggingServer localhost:8025

Testing the application
-----------------------

For testing, a separate database needs to be created.
The setup is similar to before:

.. code-block:: bash

  sudo -u postgres createuser -P kadi_test
  sudo -u postgres createdb -O kadi_test kadi_test -E utf-8

When prompted for a password, use 'kadi_test' (again so the default
configuration can be used).

For running tests, Pytest is used which should auto discover all tests
automatically and can be run using:

.. code-block:: bash

  pytest

Building the documentation
--------------------------

Building the documentation requires some additional dependencies.
Assuming those were not already installed as described in ``README.md``, they
can also be installed using pip:

.. code-block:: bash

 pip install -e .[docs]

The source files of the documentation can be found in ``docs``.
Generating HTML from those files can be done using:

.. code-block:: bash

  make -C docs/ html

The generated documentation can be found inside the ``build/html`` directory:

.. code-block:: bash

  firefox docs/build/html/index.html
