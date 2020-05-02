HTTP API
========

This chapter covers the HTTP API provided by Kadi4Mat. This API makes it
possible to programmatically interact with most of the components that can be
used through the web interface utilizing different HTTP request methods but is
also used internally in different places. Access to the API (outside of the
browser when already having a valid session by being logged in) requires a
personal API access token, which can be created using the web interface and has
to be included as bearer token in an ``Authorization`` header for each request
like the following: ``Authorization: Bearer <token>``.

All API endpoints start with ``/api`` or with an optional version, e.g.
``/api/v1.0``. The latter specifies a specific API version that should be used,
which is useful to not break other applications or scripts that make use of the
API in case backwards incompatible changes are introduced, while the former
always uses the latest version. Since only version ``1.0`` exists at the
moment, the next chapter documenting the latest version of the endpoints is
equivalent to version ``1.0``. All versions that an endpoint is valid for, i.e.
the implementation did not change between versions, are shown below the
respective endpoint as ``Versions``. The latest version is always marked as
such, which at the moment will always be version ``1.0``.

Endpoints can also require for the access token to have one or multiple
different scopes. Scopes can restrict a token's permissions by being associated
with specific objects and actions. In case of multiple scopes, either all of
them or at least one of them can be required.

.. toctree::
   :maxdepth: 2

   Latest <latest/index>
