# Kadi4Mat [![pipeline status](https://izbs-vm-gitlab.imp/kadi/kadi/badges/master/pipeline.svg)](https://izbs-vm-gitlab.imp/kadi/kadi/commits/master)

## Documentation

The source files of the documentation can be found in `docs`.

Generating HTML from those files requires Sphinx, which can be installed using:

`pip install sphinx sphinx_rtd_theme`

The documentation can then be built using:

`make -C docs/ html`

`firefox docs/build/html/index.html`
