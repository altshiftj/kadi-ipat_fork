Installing the dependencies
---------------------------

Python and Virtualenv
~~~~~~~~~~~~~~~~~~~~~

As the backend code of the application is based on `Flask
<https://flask.palletsprojects.com>`__ and multiple other Python libraries, Python 3
needs to be installed. This should generally be the case already, otherwise it can be
installed using:

.. code-block:: bash

    sudo apt install python3

.. note::
    Note that a Python version **>=3.7** and **<3.11** is required. The currently
    installed version can be checked using:

    .. code-block:: bash

        python3 --version

    If the currently installed Python version is not suitable, please see the
    instructions on how to install and use a different Python version for
    :ref:`production <installation-production-python>` or :ref:`development
    <installation-development-python>`. Please also note the section about using virtual
    environments, which will be relevant in a later step.

To create an isolated environment for the application and its dependencies, it is highly
recommended to use `Virtualenv <https://virtualenv.pypa.io/en/stable>`__, which can be
installed like this:

.. code-block:: bash

    sudo apt install virtualenv

The rest of the documentation assumes Virtualenv is installed.

Libraries
~~~~~~~~~

Some external libraries and tools are required as additional dependencies, which can be
installed using:

.. code-block:: bash

    sudo apt install libmagic1 build-essential python3-dev python3-venv libpq-dev libpcre3-dev

PostgreSQL
~~~~~~~~~~

The RDBMS used in the application is `PostgreSQL <https://www.postgresql.org>`__. Any up
to date version **>=11** should work, which can be installed like this:

.. code-block:: bash

    sudo apt install postgresql

Redis
~~~~~

`Redis <https://redis.io>`__ is an in-memory data structure that can be used for
different purposes. Currently it is used as cache for rate limits and as a message
broker for running asynchronous tasks with `celery
<https://docs.celeryproject.org/en/stable>`__, a distributed task queue. Any up to date
version **>=5** should work, which can be installed like this:

.. code-block:: bash

    sudo apt install redis-server
