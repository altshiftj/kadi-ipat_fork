Development
===========

This section describes how to get a complete working environment running for
development and testing.

Installing the dependencies
---------------------------

So far, dependencies have to be installed manually.
The following sections will go through the necessary steps to install them.
If you are on Debian, Ubuntu or related Unix distributions using APT to install
packages is recommended.

Python
~~~~~~

To run the application Python 3.5+ is required which can be installed like
this:

.. code-block:: bash

  sudo apt install python3 virtualenv

`Virtualenv <https://virtualenv.pypa.io/en/latest/>`__ is highly recommended to
create an isolated environment for the application.
The rest of the documentation assumes virtualenv is installed.

Postgres
~~~~~~~~

The DBMS used for the application is
`Postgres <https://www.postgresql.org/>`__.
Every version starting from 9.4 should work and can be installed like this:

.. code-block:: bash

  sudo apt install postgresql

Elasticsearch
~~~~~~~~~~~~~

`Elasticsearch <https://www.elastic.co/products/elasticsearch>`__ is the
full-text search engine used in the application.
Currently only Version 7 is supported, which can be installed like this:

.. code-block:: bash

  wget -qO - https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo apt-key add -
  sudo apt install apt-transport-https
  echo "deb https://artifacts.elastic.co/packages/7.x/apt stable main" | sudo tee -a /etc/apt/sources.list.d/elastic-7.x.list
  sudo apt update && sudo apt install elasticsearch

To configure Elasticsearch to start automatically when the system boots the
following commands can be used:

.. code-block:: bash

  sudo systemctl enable elasticsearch.service
  sudo systemctl start elasticsearch.service

RabbitMQ
~~~~~~~~

`RabbitMQ <https://www.rabbitmq.com/>`__ is the message broker software needed
for running asynchronous tasks with Celery (a distributed task queue)
and can be installed like this:

.. code-block:: bash

  sudo apt install rabbitmq-server

Node.js
~~~~~~~

Node.js is used to manage the frontend dependencies and can be installed using:

.. code-block:: bash

  curl -sL https://deb.nodesource.com/setup_12.x | sudo bash -
  sudo apt install nodejs

Setting up a virtual environment
--------------------------------

To create a new virtual environment using virtualenv the following commands can
be used:

.. code-block:: bash

  mkdir ~/.virtualenvs
  virtualenv -p python3 ~/.virtualenvs/kadi
  source ~/.virtualenvs/kadi/bin/activate

This will create a new virtual environment using Python 3.
For all following steps concerning the application the virtual environment is
assumed to be active.

Installing Kadi4Mat
-------------------

To install the application for development, the following command has to be
used inside the project root:

.. code-block:: bash

  pip install -e .[dev]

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
Those can be either set directly on the command line or in a  ``.env`` file
residing in the project root path (more details can be found in the
`Flask Documentation
<https://flask.palletsprojects.com/en/1.1.x/cli/#environment-variables-from-dotenv>`__).

To specify how to load the application:

.. code-block:: bash

  FLASK_APP=kadi/wsgi.py

To set the correct environment for development:

.. code-block:: bash

  FLASK_ENV=development

To override any default configuration values use the following key, pointing to
a configuration file:

.. code-block:: bash

  KADI_CONFIG_FILE=/my/path/config.py

For the development environment all configuration values have default values
set which correspond to the configuration values used in this documentation,
so no further changes should be necessary.

Setting up the application
--------------------------

Before the application can be used, the frontend dependencies have to be
installed and the database has to be initialized using the Kadi CLI:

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

  celery -A kadi.celery:celery worker -B --loglevel=INFO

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

When prompted for a password, use 'kadi_test' (for the same reason as before).

For running tests, Pytest is used which should auto discover all tests
automatically and can be run using:

.. code-block:: bash

  pytest
