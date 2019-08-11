Production
==========

Installing the dependencies
---------------------------

Apache
~~~~~~

Installation:

.. code-block:: bash

  sudo apt install apache2 libapache2-mod-proxy-uwsgi libapache2-mod-shib2 libapache2-mod-xsendfile

Configuration:

.. code-block:: none

  Define kadi_root <root_path>

  <VirtualHost *:80>
      ProxyPassMatch ^/(.*\.(ico|png|xml|svg|webmanifest))$ !
      ProxyPass /static !
      ProxyPass /Shibboleth.sso !
      ProxyPass / uwsgi://localhost:8080/

      Alias /static/ ${kadi_root}/static/
      Alias / ${kadi_root}/static/favicons/

      <Directory ${kadi_root}/static>
          Options FollowSymLinks
          AllowOverride None
          Require all granted
      </Directory>

      XSendFile on
      XSendFilePath <storage_path>

      <Location /Shibboleth.sso/Status>
          Require all denied
      </Location>
  </VirtualHost>

Enabling the site and the required modules:

.. code-block:: bash

  ln -s /my/path/kadi.conf /etc/apache2/sites-available/
  a2enmod proxy_uwsgi shib2 xsendfile
  a2dissite 000-default
  a2ensite kadi

uWSGI
~~~~~

Installation:

.. code-block:: bash

  sudo apt install uwsgi uwsgi-plugin-python3

Configuration:

.. code-block:: none

  [uwsgi]
  socket = localhost:8080
  master = true
  processes = 4
  disable-logging = true
  uid = <user>
  gid = <group>

  plugin = python3
  wsgi-file = <root_path>/wsgi.py
  virtualenv = <venv_path>
  callable = app

  env = FLASK_ENV=production
  env = KADI_CONFIG_FILE=/my/path/production.py

Enabling the application:

.. code-block:: bash

  ln -s /my/path/kadi.ini /etc/uwsgi/apps-available/
  ln -s /etc/uwsgi/apps-available/kadi.ini /etc/uwsgi/apps-enabled/
