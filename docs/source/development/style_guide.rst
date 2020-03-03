.. _development-style_guide:

Style guide
===========

This section describes some general guidelines on coding style in this project,
currently only for Python and JavaScript. Since not every stylistic choice can
be listed for every language and case (and often also depends on context), it
is generally recommended to simply take a look at existing code, since
consistency is the most important aspect.

See also :ref:`EditorConfig <development-tools-editorconfig>` for an overview
of some common configuration options for use in text editors and IDEs.

Python
------

The python style guide mostly adheres to `PEP 8
<https://www.python.org/dev/peps/pep-0008/>`__, it is highly recommended to
check it out as well after reading this section.

Indentation
~~~~~~~~~~~

4 spaces should be used per indentation level.

Blank lines
~~~~~~~~~~~

Top-level functions, class definitions etc. should be separated with two blank
lines, while method definitions inside classes should only be separated with a
single blank line.

Maximum line length
~~~~~~~~~~~~~~~~~~~

The maximum line length should be 79 characters. PEP 8 suggests limiting
docstring to 72 characters only, however keeping everything to 79 lines should
be preferred for now, as this will make life a bit easier.

For lines that exceed this limit, there are different ways to wrap them. Which
way is best in terms of readability can depend on context, so there are no
strict rules. For general guidelines, it is best to look at existing code as
well as at the section about maximum line length in `PEP 8
<https://www.python.org/dev/peps/pep-0008/#maximum-line-length>`__. However,
for some common cases, examples are shown below:

.. code-block:: python3

    # Import statements

    from some.module import (
        some_very_long_module_name,
        foo, # Note the trailing comma.
    )

    # Function definitions

    def foo(some_very_long_param_name, foo,
            bar):
        pass

    # Function calls

    foo(
      some_very_long_arg_name,
      foo,
      bar,
    )

    some_very_long_function_name(
        'some_very_long_string')

    some_very_long_function_name() \
      .foo() \
      .bar()

    # Statements inside brackets

    foo = [bar for baz in
           [1,2,3,4,5]]

    foo = (foo if bar is not None
           else baz)

    print('This is supposed to be a long'
          ' ...string')

    if (some_very_long_variable_name
            and foo   # Note the extra indentation here to
            and bar): # make the following line more readable.
        pass

Imports
~~~~~~~

Imports are grouped into four groups, in order:

* Python standard library
* Third party libraries
* Current project
* Local imports

Within those groups, non-specific and specific imports (using ``from``) are
grouped as well, with the first group preceding the second one. A simple
example could be the following:

.. code-block:: python3

    import re
    import os
    from functools import wraps
    from sys import path

    import flask

    from kadi.lib.db import foo
    from kadi.lib.utils import bar

    from .utils import baz

Quotes
~~~~~~

Single quotes should be used for everything. Only if single quotes are part of
the string itself, double quotes should be used instead.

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

Using builtin names as variables names should be avoided if possible.

JavaScript
----------

The JavaScript style guide does not follow any existing guide and there are
generally as many rules to follow as for Python. Some of the most important
aspects are listed below.

Indentation
~~~~~~~~~~~

2 spaces should be used per indentation level.

Maximum line length
~~~~~~~~~~~~~~~~~~~

The maximum line length should be 120 characters.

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
