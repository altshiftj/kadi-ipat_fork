.. _installation-plugins:

Plugins
=======

This section explains how plugins can be installed and configured to extend the
functionality of Kadi4Mat. It is recommended to have a working Kadi4Mat
:ref:`installation <installation>` before reading through this section. For
general information about configuring Kadi4Mat, please also see :ref:`Configuration
<installation-configuration>`.

Installing plugins
------------------

Plugins can either be part of the main application package or implemented as independent
Python packages, which have to be installed separately in the same virtual environment
that Kadi4Mat itself was installed in. In both cases, plugins are configured via the
``PLUGINS`` configuration value in the Kadi configuration file after they have been
installed:

.. code-block:: python3

    PLUGINS = ["example", "another-example"]

This will activate the plugins with the names ``example`` and ``another-example`` in the
application.

Some plugins might require additional configuration to work correctly or to change how
they behave. This configuration is plugin-specific and can be specified via the
``PLUGIN_CONFIG`` configuration value in the same configuration file. Note that the
configuration always needs to be a dictionary, e.g. like the following configuration for
the ``example`` plugin:

.. code-block:: python3

    PLUGIN_CONFIG = {
        "example": {
            "example_key": "example_value",
        },
    }

First party plugins
-------------------

Currently, all first party plugins are part of the main application package and are
therefore available automatically after installing Kadi4Mat.

Zenodo
~~~~~~

The ``zenodo`` plugin allows users to connect their Kadi4Mat account to a `Zenodo
<https://zenodo.org>`__ account in order to upload records directly to the Zenodo
repository. The following configuration values have to be specified when using this
plugin:

.. code-block:: python3

    PLUGIN_CONFIG = {
        "zenodo": {
            "base_url": "https://sandbox.zenodo.org",  # Optional
            "client_id": "<zenodo_client_id>",         # Required
            "client_secret": "<zenodo_client_secret>", # Required
        }
    }

The ``base_url`` specifies the URL of the Zenodo instance to use, which defaults to
``"https://zenodo.org"``. For testing purposes, the `Zenodo sandbox
<https://sandbox.zenodo.org>`__ can be used instead, as configured in the example above.

The ``client_id`` and ``client_secret`` can be obtained directly via Zenodo by
navigating to *Applications > Developer Applications* in the account settings page.
Besides setting some metadata that will be displayed to users of Kadi4Mat, the following
settings are necessary for the integration to work correctly:

 * Redirect URIs: ``https://<base_url>/settings/services/authorize/zenodo``
 * Client type: ``Confidential``

The ``<base_url>`` in the redirect URI value is the base URL of the Kadi4Mat instance to
use, e.g. ``kadi4mat.example.edu``, not the URL of the configured Zenodo instance.

InfluxDB
~~~~~~~~

The ``influxdb`` plugin allows sysadmins to add InfluxDB instances and users configure
and query them. In order to configure an instance of InfluxDB a token and so a separate
account for the database to configure is needed. The configuration for a InfluxDB
instance is stored encrypted in Kadi. The following configuration values have to be
specified when using this plugin:

.. code-block:: python3

    PLUGIN_CONFIG = {
        "influxdb": {
            "<name>": {
                "title": "<title>", # Required
                "url": "<base_url>", # Required
                "timeout": 5 # Optional
            }
        }
    }

The ``name`` of an added instance is later used in the proxy endpoints in Kadi e.g. if an
instance is named `my-instance` then the URL of the query endpoint will be
``kadi4mat.example.edu/api/influxdb/my-instance/query``. The endpoints are also listed
on the configuration page of the ``influxdb`` plugin in the settings.

The ``title`` is how an instance is displayed in the UI.

The ``url`` is the host part of the URL of the InfluxDB instance.

The ``timeout`` is used to specify how long (in seconds) a request can last before it is
aborted. If this value is not specified a default timeout of ten seconds is used.
