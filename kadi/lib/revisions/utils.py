from contextlib import contextmanager

from flask import g

from kadi.ext.db import db


def get_revision_columns(model):
    cols = []
    rels = []

    for revision in model.Meta.revision:
        # For relationships, the values in the brackets specify the attributes
        # that should be saved for each (or possibly just one) object.
        if '[' in revision and ']' in revision:
            start = revision.index('[')
            end = revision.index(']')

            rel = revision[:start]
            attrs = revision[start + 1:end].split(',')
            attrs = [attr.strip() for attr in attrs]

            rels.append((rel, attrs))
        else:
            cols.append(revision)

    return cols, rels


@contextmanager
def revision_context(user, autoflush=True):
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
            # Flushing here basically means creating the revision.
            db.session.flush()

        if had_user_context:
            g.rev_user = prev_user
        else:
            # If no user was specified before, keep it that way.
            del g.rev_user
