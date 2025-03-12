.. _httpapi-endpoints:

Endpoints
---------

The following sections document the actual endpoints that the HTTP API of |kadi|
provides, grouped by API version. The documentation of each endpoint includes required
access token scopes, query parameters and/or request data as well as status codes
specific to the endpoint. If not otherwise noted, the common request/response formats
and status codes, as explained in the :ref:`introduction <httpapi-intro>` section, apply
for each of the documented endpoints.

It is also possible to retrieve a description of the endpoints following the `OpenAPI
specification <https://swagger.io/specification>`__ using the endpoint
``https://<server_name>/openapi.json?v=<version>`` of a specific |kadi| instance, where
the ``<server_name>`` placeholder corresponds to the configured :confval:`SERVER_NAME`
of |kadi|, while the ``<version>`` placeholder corresponds to the desired API version.
Note that this requires being logged in to the respective instance.

.. toctree::
    :maxdepth: 2

    v1
