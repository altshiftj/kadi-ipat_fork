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


from flask import render_template
from flask_login import current_user

from kadi.ext.db import db
from kadi.modules.collections.models import Collection
from kadi.modules.groups.core import get_user_groups
from kadi.modules.groups.models import Group
from kadi.modules.permissions.core import get_permitted_objects
from kadi.modules.records.models import Record
from kadi.version import __version__

from .blueprint import bp


@bp.route('/')
def index():
    """The index/home page.

    Will change depending on wether the current user is authenticated or not.
    """
    if not current_user.is_authenticated:
        return render_template('main/index.html', version=__version__)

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

    groups = get_user_groups().order_by(Group.created_at.desc())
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
