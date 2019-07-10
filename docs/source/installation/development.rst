.. include:: /substitutions.rst

Development
===========

This section describes how to get a complete working environment running for development and testing.

1. Installing the dependencies
------------------------------

So far, dependencies have to be installed manually. The following sections walk through the necessary steps to install them. If you are on Debian, Ubuntu or related Unix distributions using APT is recommended if possible.

Python
~~~~~~

To run the application Python 3.5+ is required and can be installed like this:

.. parsed-literal::

  sudo apt install python3 virtualenv

Virtualenv is highly recommended to create an isolated environment for the application. The rest of the documentation assumes virtualenv is installed.

Postgres
~~~~~~~~

The DBMS used for the application is Postgres. Every version starting from 9.4 should work and can be installed like this:

.. parsed-literal::

  sudo apt install postgresql

Elasticsearch
~~~~~~~~~~~~~

Elasticsearch is the full-text search engine used in the application. Currently only Version 7 is supported, which can be installed like this:

.. parsed-literal::

  wget -qO - https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo apt-key add -
  sudo apt-get install apt-transport-https
  echo "deb https://artifacts.elastic.co/packages/7.x/apt stable main" | sudo tee -a /etc/apt/sources.list.d/elastic-7.x.list
  sudo apt-get update && sudo apt-get install elasticsearch

To configure Elasticsearch to start automatically when the system boots up use:

.. parsed-literal::

  sudo systemctl enable elasticsearch.service
  sudo systemctl start elasticsearch.service

RabbitMQ
~~~~~~~~

RabbitMQ is the message broker software needed for running asynchronous tasks with Celery and can be installed like this:

.. parsed-literal::

  sudo apt install rabbitmq-server

Java
~~~~

A Java Runtime Environment is also needed to run some external tools:

.. parsed-literal::

  sudo apt install openjdk-8-jre

2. Setting up a virtual environment
-----------------------------------

To create a new virtual environment using virtualenv the following commands can be used:

.. parsed-literal::

  mkdir ~/.virtualens
  virtualenv -p python3 |venv|
  source |venv|/bin/activate

For all following steps concerning the application the virtual environment should be active.

3. Installing Kadi4Mat
----------------------

For development the application should be installed in editable mode. The following command has to be used inside the project root:

.. parsed-literal::

  pip install -e .[dev]

Editable mode (-e) simply creates a link to the sources so changes are reflected immediately while [dev] includes the development dependencies defined in ``setup.py``.

4. Configuration
----------------

Postgres
~~~~~~~~

To set up Postgres, a user and a database belonging to that user have to be created:

.. parsed-literal::

  sudo -u postgres createuser -P kadi
  sudo -u postgres createdb -O kadi kadi -E utf-8

RabbitMQ
~~~~~~~~

RabbitMQ uses virtual hosts to manage permissions. Such a virtual host has to be created first, afterwards a new user can be given the appropriate permissions for it. It is best to delete the guest user as well that exists per default:

.. parsed-literal::

  sudo rabbitmqctl delete_user guest
  sudo rabbitmqctl add_user kadi <password>
  sudo rabbitmqctl add_vhost kadi
  sudo rabbitmqctl set_permissions -p kadi kadi ".*" ".*" ".*"

Kadi4Mat
~~~~~~~~

Some environment variables need to be set in order to use the application and the correct configuration. Those can be either set directly on the command line or in a  ``.env`` file residing in the project root path (see the `Flask Documentation <http://flask.pocoo.org/docs/1.0/cli/#environment-variables-from-dotenv>`_ for more details).

To specify how to load the application:

.. parsed-literal::

  FLASK_APP=kadi/wsgi.py

To set the correct environment for development usage:

.. parsed-literal::

  FLASK_ENV=development

To override any default configuration values use the following key, pointing to a configuration file (the file extension does not actually matter):

.. parsed-literal::

  KADI_CONFIG_FILE=/my/path/config.py

For the development environment, all configuration values have default values set. If the above configuration steps for Postgres, RabbitMQ etc. were done as shown then everything should work without any configuration changes. To see all current configuration keys take a look at ``kadi/config.py`` for now.

5. Setting up the application
-----------------------------

Before the application can be used, the database has to be initialized using:

.. parsed-literal::

  kadi db init

To see other potential useful commands just type in:

.. parsed-literal::

  kadi

6. Running the application
--------------------------

The application uses the Flask microframework which includes a lightweight development server. Run it using the flask CLI (which also provides other useful commands):

.. parsed-literal::

  flask run

The application uses Celery for running asynchronous background tasks which can be started using:

.. parsed-literal::

  celery -A kadi.celery:celery worker --loglevel=INFO

To use periodic tasks start Celery beat like this:

.. parsed-literal::

  celery -A kadi.celery:celery beat --loglevel=INFO

Alternatively, for development both the Celery worker and beat can be started in a single process like this:

.. parsed-literal::

  celery -A kadi.celery:celery worker -B --loglevel=INFO

7. Testing
----------

For testing a separate database should be used. The setup is the same as before:

.. parsed-literal::

  sudo -u postgres createuser -P kadi_test
  sudo -u postgres createdb -O kadi_test kadi_test -E utf-8

As a test framework pytest is used which should auto discover all tests and can be run using:

.. parsed-literal::

  pytest

To test sending emails without using an actual STMP server the following can be used to simply print the emails on the terminal:

.. parsed-literal::

  python -m smtpd -n -c DebuggingServer localhost:8025

8. Documentation
----------------

For building the documentation use the Makefile in the ``docs`` directory:

.. parsed-literal::

  make clean html

The documentation will be in ``build/html``.
