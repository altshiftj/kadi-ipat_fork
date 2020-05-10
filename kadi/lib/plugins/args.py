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
import re

from kadi.lib.exceptions import KadiArgParseError
from kadi.lib.utils import named_tuple


# pylint: skip-file


class ArgumentParser:
    def __init__(self):
        self.args = {}

    def add_arg(self, arg):
        if arg.name not in self.args:
            self.args[arg.name] = arg

    def parse_args(self, input_dict):
        results = {}
        data = {}
        has_error = False

        for name, arg in self.args.items():
            results[name] = {
                "input": input_dict.get(name),
                "value": None,
                "error": None,
            }

            try:
                results[name]["value"] = arg.parse(input_dict.get(name))
            except KadiArgParseError as e:
                results[name]["error"] = str(e)
                has_error = True

            data[name] = results[name]["value"]

        return named_tuple(
            "ParsedArgs", results=results, data=data, has_error=has_error
        )


class Argument:
    def __init__(
        self,
        name,
        title=None,
        description="",
        required=False,
        arg_type=None,
        one_of=None,
        default=None,
        nargs=1,
    ):
        self.name = name
        self.title = title if title is not None else name
        self.description = description
        self.required = required
        self.arg_type = arg_type if arg_type is not None else str
        self.one_of = one_of
        self.default = default
        self.nargs = nargs if (nargs >= -1 and nargs != 0) else 1

        if not re.match("^[a-z0-9]+[a-z0-9-_]*$", self.name):
            raise Exception("Invalid argument name.")

        if self.arg_type not in [str, int, float, bool]:
            raise Exception("Invalid argument type.")

        # Only singular boolean values are allowed using a fixed selection.
        if self.arg_type == bool:
            self.nargs = 1
            self.one_of = None

        if self.one_of is not None:
            # If one_of is set, we expect only a single value.
            self.nargs = 1

            for value in self.one_of:
                self._check_default_value(value)

            if self.default is not None and self.default not in self.one_of:
                raise Exception("Default value not in one_of.")

        elif self.default is not None:
            if nargs == 1:
                self._check_default_value(self.default)
            else:
                if not isinstance(self.default, list):
                    raise Exception("Default value is not a list.")

                if len(self.default) != self.nargs and self.nargs != -1:
                    raise Exception("Invalid number of default values.")

                for value in self.default:
                    self._check_default_value(value)

    def _check_default_value(self, value):
        if not isinstance(value, self.arg_type):
            raise Exception("Invalid default value type.")

    def _convert_value(self, value):
        try:
            if self.arg_type == bool:
                if value.lower() == "true":
                    return True
                return False

            return self.arg_type(value)
        except ValueError:
            raise KadiArgParseError("Invalid argument type.")

    def parse(self, value):
        if value is not None and not isinstance(value, str):
            raise KadiArgParseError("Value has to be a string or 'None'.")

        if value is not None:
            value = value.strip()

        if not value:
            if self.required and self.default is None:
                raise KadiArgParseError("Argument is required.")
            return self.default

        if self.nargs == 1:
            value = self._convert_value(value)

            if self.one_of is not None and value not in self.one_of:
                raise KadiArgParseError("Invalid choice.")

            return value

        else:
            values = value.split()
            if len(values) != self.nargs and self.nargs != -1:
                raise KadiArgParseError("Invalid number of arguments.")

            results = []
            for value in values:
                results.append(self._convert_value(value))

            return results
