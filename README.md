# Kadi4Mat [![pipeline status](https://172.22.212.80/kadi/kadi/badges/master/pipeline.svg)](https://172.22.212.80/kadi/kadi/commits/master)

**Kadi4Mat**, the **Karlsruhe Data Infrastructure for Materials Science**

## Documentation

The source files of the documentation can be found in `docs`.

Generating HTML from those files requires Sphinx, which can be installed using:

`sudo apt install python3-sphinx python3-sphinx-rtd-theme`

Afterwards, the documentation can be built using:

`make -C docs/ html`

The generated documentation can be found inside the `build/html` directory:

`firefox docs/build/html/index.html`
