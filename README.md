# Kadi4Mat

**Kadi4Mat** is the **Karlsruhe Data Infrastructure for Materials Science**, a
software for managing research data with the aim of combining new concepts with
established technologies and existing solutions.

More information as well as a restricted demo installation can be found
[here](https://kadi4mat.iam-cms.kit.edu/ "Kadi4Mat"). The work in progress
developer documentation can be found
[here](https://kadi4mat.readthedocs.io/en/latest/ "Kadi4Mat Documentation").

## Documentation

The source files of the current work in progress documentation can be found in
`docs/source`. Generating HTML from those files requires
[Sphinx](https://www.sphinx-doc.org/en/master/index.html "Sphinx"), a
Python-based documentation tool. It can be installed using the extra `[docs]`
dependencies defined in `setup.py` after cloning the repository:

`pip3 install -e <src>[docs]`

This will install Sphinx along with all other dependencies and the project
itself. Note that Kadi4Mat requires Python >=3.6. It is also recommended to use
a virtual environment, see [Virtualenv](https://virtualenv.pypa.io/en/latest/
"Virtualenv") for more information.

Afterwards, the documentation can be built running `make` in the project's root
directory:

`make -C docs/ html`

The generated documentation can then be found inside the `build/html`
directory:

`firefox docs/build/html/index.html`
