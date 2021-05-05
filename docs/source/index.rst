Welcome to Kadi4Mat's documentation!
====================================

|pypi| |license| |zenodo|

.. |pypi| image:: https://img.shields.io/pypi/v/kadi
    :target: https://pypi.org/project/kadi/
    :alt: PyPi

.. |license| image:: https://img.shields.io/pypi/l/kadi
    :target: https://opensource.org/licenses/Apache-2.0
    :alt: License

.. |zenodo| image:: https://zenodo.org/badge/DOI/10.5281/zenodo.4088269.svg
    :target: https://doi.org/10.5281/zenodo.4088269
    :alt: Zenodo

**Kadi4Mat** is the **Karlsruhe Data Infrastructure for Materials Science**, an
open source software for managing research data.

This documentation contains instructions on how to install and configure
Kadi4Mat, some general topics about developing or contributing to Kadi4Mat,
information about the HTTP API Kadi4Mat provides as well as an overview and API
reference of the source code itself. For more information about Kadi4Mat, check
out its `website <https://kadi.iam-cms.kit.edu>`__. The source code of the
project can be found `here <https://gitlab.com/iam-cms/kadi>`__.

.. note::
    Just as Kadi4Mat itself, this documentation is still under development and
    may not cover all aspects and details of the project yet.

Installation
------------

.. include:: installation/_intro.rst

.. toctree::
    :maxdepth: 2

    installation/index

Development
------------

.. include:: development/_intro.rst

.. toctree::
    :maxdepth: 2

    development/index

HTTP API
--------

.. include:: httpapi/_intro.rst

.. toctree::
    :maxdepth: 2

    httpapi/index

API reference
-------------

.. include:: apiref/_intro.rst

.. toctree::
    :maxdepth: 2

    apiref/index

.. _release-history:

Release history
---------------

.. toctree::
    :maxdepth: 2

    HISTORY.md
