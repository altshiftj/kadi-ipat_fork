Style Guide
===========

This section describes some general guidelines on coding style for different
languages used in this project.
Since not everything can be covered for every case, it is generally recommended
to simply take a look at existing code, since consistency is the most important
aspect (however, readability should always be considered as well).

Python
------

The python style guide mostly adheres to
`PEP 8 <https://www.python.org/dev/peps/pep-0008/>`__, it is recommended to
check it out as well after reading this chapter.

Indentation
~~~~~~~~~~~

4 spaces should be used per indentation level.

Blank lines
~~~~~~~~~~~

Top-level functions, class definitions etc. should be separated with two blank
lines, while method definitions inside classes should only be separated with
a single blank line.

Maximum line length
~~~~~~~~~~~~~~~~~~~

The maximum line length should be 79 characters.

For lines that exceed this limit, there are different ways to wrap them.
Which way is best in terms of readability can depend on context, so there are
no strict rules.
For general guidelines, it is best to look at existing code as well as at
`PEP 8 <https://www.python.org/dev/peps/pep-0008/#maximum-line-length>`__.
However, for some common cases, examples are shown below:

.. code-block:: python3

  # Import statements
  from some.module import (
      foo,
      bar,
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

  # Function calls with a single argument
  some.module.some_very_long_function(
      'some_very_long_string')

  # Function call chaining
  some.function() \
    .foo() \
    .bar()

  # List comprehension
  foo = [bar for bar in
         [1,2,3,4,5]]

  # Variable assignments
  foo = (bar if bar is not None
         else baz)

  # String literals
  print('This is a long'
        ' ...string')

  # Conditionals, note the extra indentation to make the following line more
  # readable
  if (foo
          and bar
          and baz):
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

Comments
~~~~~~~~

For simple comments (block or inline comments), a single # should be used.

For docstrings in general, take a look at
`PEP 257 <https://www.python.org/dev/peps/pep-0257/>`__.
As for the docstring format, reST (reStrucuredText) style should be used:

.. code-block:: python3

  """Brief description.

  Longer description and additional information, if needed. Possibly with an
  example as well.

  Example: ::

    foo(param_a, param_b)

  :param param_a: Description of param_a.
  :param param_b: Very long description of param_b that may take up multiple
      lines.
  :return: Description of return value.
  :raises Exception: If something bad happens.
  """

Naming Conventions
~~~~~~~~~~~~~~~~~~

Variable names use *lower_case_with_underscores*.

Class names use *CapitalizedWords*.

Constants use *UPPER_CASE_WITH_UNDERSCORES*.

Private functions or attributes use a *_single_leading_underscore*.

Using builtin names as variables names should be avoided if possible.

Tools
-----

EditorConfig
~~~~~~~~~~~~

For general editor settings relating to coding style, line endings etc. (also
concerning other languages used in the application), the ``.editorconfig`` file
can be used in combination with an editor/plugin that supports it.
For more information, take a look at
`EditorConfig <https://editorconfig.org/>`__.

Pylint
~~~~~~

`Pylint <https://www.pylint.org/>`__ is a code analysis tool, which is included
as a dev dependency.
It can be used on the command line to aid with detecting common programming
mistakes.
For example, the following can be used to detect unused import statements,
ignoring some files that we do not care about:

.. code-block:: bash

  find kadi -name "*.py" ! -path "kadi/static/*" ! -path "kadi/migrations/*" ! -name "blueprint.py" | xargs pylint | grep "unused-import"
