#!/usr/bin/env python3
# Copyright 2021 Karlsruhe Institute of Technology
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
import re
import subprocess
from collections import OrderedDict

import click


EXTRAS = ["dev", "docs"]


def _get_max_len(header, requirements, key):
    max_value_len = max(len(line[key]) for line in requirements.values())
    return max(len(header), max_value_len)


@click.command()
def check_requirements():
    """Check the requirements and versions of all dependencies defined in setup.py."""
    dependencies = OrderedDict()
    setup_py = os.path.join(os.path.dirname(__file__), "..", "setup.py")

    # Parse the requirements defined in setup.py.
    with open(setup_py, encoding="utf-8") as f:
        lines = f.readlines()

        for extra in [None, *EXTRAS]:
            lines_iter = iter(lines)

            for line in lines_iter:
                if (extra is None and "install_requires" in line) or (
                    extra is not None and "extras_require" in line
                ):
                    break

            if extra is not None:
                for line in lines_iter:
                    if f'"{extra}":' in line:
                        break

            for line in lines_iter:
                line = line.strip()

                if line == "],":
                    break

                package = re.split("[<>=[]", line)[0][1:]
                dependencies[package] = {
                    "requirement": line[1:-2],
                    "extra": extra or "-",
                }

    # Get the package versions via "pip list".
    for outdated in [False, True]:
        cmd = ["pip", "list"] if not outdated else ["pip", "list", "--outdated"]
        result = subprocess.run(cmd, stdout=subprocess.PIPE)
        lines = [line.strip() for line in result.stdout.decode().splitlines()]

        for line in lines[2:]:
            package_info = line.split()
            package = package_info[0]

            if package in dependencies:
                if not outdated:
                    dependencies[package]["current"] = package_info[1]
                    dependencies[package]["latest"] = package_info[1]
                else:
                    dependencies[package]["latest"] = package_info[2]

    # Print all requirements and versions.
    requirement_header = "Requirement"
    extra_header = "Extra"
    current_ver_header = "Current version"
    latest_ver_header = "Latest version"

    requirement_len = _get_max_len(requirement_header, dependencies, "requirement")
    extra_len = _get_max_len(extra_header, dependencies, "extra")
    current_ver_len = _get_max_len(current_ver_header, dependencies, "current")
    latest_ver_len = _get_max_len(latest_ver_header, dependencies, "latest")

    click.echo(
        f"{requirement_header.ljust(requirement_len)}"
        f"  {extra_header.ljust(extra_len)}"
        f"  {current_ver_header.ljust(current_ver_len)}"
        f"  {latest_ver_header.ljust(latest_ver_len)}"
    )
    click.echo(
        f"{'=' * requirement_len}"
        f"  {'=' * extra_len}"
        f"  {'=' * current_ver_len}"
        f"  {'=' * latest_ver_len}"
    )

    for requirement_meta in dependencies.values():
        dependency_str = (
            f"{requirement_meta['requirement'].ljust(requirement_len)}"
            f"  {requirement_meta['extra'].ljust(extra_len)}"
            f"  {requirement_meta['current'].ljust(current_ver_len)}"
            f"  {requirement_meta['latest'].ljust(latest_ver_len)}"
        )

        if (requirement_meta["current"] != requirement_meta["latest"]) or (
            requirement_meta["current"] not in requirement_meta["requirement"]
        ):
            click.secho(dependency_str, fg="yellow")
        else:
            click.echo(dependency_str)


if __name__ == "__main__":
    # pylint: disable=no-value-for-parameter
    check_requirements()
