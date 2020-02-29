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


from contextlib import contextmanager

from flask import g

from kadi.ext.db import db


def get_revision_columns(model):
    """Parse the list of columns to revision for a specific model.

    See :func:`kadi.lib.revisions.core.setup_revisions`.

    :param model: The model to get the revisioned columns from.
    :return: A tuple containing a list of the simple columns (i.e. no
        relationships) to revision as string and a list of relationships to
        revision. The second list itself is made of tuples consisting of the
        name of the relationship and the list of colums to revision as strings,
        similar to the first list.
    """
    cols = []
    rels = []

    for revision in model.Meta.revision:
        # For relationships, the values in the brackets specify the attributes
        # that should be saved for each (or possibly just one) object.
        if '[' in revision and ']' in revision:
            start = revision.index('[')
            end = revision.index(']')

            rel = revision[:start]
            rel_cols = revision[start + 1:end].split(',')
            rel_cols = [rel_col.strip() for rel_col in rel_cols]

            rels.append((rel, rel_cols))
        else:
            cols.append(revision)

    return cols, rels


@contextmanager
def revision_context(user, autoflush=True):
    """Context manager to set a specific user for a revision.

    **Example:**

    .. code-block:: python3

        with revision_context(user):
            pass

    :param user: The user that should be treated as the creator of a revision
        or ``None`` if no revisions should be created. See also
        :func:`kadi.lib.revisions.core.create_revision`.
    :param autoflush: (optional) Flag indicating wether the session should be
        flushed once the context manager exits. This basically means creating
        the revision at that point. See also
        :func:`kadi.lib.revisions.core.setup_revisions`.
    """
    try:
        prev_user = g.rev_user
        had_user_context = True
    except AttributeError:
        had_user_context = False

    g.rev_user = user

    try:
        yield
    finally:
        if autoflush:
            db.session.flush()

        if had_user_context:
            g.rev_user = prev_user
        else:
            if hasattr(g, 'rev_user'):
                del g.rev_user
