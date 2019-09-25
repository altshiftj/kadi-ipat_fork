from flask import flash, redirect, render_template
from flask_login import current_user, login_required

from .blueprint import bp
from .forms import FeedbackForm
from kadi.ext.db import db
from kadi.lib.flask import url_for
from kadi.modules.collections.models import Collection
from kadi.modules.groups.groups import get_user_groups
from kadi.modules.groups.models import Group
from kadi.modules.notifications.mails import send_feedback_mail
from kadi.modules.permissions.permissions import get_permitted_objects
from kadi.modules.records.models import Record
from kadi.version import __version__


@bp.route('/')
def index():
    if current_user.is_anonymous:
        return redirect(url_for('accounts.login'))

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
        'index.html',
        title='Home',
        objects=objects,
        groups=groups,
        total_groups=total_groups,
    )


@bp.route('/about')
def about():
    return render_template('about.html', title='About', version=__version__)


@bp.route('/help')
@login_required
def help():
    return render_template('help.html', title='Help')


@bp.route('/feedback', methods=['GET', 'POST'])
@login_required
def feedback():
    form = FeedbackForm()
    if form.validate_on_submit():
        if send_feedback_mail(current_user, form.feedback.data):
            flash('Feedback sent successfully.', 'success')
            return redirect(url_for('main.feedback'))
        else:
            flash('Error sending feedback.', 'danger')

    return render_template(
        'feedback.html',
        title='Feedback',
        form=form,
    )
