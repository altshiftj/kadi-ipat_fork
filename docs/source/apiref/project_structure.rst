Project structure
=================

This section is intended to give a brief overview about the general structure
of the project. Specifically, the focus lies on everything contained inside the
``kadi`` directory.

assets
------

This directory is not a python package, but contains all frontend code, namely
JavaScript code (not including smaller scripts written directly in some HTML
templates) and stylesheets, found in the ``scripts`` and ``styles`` directories
respectively, as well as some related configuration files.

Most code inside the ``scripts`` directory is written in plain old (ES6)
JavaScript that is either used globally or only in certain pages. The
``scripts/components`` directory also contains some ``.vue`` files. Those files
contain `Vue.js <https://vuejs.org>`__ components, which can be used to build
custom, reusable HTML tags.

The ``styles`` directory contains all stylesheets used by the application.
Those can be either normal CSS files or ``.scss`` files using the `Sass
<https://sass-lang.com/>`__ language.

The configuration files are used to install all needed frontend dependencies
and to compile and bundle the sources. The dependencies are listed in
``package.json``, which is used by `npm <https://www.npmjs.com>`__, while the
compilation is done using `webpack <https://webpack.js.org/>`__ as specified in
``webpack.config.js``. Essentially, all files that or not either plain
JavaScript or CSS files will be compiled into code executable by the browser.
Furthermore, in a production environment those files will be minified as well.
All resulting files will be put into the ``kadi/static/dist`` directory where
they can be served directly by a web server.

.. _apiref-project_structure-cli:

cli
---

.. automodule:: kadi.cli

ext
---

.. automodule:: kadi.ext

lib
---

.. automodule:: kadi.lib

.. _apiref-project_structure-migrations:

migrations
----------

This directory is not a python package, but contains multiple scripts and
configuration files relevant for running database schema migrations using
`Alembic <https://alembic.sqlalchemy.org/en/latest/>`__. Schema migrations help
managing incremental changes to a relational database schema. This way, each
change can be checked into version control in form of a migration script, which
also allows another developer to run the script and get the same changes to
their development database. Note that once a database is filled with actual
data, this data possibly needs to be migrated as well, at least when working
inside a production environment.

The ``versions`` directory contains the actual incremental migration scripts,
ordered by their date of creation. Each script has an upgrade and downgrade
function, to apply or revert changes to a database schema respectively.

modules
-------

.. automodule:: kadi.modules

static
------

This directory is not a python package, but instead contains static files that
can be served directly by a web server, like images. Scripts and stylesheets
can only be found here once they are compiled, the actual source files reside
in ``kadi/assets`` instead.

templates
---------

This directory is not a python package, but instead contains different HTML
templates, snippets and macros that are used in multiple places instead of just
in a single module.
