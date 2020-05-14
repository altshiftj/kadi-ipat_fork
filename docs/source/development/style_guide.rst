.. _development-style_guide:

Style guide
===========

This section describes some general guidelines on coding style in this project,
currently only for Python and JavaScript.

For various tools related to code style and formatting please refer to
:ref:`Tools <development-general-tools>`.

Python
------

For Python code, the `black <https://black.readthedocs.io/en/stable/>`__ code
style and formatter is used, which should automatically take care of most style
related things. Some other aspects to consider are listed in the following
sections.

Comments/Docstrings
~~~~~~~~~~~~~~~~~~~

For simple comments (block or inline comments), hashes (``#``) with an extra
space next to them should be used. Generelly each comment should be above the
line that should be commented. However, putting it in the same line might be
more appropriate in some cases. Furthermore, comments should generally be whole
sentences.

For conventions about docstrings in general, take a look at `PEP 257
<https://www.python.org/dev/peps/pep-0257/>`__. As for the docstring format,
reST (reStrucuredText) style should be used, like in the following example:

.. code-block:: python3

    """Brief description in one line (directly after the triple quotes).

    Longer description and additional information, if needed. Otherwise, the
    closing quotes should be put in the same line as the docstring. Here we
    could also include an example or anything else that reST allows us to do:

    .. code-block:: python3

        foo(param_a, param_b)

    :param param_a: Description of param_a.
    :param param_b: (optional) Very long description of an optional param_b
        that may take up multiple lines.
    :return: Description of return value.
    :raises Exception: If something goes wrong.
    """

Naming Conventions
~~~~~~~~~~~~~~~~~~

Variable names use ``snake_case``.

Class names use ``CapitalizedWords``.

Constants use ``UPPER_CASE_WITH_UNDERSCORES``.

Private functions or attributes use a ``_single_leading_underscore``.

Using builtin names as variables names (e.g. ``str``) should be avoided if
possible.

JavaScript
----------

For JavaScript code there is currently no style guide or formatter in use,
however, it is planned in the future. For now, it is recommended to simply take
a look at existing code, since consistency is the most important aspect. Some
general aspects to consider are listed in the following sections as well.

Quotes
~~~~~~

Single quotes should be used for everything. Only if single quotes are part of
the string itself, double quotes should be used instead.

Comments/Docstrings
~~~~~~~~~~~~~~~~~~~

For simple comments (block or inline comments), double slahes (``//``) with an
extra space next to them should be used. Generelly each comment should be above
the line that should be commented. However, putting it in the same line might
be more appropriate in some cases. Furthermore, comments should generally be
whole sentences.

Docstrings should generally follow the `JSDoc <https://jsdoc.app/>`__ format.

Naming Conventions
~~~~~~~~~~~~~~~~~~

Variable names generally use ``camelCase``. In some cases where the line
between frontend and backend is blurred, ``snake_case`` can be fine too.

Class names use ``CapitalizedWords``.
