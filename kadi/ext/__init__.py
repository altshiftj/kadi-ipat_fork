"""This package contains code relevant for initializing Flask extensions.

Some of the third-party libraries used in this project are Flask extensions,
which are specifically made to be used inside an existing Flask application.
Such extensions are often just wrappers over other libraries, basically making
the integration into a web application context easier. For each extension, a
global object is created that can be used throughout the application. This is
made possible by storing all configuration values needed for an extension to do
its work in the current application context.
"""
