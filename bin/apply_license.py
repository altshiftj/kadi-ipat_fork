#!/usr/bin/env python3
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
import glob
import itertools
import os
from datetime import datetime
from datetime import timezone

import click


LICENSE = """{comment_start}Copyright {year} Karlsruhe Institute of Technology
{comment_middle}
{comment_middle}Licensed under the Apache License, Version 2.0 (the "License");
{comment_middle}you may not use this file except in compliance with the License.
{comment_middle}You may obtain a copy of the License at
{comment_middle}
{comment_middle}    http://www.apache.org/licenses/LICENSE-2.0
{comment_middle}
{comment_middle}Unless required by applicable law or agreed to in writing, software
{comment_middle}distributed under the License is distributed on an "AS IS" BASIS,
{comment_middle}WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
{comment_middle}See the License for the specific language governing permissions and
{comment_middle}limitations under the License.{comment_end}"""


FILE_TYPE_CONFIG = {
    ".py": {
        "comment_start": "# ",
        "comment_middle": "# ",
        "comment_end": "",
        "empty_lines": 0,
    },
    ".js": {
        "comment_start": "/* ",
        "comment_middle": " * ",
        "comment_end": " */",
        "empty_lines": 1,
    },
    ".css": {
        "comment_start": "/* ",
        "comment_middle": " * ",
        "comment_end": " */",
        "empty_lines": 1,
    },
    ".scss": {
        "comment_start": "/* ",
        "comment_middle": " * ",
        "comment_end": " */",
        "empty_lines": 1,
    },
    ".vue": {
        "comment_start": "<!-- ",
        "comment_middle": "   - ",
        "comment_end": " -->",
        "empty_lines": 1,
    },
    ".html": {
        "comment_start": "{# ",
        "comment_middle": " # ",
        "comment_end": " #}",
        "empty_lines": 1,
    },
}


@click.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("-a", "--apply", is_flag=True, help="Apply all missing license headers.")
def apply_license(path, apply):
    """Check for Apache 2.0 license headers in one or multiple files.

    The given PATH can be either a file or a path that will be searched recursively for
    suitable file types to apply the header on. The supported file types are: *.py,
    *.js, *.css, *.scss, *.vue and *.html.
    """
    if os.path.isfile(path):
        files = [path]
    else:
        files = itertools.chain(
            *[
                glob.iglob(os.path.join(path, "**", "*" + file_type), recursive=True)
                for file_type in FILE_TYPE_CONFIG
            ]
        )

    current_year = datetime.now(timezone.utc).year
    found_missing_headers = False

    for file in files:
        if os.path.isdir(file):
            continue

        _, file_type = os.path.splitext(file)
        if file_type not in FILE_TYPE_CONFIG:
            continue

        with open(file, "r+") as f:
            config = FILE_TYPE_CONFIG[file_type]

            header = LICENSE.format(
                year=current_year,
                comment_start=config["comment_start"],
                comment_middle=config["comment_middle"],
                comment_end=config["comment_end"],
            )
            header = "\n".join([line.rstrip() for line in header.split("\n")])

            for line_f, line_header in itertools.zip_longest(f, header.split("\n")):
                if line_header is None:
                    break

                if not line_f == (line_header + "\n"):
                    found_missing_headers = True

                    if apply:
                        f.seek(0)
                        file_content = f.read()

                        f.seek(0)
                        f.write(header)

                        if file_content:
                            f.write("\n" * (config["empty_lines"] + 1))
                        else:
                            # Empty file, just write a single newline.
                            f.write("\n")

                        f.write(file_content)
                        f.truncate()

                        click.secho(f"Applied license header to '{file}'.", fg="green")
                    else:
                        click.echo(f"No license header found in '{file}'.")

                    break

    if apply:
        click.secho("Finished applying licenses.", fg="green")
    else:
        click.secho("Finished checking files.", fg="green")

    if found_missing_headers and not apply:
        click.echo("\nRerun with -a/--apply to apply the missing license headers.")


if __name__ == "__main__":
    # pylint: disable=no-value-for-parameter
    apply_license()
