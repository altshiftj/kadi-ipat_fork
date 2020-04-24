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


import itertools
import re

from docutils.parsers.rst import directives
from sphinxcontrib.autohttp.common import import_object
from sphinxcontrib.autohttp.flask import AutoflaskDirective
from sphinxcontrib.autohttp.flask_base import (
    AutoflaskBase as _AutoflaskBase,
    get_routes,
    prepare_docstring,
)

from kadi.config import BaseConfig


# The following codes are slightly modified versions of httpdomain's
# 'autoflask' directive and helper functions, which are available at the
# following URL:
# https://github.com/sphinx-contrib/httpdomain/tree/1.7/sphinxcontrib/autohttp
#
# httpdomain is licensed under the two-clause BSD license.
# =============================================================================
# Copyright (c) 2010 by the contributors (see AUTHORS file).
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# * Redistributions of source code must retain the above copyright notice, this
#   list of conditions and the following disclaimer.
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
# =============================================================================


def http_directive(method, paths, docstring, versions, scope_meta):
    method = method.lower().strip()
    if isinstance(docstring, str):
        docstring = docstring.splitlines()

    yield ''
    paths = [paths] if isinstance(paths, str) else paths
    for path in paths:
        yield '.. http:{}:: {}'.format(method, path)

    if versions is not None:
        yield ''
        versions = [str(v) + ' (latest)' if v == BaseConfig.API_VERSIONS[-1]
                    else str(v) for v in versions]
        versions.reverse()
        yield '   **Versions:** ``{}``'.format(', '.join(versions))

    yield ''
    if scope_meta is not None:
        scopes = scope_meta['scopes']
        operator = scope_meta['operator']
        yield '   **Required scopes:** ``{}``'.format(
            ' {} '.format(operator).join(scopes))

    yield ''
    for line in docstring:
        yield '   ' + line
    yield ''


def quickref_directive(method, path, docstring):
    method = method.lower().strip()
    if isinstance(docstring, str):
        docstring = docstring.splitlines()

    if len(docstring) > 0:
        description = docstring[0]
    else:
        description = ''

    ref = path.replace("<", "(").replace(">", ")") \
              .replace("/", "-").replace(":", "-")

    yield '    * - `{} {} <#{}-{}>`_'.format(
        method.upper(),
        path,
        method.lower(),
        ref,
    )
    yield '      - {}'.format(description)


class AutoflaskBase(_AutoflaskBase):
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

    def get_routes_iter(self, app):
        routes = self.inspect_routes(app)
        if 'view' in self.groupby:
            routes = self.groupby_view(routes)

        return routes

    def make_rst(self, **kwargs):
        app = import_object(self.arguments[0])

        autoquickref = self.options.get('autoquickref', False) is None
        if autoquickref:
            yield ''
            yield '.. list-table::'
            yield ''

            routes_iter = self.get_routes_iter(app)
            for method, paths, view_func, view_doc in routes_iter:
                docstring = prepare_docstring(view_doc)

                for path in paths:
                    for line in quickref_directive(method, path, docstring):
                        yield line

        routes_iter = self.get_routes_iter(app)
        for method, paths, view_func, view_doc in routes_iter:
            docstring = prepare_docstring(view_doc)

            default_versions = BaseConfig.API_VERSIONS
            versions = getattr(view_func, '_versions', default_versions)
            scope_meta = getattr(view_func, '_scope', None)

            for line in http_directive(
                        method,
                        paths,
                        docstring,
                        versions,
                        scope_meta,
                    ):
                yield line

    def inspect_routes(self, app):
        order = self.order or 'path'
        if self.endpoints:
            routes = itertools.chain(*[get_routes(app, endpoint, order)
                                       for endpoint in self.endpoints])
        else:
            routes = get_routes(app, order=order)

        for method, paths, endpoint in routes:
            try:
                blueprint, _, _ = endpoint.rpartition('.')
                if self.blueprints and blueprint not in self.blueprints:
                    continue
                if blueprint in self.undoc_blueprints:
                    continue
            except ValueError:
                pass

            if endpoint in self.undoc_endpoints:
                continue

            if endpoint == 'static':
                continue

            view = app.view_functions[endpoint]

            if self.modules and view.__module__ not in self.modules:
                continue

            if self.undoc_modules and view.__module__ in self.modules:
                continue

            # Filter out endpoints not being in the specificed package.
            if self.package and not view.__module__.startswith(self.package):
                continue

            # Filter out endpoints not having the correct HTTP method.
            if self.methods and method.lower() not in self.methods:
                continue

            view_class = getattr(view, 'view_class', None)
            if view_class is None:
                view_func = view
            else:
                view_func = getattr(view_class, method.lower(), None)

            # Filter out endpoints not allowing token access.
            scopes_meta = getattr(view_func, '_scope', None)
            if scopes_meta is not None and len(scopes_meta['scopes']) == 0:
                continue

            # Filter out endpoints not belonging to the given API version.
            if self.version:
                if not re.match(
                            '^.*_v{}$'.format(self.version.replace('.', '_')),
                            endpoint,
                        ):
                    continue
            else:
                if re.match('^.*_v[0-9]+.[0-9]+$', endpoint):
                    continue

            view_doc = view.__doc__ or ''
            if view_func and view_func.__doc__:
                view_doc = view_func.__doc__

            if not view_doc and 'include-empty-docstring' not in self.options:
                continue

            yield (method, paths, view_func, view_doc)


class Autoflask(AutoflaskBase, AutoflaskDirective):
    """Modified ``autoflask`` directive.

    Has some modified default values and filters and additionaly provides the
    following options:

    - ``:version:`` Specify a single API version that should be documented
      (based on the associated endpoints). If the option is not provided, all
      'unversioned' endpoints (which automatically point to the latest version)
      will be taken instead.
    - ``:package:`` Limits the documented endpoints to those in the specified
      package and its subpackages.
    - ``:methods:`` Limits the documented endpoints by specified HTTP methods.
      Multiple methods can be given separated by commas.

    **Example:**

    .. code-block:: rst

       :version: 1.0
       :package: kadi.modules.records.api
       :methods: get, post
    """


Autoflask.option_spec['version'] = directives.unchanged
Autoflask.option_spec['package'] = directives.unchanged
Autoflask.option_spec['methods'] = directives.unchanged


def setup(app):
    app.add_directive('autoflask', Autoflask)
