static
======

This directory is not a normal python package, but instead contains different
subdirectories containing static files that will generally be served directly
by a web server to a client, including scripts, images, CSS and font files. It
also include a ``package.json`` file listing all frontend dependencies for use
by `npm <https://www.npmjs.com>`__.

Most importantly, the subdirectory ``js`` contains all JavaScript code, not
including smaller scripts written directly in the HTML templates. Inside, the
``components`` directory contains multiple, globally registered `Vue.js
<https://vuejs.org>`__ components, which are used to build custom HTML tags
that can be included in all templates where the Vue.js core library is used.
All other scripts contain different helper functions or code specific for one
page. These scripts are included the old fashioned way in the respective
templates.
