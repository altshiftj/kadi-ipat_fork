migrations
==========

This directory is not a normal python package, but contains multiple scripts
and configuration files relevant for running database schema migrations using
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
