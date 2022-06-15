Records
=======

For more detailed information about the contents of the requested/returned
representation of resources related to records, see also :class:`.Record` (and
:attr:`.Record.extras`), :class:`.RecordLink`, :class:`.File` and :class:`.Upload`. Note
that for tags (:class:`.Tag`) and licenses (:class:`.License`) only their names are
relevant for the API. For possible license and role values, see also the
:ref:`Miscellaneous <httpapi-latest-misc>` endpoints.

GET
---

.. autoflask:: kadi.wsgi:app
    :packages: kadi.modules.records.api
    :methods: get
    :autoquickref:

POST
----

.. autoflask:: kadi.wsgi:app
    :packages: kadi.modules.records.api
    :methods: post
    :autoquickref:

PATCH
-----

.. autoflask:: kadi.wsgi:app
    :packages: kadi.modules.records.api
    :methods: patch
    :autoquickref:

PUT
---

.. autoflask:: kadi.wsgi:app
    :packages: kadi.modules.records.api
    :methods: put
    :autoquickref:

DELETE
------

.. autoflask:: kadi.wsgi:app
    :packages: kadi.modules.records.api
    :methods: delete
    :autoquickref:
