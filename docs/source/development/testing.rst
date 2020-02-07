Testing
=======

This section describes different aspects about testing the application code.

Setting up the environment
--------------------------

For testing code locally, a separate database needs to be created. The setup is
similar to before (see also :ref:`Configuring Postgres
<installation-development-configuration-postgres>`):

.. code-block:: bash

  sudo -u postgres createuser -P kadi_test
  sudo -u postgres createdb -O kadi_test kadi_test -E utf-8

When prompted for a password, it is best to use 'kadi_test' (again so the
default configuration can be used).

Running tests
--------------

For running tests, `pytest <https://docs.pytest.org/en/latest/>`__ is used,
which should auto discover all tests automatically when run inside the project
root directory:

.. code-block:: bash

  pytest

Any global configuration values that pytest should use can be found in the
:file:`pylint.rc` file in the project's root directory.
