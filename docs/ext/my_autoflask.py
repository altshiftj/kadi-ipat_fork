# The following codes are slightly modified versions of httpdomain's
# 'autoflask' directive and helper functions, which are available on the
# following URL:
# https://github.com/sphinx-contrib/httpdomain/tree/1.7/sphinxcontrib/autohttp
#
# httpdomain is licensed under the two-clause BSD license.
# ======================================================================
# Copyright (c) 2010 by the contributors (see AUTHORS file).
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# * Redistributions of source code must retain the above copyright
#   notice, this list of conditions and the following disclaimer.
#
# * Redistributions in binary form must reproduce the above copyright notice,
#   this list of conditions and the following disclaimer in the documentation
#   and/or other materials provided with the distribution.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.
# =====================================================================


import itertools
import re

from docutils.parsers.rst import directives
from sphinxcontrib.autohttp.common import import_object
from sphinxcontrib.autohttp.flask import AutoflaskDirective
from sphinxcontrib.autohttp.flask_base import (
    get_routes,
    prepare_docstring,
    get_blueprint,
    quickref_directive,
)

from kadi.config import BaseConfig


def http_directive(method, path, versions, content):
    method = method.lower().strip()
    if isinstance(content, str):
        content = content.splitlines()
    yield ''
    paths = [path] if isinstance(path, str) else path
    for path in paths:
        yield '.. http:{method}:: {path}'.format(**locals())

    # Print the API versions in reverse order, marking the latest one as well.
    yield ''
    versions = [str(v) + ' (latest)' if v == BaseConfig.API_VERSIONS[-1]
                else str(v) for v in versions]
    versions.reverse()
    yield '   ``Versions: {}``'.format(', '.join(versions))

    yield ''
    for line in content:
        yield '   ' + line
    yield ''


class MyAutoflask(AutoflaskDirective):
    """Modified 'autoflask' directive.

    Additionaly provides the following options:

    - ``:version:`` Specify a single API version that should be documented
      (based on the associated endpoints). If the option is not provided, all
      'unversioned' endpoints (which automatically point to the latest version)
      will be taken instead.
    - ``:package:`` Limits the documented endpoints to those in the specified
      package or subpackages.
    - ``:methods:`` Limits the documented endpoints by specified HTTP methods.
      Multiple methods can be given separated by commas.

    .. code-block:: rst

       :version: 1.0
       :package: kadi.modules.records.api
       :methods: get, post
    """
    @property
    def version(self):
        return self.options.get('version', None)

    @property
    def package(self):
        return self.options.get('package', None)

    @property
    def methods(self):
        methods = self.options.get('methods', None)
        if not methods:
            return None
        return [m.lower() for m in re.split(r'\s*,\s*', methods)]

    def inspect_routes(self, app):
        order = self.order or 'path'
        if self.endpoints:
            routes = itertools.chain(*[get_routes(app, endpoint, order)
                                       for endpoint in self.endpoints])
        else:
            routes = get_routes(app, order=order)

        for method, paths, endpoint in routes:
            try:
                blueprint, _, endpoint_internal = endpoint.rpartition('.')
                if self.blueprints and blueprint not in self.blueprints:
                    continue
                if blueprint in self.undoc_blueprints:
                    continue
            except ValueError:
                pass

            if endpoint in self.undoc_endpoints:
                continue

            static_url_path = app.static_url_path
            if ('undoc-static' in self.options and endpoint == 'static' and
                    static_url_path + '/(path:filename)' in paths):
                continue
            view = app.view_functions[endpoint]

            # Check the package option.
            if self.package and not view.__module__.startswith(self.package):
                continue

            # Check the methods option.
            if self.methods and method.lower() not in self.methods:
                continue

            if self.modules and view.__module__ not in self.modules:
                continue

            if self.undoc_modules and view.__module__ in self.modules:
                continue

            view_class = getattr(view, 'view_class', None)
            if view_class is None:
                view_func = view
            else:
                view_func = getattr(view_class, method.lower(), None)

            view_doc = view.__doc__ or ''
            if view_func and view_func.__doc__:
                view_doc = view_func.__doc__

            if not view_doc and 'include-empty-docstring' not in self.options:
                continue

            # Filter out the incorrect API versions.
            if self.version:
                if not re.match(
                            '^.*_v{}$'.format(self.version.replace('.', '_')),
                            endpoint,
                        ):
                    continue
            else:
                if re.match('^.*_v[0-9]+.[0-9]+$', endpoint):
                    continue

            yield (method, paths, view_func, view_doc)

    def make_rst(self, qref=False):
        app = import_object(self.arguments[0])
        routes = self.inspect_routes(app)
        if 'view' in self.groupby:
            routes = self.groupby_view(routes)
        for method, paths, view_func, view_doc in routes:
            docstring = prepare_docstring(view_doc)
            if qref:
                auto = self.options.get('autoquickref', False) is None
                blueprint = get_blueprint(app, view_func)
                for path in paths:
                    row = quickref_directive(method, path, docstring,
                                             blueprint, auto=auto)
                    yield row
            else:
                # Pass on the API versions here as well, taking all versions as
                # fallback.
                versions = getattr(
                    view_func,
                    'versions',
                    BaseConfig.API_VERSIONS,
                )
                for line in http_directive(method, paths, versions, docstring):
                    yield line


MyAutoflask.option_spec['version'] = directives.unchanged
MyAutoflask.option_spec['package'] = directives.unchanged
MyAutoflask.option_spec['methods'] = directives.unchanged


def setup(app):
    app.add_directive('my_autoflask', MyAutoflask)
