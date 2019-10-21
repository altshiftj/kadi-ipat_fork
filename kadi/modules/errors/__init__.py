"""This package contains all code relevant for showing errors to users.

An error can either be an uncaught exception/bug resulting in the HTTP status
code 500 (only when using a production environment) or some other HTTP status
code greater than 400. The errors are either shown inside a HTML template or
returned as JSON, depending on the respective endpoint.
"""
