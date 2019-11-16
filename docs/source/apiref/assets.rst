assets
======

This directory is not a python package, but contains all frontend code, namely
JavaScript code (not including smaller scripts written directly in some HTML
templates) and stylesheets, found in the ``scripts`` and ``styles`` directories
respectively, as well as some related configuration files.

Most code inside the ``scripts`` directory is written in plain old (ES6)
JavaScript that is either used globally or only in certain pages. The
``scripts/components`` directory also contains some ``.vue`` files. Those files
contain `Vue.js <https://vuejs.org>`__ components, which can be used to build
custom, reusable HTML tags.

The ``styles`` directory contains all stylesheets used by the application.
Those can be either normal CSS files or ``.scss`` files using the `Sass
<https://sass-lang.com/>`__ language.

The configuration files are used to install all needed frontend dependencies
and to compile and bundle the sources. The dependencies are listed in
``package.json``, which is used by `npm <https://www.npmjs.com>`__, while the
compilation is done using `webpack <https://webpack.js.org/>`__ as specified in
``webpack.config.js``. Essentially, all files that or not either plain
JavaScript or CSS files will be compiled into code executable by the browser.
Furthermore, in a production environment those files will be minified as well.
All resulting files will be put into the ``kadi/static/dist`` directory where
they can be served directly by a web server.
