Production
==========

This section describes how to deploy Kadi4Mat in a production environment.

.. note::

  The described steps cover installing and setting up the application and it's
  dependencies.
  However, keep in mind that, once deployed, there are other aspects to
  consider as well, most importantly securing the server(s) the application and
  services run on (e.g. keeping packages up to date, using a firewall, ...) and
  regularly creating backups of the database and files.

.. include:: _dependencies.rst

uWSGI
~~~~~

`uWSGI <https://uwsgi-docs.readthedocs.io/en/latest/>`__ is an application
server implementing the WSGI interface, used to serve the actual python
application.
It can be installed like this:

.. code-block:: bash

  sudo apt install uwsgi uwsgi-plugin-python3

The python3 plugin is needed as well, since the distro-supplied uWSGI package
is built in a modular way.

Apache
~~~~~~

The `Apache HTTP Sever <https://httpd.apache.org>`__ is used as a reverse proxy
server in front of uWSGI, handling the actual HTTP requests.
The server as well as all currently required modules can be installed like
this:

.. code-block:: bash

  sudo apt install apache2 libapache2-mod-proxy-uwsgi libapache2-mod-xsendfile

Setting up a virtual environment
--------------------------------

To create a new virtual environment for the application, the following commands
can be used:

.. code-block:: bash

  mkdir ~/kadi
  virtualenv -p python3 ~/kadi
  source ~/kadi/bin/activate

This creates a new virtual environment using Python 3 in the current users home
directory (which can of course be changed if this is not desirable).
For all following steps the virtual environment is assumed to be active.

Installing Kadi4Mat
-------------------

To install the application, the following command can be used (assuming the
code was checked out into the ``~/kadi/src`` directory):

.. code-block:: bash

  pip install ~/kadi/src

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

RabbitMQ uses virtual hosts to manage permissions.
Such a virtual host has to be created first, afterwards a new user can be given
the appropriate permissions for it.
It is best to delete the guest user as well that exists per default:

.. code-block:: bash

  sudo rabbitmqctl delete_user guest
  sudo rabbitmqctl add_user <username> <password>
  sudo rabbitmqctl add_vhost kadi
  sudo rabbitmqctl set_permissions -p kadi <username> ".*" ".*" ".*"

Kadi4Mat
~~~~~~~~

While most of the application configuration has usable default values set, some
values have to be/should be set explicitely when using a production
environment.
For this, a seperate configuration file (e.g. ``kadi.py``) has to be created,
which may look like the following:

.. code-block:: python3

  import kadi.lib.constants as const

  BROKER_URL = 'amqp://<username>:<password>@localhost:5672/kadi'

  MAIL_NO_REPLY = 'no-reply@example.com'

  MAIL_ADMINS = ['admin@example.com']

  MAX_FILESIZE = 100 * const.ONE_MB
  MAX_RECORDSIZE = const.ONE_GB
  MAX_USER_STORAGE = None

  SECRET_KEY = '<secret_key>'

  SMTP_HOST = 'smtp.example.com'
  SMTP_PORT = 25
  SMTP_USERNAME = '<username>'
  SMTP_PASSWORD = '<password>'
  SMTP_USE_TLS = True

  SQLALCHEMY_DATABASE_URI = 'postgresql://<username>:<password>@localhost/kadi'

  STORAGE_PATH = '/some/path/kadi/storage'

  UPLOADS_PATH = '/some/path/kadi/uploads'

The example shows the currently most important configuration values, which are
briefly described below:

:BROKER_URL:

This value specifies the connection for the message broker used by Celery
(which is RabbitMQ in our case).
The placeholder values have to be set according to the values used in setting
up RabbitMQ.

:MAIL_NO_REPLY:

The mail address that will be used to send no-reply emails from, defaults to
``'no-reply@<fqdn>'``, where ``<fqdn>`` is the fully qualified domain name of
the server.

:MAIL_ADMINS:

This setting optionally allows to configure a list of email adresses, which
will receive (potential) errors and exceptions per mail.

:MAX_*:

These values specify the maximum size of a single file (``MAX_FILESIZE``), the
maximum size of a record (``MAX_RECORDSIZE``, since a record could have
multiple files attached) or the maximum amount of data a single user can store
across all records (``MAX_USER_STORAGE``).
If not set, the values default to 1GB for files, 10GB for user storage and no
limit for the record size (achieved by using ``None`` as value).
Importing the ``constants`` module as seen in the very first line of the
example configuration allows us to use some convenient constants for the file
sizes as well.

:SECRET_KEY:

The secret key is used for anything that requires encryption in the application
itself (e.g. the Flask session), so it should be a decently secure value.
The Kadi CLI also offers a command to generate such a secret key:

.. code-block:: bash

  kadi utils secret-key

:SQLALCHEMY_DATABASE_URI:

This value specifies the database connection to use.
The placeholder values have to be set according to the values used in setting
up PostgresQL.

:SMTP_*:

These values specifiy the SMTP connection needed to send emails, most
importantly the ``SMTP_HOST`` and the ``SMTP_PORT``.
If the SMTP server requires authentication, the username and password can be
specified using ``SMTP_USERNAME`` and ``SMTP_PASSWORD``.
If ``SMTP_USE_TLS`` is enabled, STARTTLS will be used for an encrypted SMTP
connection.

:STORAGE_PATH:

Specifies the path that all local files of records will be stored in.
Defaults to a local directory inside the virtual environment, specifically
``<venv>/var/kadi.app-instance/storage``.

:UPLOADS_PATH:

Specifies the path that all general user uploads will be stored in (e.g.
profile or group pictures).
Defaults to a local directory inside the virtual environment, specifically
``<venv>/var/kadi.app-instance/uploads``.

uWSGI
~~~~~

To generate a basic configuration for uWSGI, the Kadi CLI can be used:

.. code-block:: bash

  kadi utils uwsgi --out kadi.ini

The generated configuration can be enabled like this:

.. code-block:: bash

  sudo mv kadi.ini /etc/uwsgi/apps-available/
  sudo ln -s /etc/uwsgi/apps-available/kadi.ini /etc/uwsgi/apps-enabled/

Apache
~~~~~~

To generate a basic configuration for Apache, the Kadi CLI can be used:

.. code-block:: bash

  kadi utils uwsgi --out kadi.conf

The command will ask, among others, for a certificate and a key file, used to
encrypt the HTTP traffic using SSL/TLS.
For testing, a self signed certificate may be used which can be generated like
this:

.. code-block:: bash

  sudo openssl req -x509 -nodes -newkey rsa:4096 -keyout kadi.key -out kadi.crt

.. warning::

  Using a self signed certificate will lead to warnings when accessing the
  application through the web browser, so for actual production use, a real
  certificate signed by a public Certificate Authority should be used.

Alternatively, an official certificate may be obtained from
`Let's Encrypt <https://letsencrypt.org/>`__ for free.
This is easiest done using their `Certbot <https://certbot.eff.org/>`__
utility.

Afterwards, the generated configuration can be enabled like this:

.. code-block:: bash

  sudo mv kadi.conf /etc/apache2/sites-available/
  sudo a2dissite 000-default
  sudo a2ensite kadi

Finally, the required Apache modules have to be activated as well:

.. code-block:: bash

  sudo a2enmod proxy_uwsgi ssl xsendfile

Celery
~~~~~~

To run Celery as a background service, it is recommended to set it up as a
systemd service.
To generate the necessary unit file, the Kadi CLI can be used again:

.. code-block:: bash

  kadi utils celery --out kadi-celery.service

Celery beat, used to execute periodic tasks, needs its own unt file as well:

.. code-block:: bash

  kadi utils celerybeat --out kadi-celerybeat.service

The services need access to the ``/var/log/celery`` directory to store logs,
which needs to be created with the appropriate permissions:

.. code-block:: bash

  sudo mkdir /var/log/celery
  sudo chown -R <user>:<group> /var/log/celery

The placeholder user/group need to be set appropriately, depending on what
values were chosen in the unit file.

To store temporary files, access to the ``/var/run/celery`` directory is
needed.
Since all directories in ``/var/run/`` are ephemeral, they have to be recreated
on each reboot.
To do so, an appropriate configuration has to be created in
``/usr/lib/tmpfiles.d``:

.. code-block:: bash

  echo "d /var/run/celery 0755 <user> <group>" | sudo tee /usr/lib/tmpfiles.d/celery.conf > /dev/null

Again, the placeholder user/group need to be set appropriately.

Setting up the application
--------------------------

Before the application can be used, the frontend dependencies have to be
installed and the database has to be initialized using the Kadi CLI:

.. code-block:: bash

  kadi assets setup
  kadi db init

Running the application
-----------------------

To activate the new services, systemd needs to reload all unit files using the
following command:

.. code-block:: bash

  sudo systemctl daemon-reload

Finally, all services should be restarted using:

.. code-block:: bash

  sudo systemctl restart apache2 uwsgi kadi-celery kadi-celerybeat
