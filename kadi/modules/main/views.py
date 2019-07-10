from flask import (
    abort,
    current_app,
    redirect,
    render_template,
    request,
)
from flask_login import current_user

from .blueprint import bp
from kadi.ext.db import db
from kadi.lib.flask import url_for
from kadi.lib.util import create_pagination
from kadi.modules.collections.models import Collection
from kadi.modules.permissions.permissions import get_permitted_objects
from kadi.modules.records.models import Record
from kadi.version import __version__

@bp.route('/')
def index():
    if current_user.is_anonymous:
        return redirect(url_for('users.login'))

    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['RESULTS_PER_PAGE']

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
            model.description,
            model.visibility,
            model.created_at.label('created_at'),
            db.literal(model.__tablename__).label('type'),
        )
        queries.append(objects_query)

    objects = queries[0].union(*queries[1:]) \
        .order_by(db.desc('created_at')) \
        .limit(per_page) \
        .all()

    groups = current_user.groups.active().paginate(page, per_page, False)
    total_groups = groups.total
    groups = groups.items

    pagination = create_pagination(total_groups, page, per_page)

    return render_template(
        'index.html',
        title='Home',
        objects=objects,
        groups=groups,
        total_groups=total_groups,
        pages=pagination.pages,
        has_next=pagination.has_next,
        has_prev=pagination.has_prev,
        args={'page': page},
    )

@bp.route('/about')
def about():
    return render_template(
        'about.html',
        title='About',
        version=__version__,
    )
