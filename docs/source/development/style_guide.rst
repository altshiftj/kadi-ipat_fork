Style guide
===========

This section describes some general guidelines on coding style for different
languages used in this project. Since not everything can be covered for every
case, it is generally recommended to simply take a look at existing code, since
consistency is the most important aspect (however, readability should always be
considered as well).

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
        foo,
        bar,  # Note the trailing comma.
    )

    # Function definitions

    def foo(param_a, param_b,
            param_c):
        pass

    # Function calls

    foo(
      arg_a,
      arg_b,
      arg_c,
    )

    some.module.some_very_long_function(
        'some_very_long_string')

    some.function() \
      .foo() \
      .bar()

    # Statements inside brackets

    foo = [bar for bar in
           [1,2,3,4,5]]

    foo = (bar if bar is not None
           else baz)

    print('This is supposed to be a long'
          ' ...string')

    if (foo
            and bar   # Note the extra indentation here to make the following
            and baz): # line more readable.
        pass

Imports
~~~~~~~

Imports are grouped into three groups, in order:

* Python standard library
* Third party libraries
* Local imports

Within those groups, imports and imported names are ordered alphabetically.

Quotes
~~~~~~

Single quotes should be used for everything.
Only if single quotes are part of the string itself, double quotes should be
used instead.

Comments/Docstrings
~~~~~~~~~~~~~~~~~~~

For simple comments (block or inline comments), hashes (#) with an extra space
next to them should be used. Generelly each comment should be above the line
that should be commented. However, putting it in the same line might be more
appropriate in some cases. Furthermore, comments should generally be whole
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

Variable names use ``lower_case_with_underscores``.

Class names use ``CapitalizedWords``.

Constants use ``UPPER_CASE_WITH_UNDERSCORES``.

Private functions or attributes use a ``_single_leading_underscore``.

Using builtin names as variables names should be avoided if possible.

Tools
-----

EditorConfig
~~~~~~~~~~~~

For general editor settings relating to coding style, line endings etc. (also
concerning other languages used in the application), the :file:`.editorconfig`
file can be used in combination with an editor/plugin that supports it. For
more information, take a look at `EditorConfig <https://editorconfig.org/>`__.

Pylint
~~~~~~

`Pylint <https://www.pylint.org/>`__ is a static code analysis tool for Python,
which is also included as a dev dependency in :file:`setup.py`. It can be used
on the command line to aid with detecting common programming mistakes, even if
not using an IDE that already does that. For example, the following can be used
to detect unused import statements (marked as W0611 in pylint) in the whole
``kadi`` package:

.. code-block:: bash

  pylint --disable=all --enable=W0611 kadi
