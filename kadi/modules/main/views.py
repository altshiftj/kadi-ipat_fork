from flask import render_template
from flask_login import current_user

from .blueprint import bp
from kadi.ext.db import db
from kadi.modules.collections.models import Collection
from kadi.modules.groups.core import get_user_groups
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.records.models import Record
from kadi.version import __version__


@bp.route('/')
def index():
    """The index/home page.

    Will change depending on wether the current user is authenticated or not.
    """
    if not current_user.is_authenticated:
        return render_template('main/index.html')

    records = get_permitted_objects(current_user, 'read', 'record').active()
    collections = get_permitted_objects(current_user, 'read', 'collection') \
        .active()

    object_queries = [(Record, records), (Collection, collections)]
    queries = []
    for model, query in object_queries:
        objects_query = query.with_entities(
            model.id,
            model.title,
            model.identifier,
            model.plain_description,
            model.visibility,
            model.last_modified.label('last_modified'),
            db.literal(model.__tablename__).label('type'),
        )
        queries.append(objects_query)

    objects = queries[0].union(*queries[1:]) \
        .order_by(db.desc('last_modified')) \
        .limit(5)

    groups = get_user_groups().order_by(Group.last_modified.desc())
    total_groups = groups.count()
    groups = groups.limit(5)

    return render_template(
        'main/home.html',
        title='Home',
        objects=objects,
        groups=groups,
        total_groups=total_groups,
    )


@bp.route('/about')
def about():
    """The about page."""
    return render_template(
        'main/about.html',
        title='About',
        version=__version__,
    )


@bp.route('/help')
def help():
    """The help page."""
    return render_template('main/help.html', title='Help')


@bp.route('/legals')
def legals():
    """The legals page."""
    return render_template('main/legals.html', title='Legals')


@bp.route('/privacy_policy')
def privacy_policy():
    """The privacy policy page. """
    return render_template('main/privacy_policy.html', title='Privacy Policy')
