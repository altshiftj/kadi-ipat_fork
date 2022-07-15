# Copyright 2020 Karlsruhe Institute of Technology
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
import os
import sys
from datetime import datetime
from datetime import timezone

import kadi.lib.constants as const
from kadi import __version__


# Use the development environment when importing the application.
os.environ["FLASK_ENV"] = const.ENV_DEVELOPMENT


# Configuration file for the Sphinx documentation builder.
#
# This file only contains a selection of the most common options. For a full
# list see the documentation:
# http://www.sphinx-doc.org/en/master/config

# -- Path setup --------------------------------------------------------------

# If extensions (or modules to document with autodoc) are in another directory,
# add these directories to sys.path here. If the directory is relative to the
# documentation root, use os.path.abspath to make it absolute, like shown here.
sys.path.append(os.path.abspath(".."))

# -- Project information -----------------------------------------------------

project = "Kadi4Mat"
copyright = f"{datetime.now(timezone.utc).year}, Karlsruhe Institute of Technology"
author = "Karlsruhe Institute of Technology"

# The full version, including alpha/beta/rc tags
release = __version__

# -- General configuration ---------------------------------------------------

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom ones.
extensions = [
    "ext.autoflask",
    "myst_parser",
    "sphinx_substitution_extensions",
    "sphinx.ext.autodoc",
    "sphinx.ext.viewcode",
    "sphinxcontrib.httpdomain",
]

# Configuration of Sphinx extensions.
autodoc_default_options = {
    "exclude-members": "cache_ok",
    "member-order": "bysource",
    "show-inheritance": True,
}

# Add any paths that contain templates here, relative to this directory.
# templates_path = ['_templates']

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
exclude_patterns = []

# Change master doc from 'contents' to 'index'.
master_doc = "index"

# -- Options for HTML output -------------------------------------------------

# The theme to use for HTML and HTML Help pages. See the documentation for a
# list of builtin themes.
html_theme = "sphinx_rtd_theme"

# Theme-specific options.
html_theme_options = {
    "logo_only": True,
    "navigation_depth": 5,
}

# Add any paths that contain custom static files (such as style sheets) here,
# relative to this directory. They are copied after the builtin static files,
# so a file named "default.css" will overwrite the builtin "default.css".
html_static_path = ["_static"]

# Custom CSS files relative to the static path.
html_css_files = ["custom.css"]

# A logo to be placed at the top of the sidebar.
html_logo = "_images/kadi_rtd.svg"

# A custom favicon for the browser to use.
html_favicon = "_images/favicon.ico"

# Substitutions that will be available in every source file. Mostly used as a workaround
# for dynamic content, since Sphinx does not support nested markup.
rst_prolog = f"""
.. |install-script| replace:: https://gitlab.com/iam-cms/kadi/-/raw/v{release}/bin/install_production.sh
.. |install-script-link| replace:: `here <https://gitlab.com/iam-cms/kadi/-/blob/v{release}/bin/install_production.sh>`__
"""
