# Kadi4Mat

**Kadi4Mat** is the **Karlsruhe Data Infrastructure for Materials Science**, a
software for managing research data with the aim of combining new concepts with
established technologies and existing solutions.

## Documentation

The work in progress documentation can be found [here](http://172.22.212.50)
(only reachable internally at the moment, i.e. inside the subnet
172.22.212.0/24).

*Alternatively*, if you know what you are doing, you can build the
documentation yourself. The source files of the documentation can be found in
`docs/source`. Generating HTML from those files requires
[Sphinx](https://www.sphinx-doc.org/en/master/index.html), which can be
installed using the extra `[docs]` dependencies defined in `setup.py`, along
all other dependencies and the project itself of course (running this inside a
virtual environment is recommended as always):

`pip install -e <src>[docs]`

Afterwards, the documentation can be built using:

`make -C docs/ html`

The generated documentation can then be found inside the `build/html`
directory:

`firefox docs/build/html/index.html`
