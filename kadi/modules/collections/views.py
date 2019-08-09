from flask import (
    current_app,
    flash,
    redirect,
    render_template,
    request,
)
from flask_login import current_user, login_required

from .blueprint import bp
from .collections import create_collection, search_collections
from .forms import (
    AddPermissionsForm,
    EditCollectionForm,
    LinkObjectsForm,
    NewCollectionForm,
)
from .models import Collection
from kadi.ext.db import db
from kadi.lib.conversion import strip_html
from kadi.lib.db import update_object
from kadi.lib.flask import request_args_to_dict, url_for
from kadi.lib.common.views import add_roles, add_object_links
from kadi.lib.utils import create_pagination
from kadi.modules.accounts.models import User
from kadi.modules.groups.models import Group
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    permission_required,
)
from kadi.modules.records.models import Record

@bp.route('')
@login_required
def collections():
    args = request_args_to_dict(request.args, {
        'group': ([str], []),
        'sort': (str, 'relevance'),
        'query': (str, ''),
        'page': (int, 1),
        'group_limit': (int, 10),
    })

    collections = get_permitted_objects(current_user, 'read', 'collection') \
        .active()

    groups = get_permitted_objects(current_user, 'read', 'group') \
        .active() \
        .order_by(Group.identifier)

    per_page = current_app.config['RESULTS_PER_PAGE']
    collections, total_collections = search_collections(
        query=args['query'],
        groups=args['group'],
        sort=args['sort'],
        page=args['page'],
        per_page=per_page,
        collections_query=collections,
        groups_query=groups,
    )

    pagination = create_pagination(total_collections, args['page'], per_page)

    if args['group_limit'] > 0:
        groups = groups.limit(args['group_limit'])
    else:
        args['group_limit'] = 0
    groups = [group.identifier for group in groups]

    return render_template(
        'collections/collections.html',
        title='Collections',
        collections=collections,
        total_collections=total_collections,
        pages=pagination.pages,
        has_next=pagination.has_next,
        has_prev=pagination.has_prev,
        groups=groups,
        args=args,
    )

@bp.route('/new', methods=['GET', 'POST'])
@permission_required('create', 'collection', None)
def new_collection():
    form = NewCollectionForm()

    if request.method == 'POST':
        if form.validate():
            rendered_md = request.form.get('rendered_md', '')

            collection = create_collection(
                identifier=form.identifier.data,
                title=form.title.data,
                description=form.description.data,
                plain_description=strip_html(rendered_md),
                visibility=form.visibility.data,
            )
            db.session.commit()

            flash('Collection created successfully.', 'success')
            return redirect(url_for(
                'collections.view_collection',
                id=collection.id,
            ))

        flash('Error creating collection.', 'danger')

    return render_template(
        'collections/new_collection.html',
        title='New Collection',
        form=form,
        js_resources={
            'title': form.title.data or '',
            'description': form.description.data,
        },
    )

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@permission_required('update', 'collection', 'id')
def edit_collection(id):
    collection = Collection.query.get_active_or_404(id)
    form = EditCollectionForm(
        obj=collection,
        collection=collection,
    )

    if request.method == 'POST':
        if form.validate():
            rendered_md = request.form.get('rendered_md', '')

            update_object(
                collection,
                title=form.title.data,
                identifier=form.identifier.data,
                description=form.description.data,
                plain_description=strip_html(rendered_md),
                visibility=form.visibility.data,
            )
            db.session.commit()

            flash('Changes saved successfully.', 'success')
            return redirect(url_for(
                'collections.view_collection',
                id=collection.id,
            ))

        flash('Error editing collection.', 'danger')

    return render_template(
        'collections/edit_collection.html',
        title='Edit',
        form=form,
        collection=collection,
        js_resources={
            'title': form.title.data or '',
            'description': form.description.data,
        },
    )

@bp.route('/<int:id>')
@permission_required('read', 'collection', 'id')
def view_collection(id):
    collection = Collection.query.get_active_or_404(id)
    return render_template(
        'collections/view_collection.html',
        collection=collection,
    )

@bp.route('/<int:id>/links', methods=['GET', 'POST'])
@permission_required('link', 'collection', 'id')
def link_objects(id):
    collection = Collection.query.get_active_or_404(id)

    form = LinkObjectsForm()
    if form.validate_on_submit():
        add_object_links(Record, collection.records, form.records.data)
        add_object_links(Group, collection.groups, form.groups.data)
        db.session.commit()
        flash('Changes saved successfully.', 'success')

    return render_template(
        'collections/link_objects.html',
        title='Links',
        form=form,
        collection=collection,
        js_resources={
            'select_records_endpoint': url_for('api.select_records'),
            'select_groups_endpoint': url_for('api.select_groups'),
        },
    )

@bp.route('/<int:id>/permissions', methods=['GET', 'POST'])
@permission_required('permissions', 'collection', 'id')
def manage_permissions(id):
    collection = Collection.query.get_active_or_404(id)

    form = AddPermissionsForm()
    for role, _ in Collection.Meta.roles:
        form.role.choices.append((role, role.capitalize()))

    if form.validate_on_submit():
        add_roles(User, form.users.data, collection, form.role.data)
        add_roles(Group, form.groups.data, collection, form.role.data)
        flash('Changes saved successfully.', 'success')
        db.session.commit()

    return render_template(
        'collections/manage_permissions.html',
        title='Permissions',
        form=form,
        collection=collection,
        js_resources={
            'select_users_endpoint': url_for('api.select_users'),
            'select_groups_endpoint': url_for('api.select_groups'),
            'get_collection_roles_endpoint': url_for(
                'api.get_collection_roles',
            ),
        },
    )
