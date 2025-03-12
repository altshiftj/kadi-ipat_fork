# Copyright 2025 Karlsruhe Institute of Technology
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
import re

from docutils import nodes
from docutils.parsers.rst import directives
from docutils.statemachine import ViewList
from sphinx.util.docutils import SphinxDirective
from sphinx.util.nodes import nested_parse_with_titles
from sphinxcontrib.httpdomain import http_resource_anchor
from werkzeug.http import HTTP_STATUS_CODES

import kadi.lib.constants as const
from kadi.app import create_app
from kadi.lib.conversion import markdown_to_html
from kadi.lib.openapi import OpenAPISpec


ENDPOINT_REF_REGEX = re.compile(r"`(GET|POST|PATCH|PUT|DELETE) (/api.+?)`")

INDENT = 2 * " "


class OpenAPIDirective(SphinxDirective):
    """Sphinx directive to render the OpenAPI specification of Kadi4Mat's HTTP API.

    The specification is created dynamically before rendering it, using the current
    application and the API version specified via the directive's argument. To render
    the endpoints, the "httpdomain" Sphinx extension is used.
    """

    required_arguments = 1

    option_spec = {
        "tags": directives.unchanged,
        "methods": directives.unchanged,
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._app = create_app(environment=const.ENV_DEVELOPMENT)

    @property
    def version(self):
        return self.arguments[0]

    @property
    def tags(self):
        return self._get_list_option("tags")

    @property
    def methods(self):
        return self._get_list_option("methods")

    def _get_list_option(self, option):
        value = self.options.get(option)

        if value is None:
            return []

        return frozenset(re.split(r"\s*,\s*", value))

    def run(self):
        apispec = OpenAPISpec(self.version, app=self._app)
        result = ViewList()

        for line in self._make_rst(apispec.spec):
            result.append(line, "<openapi>")

        node = nodes.section()
        node.document = self.state.document
        nested_parse_with_titles(self.state, result, node)

        return node.children

    def _make_rst(self, apispec):
        yield ".. list-table::"
        yield f"{INDENT}:class: narrow-table"
        yield ""

        for method, path, operation in self._get_operations(apispec):
            anchor = http_resource_anchor(method, path)

            yield f"{INDENT}* - `{method.upper()} {path} <#{anchor}>`__"
            yield f"{2 * INDENT}- {operation['summary']}"

        for method, path, operation in self._get_operations(apispec):
            yield f".. http:{method.lower()}:: {path}"
            yield ""
            yield f"{INDENT}{operation['summary']}"

            if description := operation.get("description"):
                yield from self._make_description(description)

            yield from self._make_security(operation)
            yield from self._make_parameters(operation)
            yield from self._make_request_body(operation)
            yield from self._make_responses(operation)

    def _get_operations(self, apispec):
        for path, path_item in apispec["paths"].items():
            for method, operation in path_item.items():
                if (
                    not all(tag in operation["tags"] for tag in self.tags)
                    or method not in self.methods
                ):
                    continue

                yield method, path, operation

    def _make_description(self, description, indentation=1):
        # Replace textual references to other endpoints with a corresponding hyperlink.
        def _replace_reference(match):
            anchor = http_resource_anchor(match.group(1), match.group(2))
            return f"[{match.group(0)}](#{anchor})"

        description = ENDPOINT_REF_REGEX.sub(_replace_reference, description)

        yield ""
        yield f"{indentation * INDENT}.. raw:: html"
        yield ""
        yield f"{(indentation + 1) * INDENT}{markdown_to_html(description)}"

    def _make_security(self, operation):
        if "security" not in operation:
            return

        scopes = operation["security"][0]["bearerAuth"]

        if not scopes:
            return

        yield ""
        yield f"{INDENT}**Required scopes**"

        for scope in scopes:
            yield f"{2 * INDENT}* ``{scope}``"

    def _make_parameters(self, operation):
        if "parameters" not in operation:
            return

        parameters = {"path": [], "header": [], "query": []}

        for param in operation["parameters"]:
            parameters[param["in"]].append(param)

        if path_params := parameters["path"]:
            yield ""
            yield f"{INDENT}**Path parameters**"
            yield ""

            for param in path_params:
                yield f"{2 * INDENT}* **{param['name']}**: {param['schema']['type']}"

        if header_params := parameters["header"]:
            yield ""
            yield f"{INDENT}**Header parameters**"
            yield ""

            for param in header_params:
                param_str = f"**{param['name']}**: {param['schema']['type']}"

                if param.get("required", False):
                    param_str += " (*required*)"

                yield f"{2 * INDENT}* {param_str}"
                yield from self._make_description(param["description"], indentation=3)

        if query_params := parameters["query"]:
            yield ""
            yield f"{INDENT}**Query parameters**"
            yield ""

            for param in query_params:
                is_array = False
                schema = param["schema"]
                param_str = f"**{param['name']}**: "

                if schema["type"] == "array":
                    param_str += f"{schema['type']}<{schema['items']['type']}>"
                    is_array = True
                else:
                    param_str += schema["type"]

                if "default" in schema:
                    param_str += f" (*default:* ``{schema['default']}``)"

                yield f"{2 * INDENT}* {param_str}"
                yield from self._make_description(param["description"], indentation=3)

                if (minimum := schema.get("minimum")) is not None:
                    yield ""
                    yield f"{3 * INDENT}Minimum: ``{minimum}``"

                if (maximum := schema.get("maximum")) is not None:
                    yield ""
                    yield f"{3 * INDENT}Maximum: ``{maximum}``"

                if enum := schema.get("enum"):
                    values = ", ".join(f"``{value}``" for value in enum)
                    yield ""
                    yield f"{3 * INDENT}One of: {values}."

                if is_array:
                    yield ""
                    yield f"{3 * INDENT}*Can be specified more than once.*"

                yield ""

    def _make_request_body(self, operation):
        if "requestBody" not in operation:
            return

        request_body = operation["requestBody"]
        content = request_body["content"]

        if const.MIMETYPE_JSON not in content:
            return

        yield ""
        yield f"{INDENT}**Request body** (*JSON object*)"
        yield from self._make_description(request_body["description"], indentation=2)
        yield ""
        yield from self._make_request_schema(content[const.MIMETYPE_JSON]["schema"])

    def _make_request_schema(self, schema, indentation=4):
        for key, property_meta in schema["properties"].items():
            property_str = f"{indentation * ' '}* **{key}**: "
            property_types = []

            for prop in property_meta.get("oneOf", [property_meta]):
                # We assume that arrays don't contain objects with any nested
                # properties.
                if prop["type"] == "array":
                    property_types.append(f"array<{prop['items']['type']}>")
                else:
                    property_types.append(prop["type"])

            property_str += " | ".join(property_types)

            if key in schema.get("required", []):
                property_str += " (*required*)"

            yield property_str

            if property_meta.get("type") == "object":
                yield ""
                yield from self._make_request_schema(property_meta, indentation + 2)
                yield ""

    def _make_responses(self, operation):
        yield ""
        yield f"{INDENT}**Responses**"
        yield ""

        for status_code, response_meta in operation["responses"].items():
            yield (
                f"{2 * INDENT}* **{status_code}** -"
                f" *{HTTP_STATUS_CODES[int(status_code)]}*"
            )
            yield from self._make_description(
                response_meta["description"], indentation=3
            )


def setup(app):
    app.add_directive("openapi", OpenAPIDirective)

    return {
        "version": "0.1",
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }
