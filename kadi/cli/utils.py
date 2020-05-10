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
import shutil
import subprocess
import sys
from functools import wraps

import click
from flask import current_app


def echo(msg="", **kwargs):
    r"""Print a styled message to a file or stdout.

    Wraps Click's ``secho`` function.

    :param msg: (optional) The message to print.
    :param \**kwargs: Additional keyword arguments to pass to ``secho``.
    """
    click.secho(msg, **kwargs)


def warning(msg="", **kwargs):
    r"""Print a warning message to a file or stdout.

    Uses :func:`echo` with a fixed yellow foreground color.

    :param msg: (optional) The message to print.
    :param \**kwargs: Additional keyword arguments to pass to :func:`echo`.
    """
    echo(msg, fg="yellow", **kwargs)


def danger(msg="", **kwargs):
    r"""Print an error message to a file or stdout.

    Uses :func:`echo` with a fixed red foreground color.

    :param msg: (optional) The message to print.
    :param \**kwargs: Additional keyword arguments to pass to :func:`echo`.
    """
    echo(msg, fg="red", **kwargs)


def success(msg="", **kwargs):
    r"""Print a success message to a file or stdout.

    Uses :func:`echo` with a fixed green foreground color.

    :param msg: (optional) The message to print.
    :param \**kwargs: Additional keyword arguments to pass to :func:`echo`.
    """
    echo(msg, fg="green", **kwargs)


def ensure_not_prod(allow_force=False):
    """Decorator to ensure a command is not used in a production environment.

    This can prevent potentially unsafe commands to be accidentally run when working
    inside a production environment. The environment that is checked is the one the
    current app is configured with.

    :param allow_force: (optional) Flag indicating wether the command can be forced to
        run regardless using the ``--force`` flag.
    """

    def decorator(func):
        if allow_force:
            click.option(
                "--force",
                is_flag=True,
                help="Force this command to run even if inside a production"
                " environment.",
            )(func)

        @wraps(func)
        def decorated_command(*args, **kwargs):
            force = kwargs.pop("force", False)
            if current_app.env == "production":
                if allow_force:
                    if force:
                        func(*args, **kwargs)
                    else:
                        warning(
                            "You are working inside a production environment and"
                            " running this command could be dangerous. If you want to"
                            " run it regardless, use the flag --force."
                        )
                else:
                    danger(
                        "This command cannot be used when working inside a production"
                        " environment."
                    )
            else:
                func(*args, **kwargs)

        return decorated_command

    return decorator


def run_npm(args):
    """Convenience function to run npm.

    Automatically uses the path configured in ``ASSETS_PATH`` in the application's
    configuration as prefix. Requires npm to be on the PATH, otherwise the command will
    exit with status code 1.

    :param args: A list of arguments to pass to npm.
    """
    if not shutil.which("npm"):
        danger("'npm' not found in PATH, maybe Node.js is not installed?")
        sys.exit(1)

    prefix = ["--prefix", current_app.config["ASSETS_PATH"]]
    subprocess.call(["npm"] + args + prefix)
