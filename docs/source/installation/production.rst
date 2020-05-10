Production
==========

This section describes how to deploy Kadi4Mat in a production environment. Note
that since the application is not available in the Python Package Index yet, it
has to be installed from source (leading to some additional, manual steps).

.. note::

  The described steps cover installing and setting up the application and its
  dependencies. However, keep in mind that, once deployed, there are other
  aspects to consider as well, most importantly securing the server and
  services (e.g. keeping packages up to date, using a firewall, ...) and
  regularly creating backups of the database and files.

.. include:: _dependencies.rst

uWSGI
~~~~~

`uWSGI <https://uwsgi-docs.readthedocs.io/en/latest/>`__ is an application
server implementing the WSGI interface, used to serve the actual python
application. It can be installed like this:

.. code-block:: bash

  sudo apt install uwsgi uwsgi-plugin-python3

The python3 plugin is needed as well, since the distro-supplied uWSGI package
is built in a modular way.

Apache
~~~~~~

The `Apache HTTP Server <https://httpd.apache.org>`__ is used as a reverse
proxy server in front of uWSGI, handling the actual HTTP requests. The server
as well as all additionally required modules can be installed like this:

.. code-block:: bash

  sudo apt install apache2 libapache2-mod-proxy-uwsgi libapache2-mod-xsendfile

Installing Kadi4Mat
-------------------

Before installing the application, it is best to create a dedicated user that
the application and all required services will run under:

.. code-block:: bash

  sudo adduser kadi --system --home /opt/kadi --ingroup www-data --shell /bin/bash

As some later steps require root privileges again, all commands that require
the newly created user are prefixed with ``kadi $``. Therefore it is best to
switch to the new user using a separate terminal window:

.. code-block:: bash

  sudo su - kadi

To create and activate a new virtual environment for the application, the
following commands can be used:

.. code-block:: bash

  kadi $ virtualenv -p python3 ${HOME}/venv
  kadi $ source ${HOME}/venv/bin/activate

This will create and activate a new virtual environment named *venv* using
Python 3 as interpreter. For all following steps requiring the newly created
user, the virtual environment is assumed to be active.

Since the application has to be installed from source, the following command
has to be used, assuming the code has been checked out into the ``${HOME}/src``
directory:

.. code-block:: bash

  kadi $ pip install ${HOME}/src

Configuration
-------------

Postgres
~~~~~~~~

To set up Postgres, a user and a database belonging to that user have to be
created:

.. code-block:: bash

  sudo -u postgres createuser -P <username>
  sudo -u postgres createdb -O <username> kadi -E utf-8

RabbitMQ
~~~~~~~~

RabbitMQ uses virtual hosts to manage permissions. Such a virtual host has to
be created first, afterwards a new user can be given the appropriate
permissions for it. It is best to delete the guest user as well that exists per
default:

.. code-block:: bash

  sudo rabbitmqctl delete_user guest
  sudo rabbitmqctl add_user <username> <password>
  sudo rabbitmqctl add_vhost kadi
  sudo rabbitmqctl set_permissions -p kadi <username> ".*" ".*" ".*"

.. _installation-production-configuration-kadi4mat:

Kadi4Mat
~~~~~~~~

While most of the application configuration values have usable defaults set,
some values need to be set explicitly when using a production environment. For
this, a separate configuration file has to be created, for example:

.. code-block:: bash

  kadi $ touch ${HOME}/config/kadi.py
  kadi $ chmod 640 ${HOME}/config/kadi.py

This file can be treated like a normal Python file, i.e. calculating values or
importing other modules will work, however, the syntactical rules and
formatting of Python also apply. It is important for all services that need
access to the application configuration, but also for using the Kadi command
line interface (CLI). The Kadi CLI offers some useful tools and utility
functions running in the context of the application (see also :ref:`Command
line interfaces <development-general-cli>`). As such, it also needs access to
the configuration file, which can be done setting the appropriate environment
variable:

.. code-block:: bash

  kadi $ export KADI_CONFIG_FILE=${HOME}/config/kadi.py

Assuming this value stays the same, the above line could also be added to
:file:`.profile` or a similar configuration file for convenience, so it is
always executed when switching to the new user together with activating the
virtual environment:

.. code-block:: bash

  export KADI_CONFIG_FILE=${HOME}/config/kadi.py
  test -z "${VIRTUAL_ENV}" && source ${HOME}/venv/bin/activate

Shown below is an example of a configuration file:

.. code-block:: python3

    import kadi.lib.constants as const

    BROKER_URL = "amqp://<username>:<password>@localhost:5672/kadi"

    MAIL_NO_REPLY = "no-reply@kadi4mat.edu"

    MAIL_ERROR_LOGS = ["admin@kadi4mat.edu"]

    MAX_FILESIZE = 100 * const.ONE_MB
    MAX_RECORDSIZE = const.ONE_GB
    MAX_USER_STORAGE = None

    SECRET_KEY = "<secret_key>"

    SENTRY_DSN = "http://http://<key>@localhost:9000/1"

    SERVER_NAME = "kadi4mat.edu"

    SMTP_HOST = "smtp.example.com"
    SMTP_PORT = 25
    SMTP_USERNAME = "<username>"
    SMTP_PASSWORD = "<password>"
    SMTP_USE_TLS = True

    SQLALCHEMY_DATABASE_URI = "postgresql://<username>:<password>@localhost/kadi"

    STORAGE_PATH = "/opt/kadi/storage"

    UPLOADS_PATH = "/opt/kadi/uploads"

The example shows the most important configuration values, which are briefly
described below:

BROKER_URL
  This value specifies the connection for the message broker used by Celery
  (which is RabbitMQ in our case). The placeholder values have to be set
  according to the values used for setting up RabbitMQ.

MAIL_NO_REPLY
  The email address that will be used to send no-reply emails from, defaults to
  ``"no-reply@<fqdn>"``, where ``<fqdn>`` is the fully qualified domain name of
  the server.

MAIL_ERROR_LOGS
  This setting allows to configure a list of email addresses which will receive
  logs of unexpected errors and exceptions using Python's ``SMTPHandler``. As
  this will send an email for each error instance, setting up Sentry should be
  the preferred way for error monitoring (see ``SENTRY_DSN``).

MAX_*
  These values specify the maximum size of a single file (``MAX_FILESIZE``),
  the maximum size of a record (``MAX_RECORDSIZE``, since a record could have
  multiple files attached) or the maximum amount of data a single user can
  store across all records (``MAX_USER_STORAGE``). If not set, the values
  default to 1GB for files, 10GB for user storage and no limit for the record
  size (achieved by using ``None`` as value). Importing the ``constants``
  module as seen in the very first line of the example configuration allows us
  to use some convenient constants for the file sizes as well.

SECRET_KEY
  The secret key is used for anything that requires encryption in the
  application itself (e.g. the Flask session), so it should be an appropriately
  secure value. The Kadi CLI also offers a command to generate such a secret
  key:

  .. code-block:: bash

    kadi utils secret-key

SENTRY_DSN
  A Sentry DSN (Data Source Name) which can be used to integrate the `Sentry
  <https://sentry.io/>`__ error monitoring tool with the application.

SERVER_NAME
  The host (and optionally, port) the application is bound to.

SQLALCHEMY_DATABASE_URI
  This value specifies the database connection to use. The placeholder values
  have to be set according to the values used for setting up PostgresQL.

SMTP_*
  These values specify the SMTP connection needed to send emails, most
  importantly the ``SMTP_HOST`` and the ``SMTP_PORT``. If the SMTP server
  requires authentication, the username and password can be specified using
  ``SMTP_USERNAME`` and ``SMTP_PASSWORD``. If ``SMTP_USE_TLS`` is enabled,
  STARTTLS will be used for an encrypted SMTP connection.

STORAGE_PATH
  Specifies the path that all local files of records will be stored in.
  Defaults to a local directory inside the virtual environment, specifically
  ``"<venv>/var/kadi.app-instance/storage"``. Permissions for this directory
  need to be set accordingly:

  .. code-block:: bash

    kadi $ chown kadi:www-data /opt/kadi/storage
    kadi $ chmod 750 /opt/kadi/storage

UPLOADS_PATH
  Specifies the local path that all general user uploads will be stored in
  (e.g. profile or group pictures). Defaults to a local directory inside the
  virtual environment, specifically ``"<venv>/var/kadi.app-instance/uploads"``.
  Permissions for this directory need to be set accordingly:

  .. code-block:: bash

    kadi $ chown kadi:www-data /opt/kadi/uploads
    kadi $ chmod 750 /opt/kadi/uploads

uWSGI
~~~~~

To generate a basic configuration for uWSGI, the Kadi CLI can be used:

.. code-block:: bash

  kadi $ kadi utils uwsgi --out kadi.ini

The generated configuration should be rechecked as further customization may be
necessary. Once the configuration is suitable, it can be enabled like this:

.. code-block:: bash

  sudo mv kadi.ini /etc/uwsgi/apps-available/
  sudo ln -s /etc/uwsgi/apps-available/kadi.ini /etc/uwsgi/apps-enabled/

Apache
~~~~~~

To generate a basic configuration for Apache, the Kadi CLI can be used:

.. code-block:: bash

  kadi $ kadi utils apache --out kadi.conf

The command will ask, among others, for a certificate and a key file, used to
encrypt the HTTP traffic using SSL/TLS (HTTPS). For testing or internal usage,
a self signed certificate may be used which can be generated like this:

.. code-block:: bash

  sudo openssl req -x509 -nodes -newkey rsa:4096 -keyout /etc/ssl/private/kadi.key -out /etc/ssl/certs/kadi.crt

.. warning::

  Using a self signed certificate will lead to warnings when accessing the
  application through the web browser, so for actual production use, a real
  certificate signed by a public Certificate Authority should be used.

Alternatively, an official certificate may be obtained from `Let's Encrypt
<https://letsencrypt.org/>`__ for free. This is easiest done using their
`Certbot <https://certbot.eff.org/>`__ utility. For this to work however, the
server has to be reachable externally on port 80.

The generated configuration should be rechecked as further customization may be
necessary. Once the configuration is suitable, it can be enabled like this:

.. code-block:: bash

  sudo mv kadi.conf /etc/apache2/sites-available/
  sudo a2dissite 000-default
  sudo a2ensite kadi

Finally, all additionally required Apache modules have to be activated as well:

.. code-block:: bash

  sudo a2enmod proxy_uwsgi ssl xsendfile headers

Celery
~~~~~~

To run Celery as a background service, it is recommended to set it up as a
systemd service. To generate the necessary unit file, the Kadi CLI can be used
again:

.. code-block:: bash

  kadi $ kadi utils celery --out kadi-celery.service

Celery beat, used to execute periodic tasks, needs its own unit file as well:

.. code-block:: bash

  kadi $ kadi utils celerybeat --out kadi-celerybeat.service

The services need access to the ``/var/log/celery`` directory to store logs,
which has to be created with the appropriate permissions:

.. code-block:: bash

  sudo mkdir /var/log/celery
  sudo chown -R kadi:www-data /var/log/celery

The user and group need to be set depending on what values were chosen in the
unit file.

To store temporary files, access to the ``/var/run/celery`` directory is needed
as well. Since all directories in ``/var/run/`` are ephemeral, they have to be
recreated on each reboot. To do so, an appropriate configuration has to be
created in ``/usr/lib/tmpfiles.d``:

.. code-block:: bash

  echo "d /var/run/celery 0755 kadi www-data" | sudo tee /usr/lib/tmpfiles.d/celery.conf > /dev/null

Again, the user and group need to be set appropriately.

The generated configurations should be rechecked as further customization may
be necessary. Once both configurations are suitable, they can be enabled like
this:

.. code-block:: bash

  sudo mv kadi-celery.service /etc/systemd/system/
  sudo mv kadi-celerybeat.service /etc/systemd/system/

To let systemd know about the new services and also configure them to start
automatically when the system boots, the following commands can be used:

.. code-block:: bash

  sudo systemctl daemon-reload
  sudo systemctl enable kadi-celery kadi-celerybeat

Setting up the application
--------------------------

Before the application can be used, some initialization steps have to be done
using the Kadi CLI again:

.. code-block:: bash

  kadi assets build # Build the frontend assets
  kadi db init      # Initialize the database
  kadi search init  # Initialize the search indices
  kadi i18n compile # Compile the backend translations

The first command will also install all required frontend dependencies.

Finally, all new and modified services have to be restarted:

.. code-block:: bash

  sudo systemctl restart apache2 uwsgi kadi-celery kadi-celerybeat

Updating the application
------------------------

When updating the application code, it is recommended to first stop the Celery
services and afterwards the web server (or to make it point to some maintenance
page instead):

.. code-block:: bash

  sudo systemctl stop kadi-celery kadi-celerybeat
  sudo systemctl stop apache2

When updating the application code, the following commands may have to be run
(again) after reinstalling the updated application code:

.. code-block:: bash

  kadi $ pip install ${HOME}/src # Reinstall the application code
  kadi $ kadi assets build       # Rebuild the frontend assets
  kadi $ kadi db upgrade         # Upgrade the database schema
  kadi $ kadi i18n compile       # Recompile the backend translations

In case there are changes in the search mappings, it may also be necessary to
manually rebuild the search index:

.. code-block:: bash

  kadi $ kadi search reindex --force

The ``--force`` flag is needed here when working inside a production
environment. The command will create a new index using the updated search
mappings and also repopulate it. Until then, the old search index should still
be usable.

Note that any plugins that might have changed will need to be updated and
reinstalled separately. Furthermore, configuration options or templates may
have been changed, which need to be updated manually in any configuration file.

Afterwards, the application server can be restarted and the web server and
Celery services can be started again as well:

.. code-block:: bash

  sudo systemctl restart uwsgi
  sudo systemctl start apache2 kadi-celery kadi-celerybeat

The web server or other services may have to be restarted as well to pick up
any new configuration files.
