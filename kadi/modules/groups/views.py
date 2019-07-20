from flask import (
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
)
from flask_login import current_user, login_required

from .blueprint import bp
from .forms import AddMembersForm, EditGroupForm, LinkObjectsForm, NewGroupForm
from .groups import (
    create_group,
    delete_image,
    preview_image,
    save_image,
    search_groups,
)
from .models import Group
from kadi.ext.db import db
from kadi.lib.db import update_object
from kadi.lib.flask import request_args_to_dict, url_for
from kadi.lib.common.views import add_roles, add_object_links
from kadi.lib.util import create_pagination
from kadi.modules.collections.models import Collection
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    permission_required,
)
from kadi.modules.records.models import Record
from kadi.modules.users.models import User

@bp.route('')
@login_required
def groups():
    args = request_args_to_dict(request.args, {
        'sort': (str, 'relevance'),
        'query': (str, ''),
        'page': (int, 1),
    })

    groups = get_permitted_objects(current_user, 'read', 'group').active()

    per_page = current_app.config['RESULTS_PER_PAGE']
    groups, total_groups = search_groups(
        query=args['query'],
        sort=args['sort'],
        page=args['page'],
        per_page=per_page,
        groups_query=groups,
    )

    pagination = create_pagination(total_groups, args['page'], per_page)

    return render_template(
        'groups/groups.html',
        title='Groups',
        groups=groups,
        total_groups=total_groups,
        pages=pagination.pages,
        has_next=pagination.has_next,
        has_prev=pagination.has_prev,
        args=args,
    )

@bp.route('/new', methods=['GET', 'POST'])
@permission_required('create', 'group', None)
def new_group():
    form = NewGroupForm()

    if request.method == 'POST':
        if form.validate():
            group = create_group(
                title=form.title.data,
                identifier=form.identifier.data,
                description=form.description.data,
                visibility=form.visibility.data,
            )
            if form.image.data:
                save_image(group, request.files[form.image.name])

            db.session.commit()

            flash('Group created successfully.', 'success')
            return redirect(url_for('groups.view_group', id=group.id))

        flash('Error creating group.', 'danger')

    return render_template(
        'groups/new_group.html',
        title='New Group',
        form=form,
        js_resources={
            'title': form.title.data or '',
        },
    )

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@permission_required('update', 'group', 'id')
def edit_group(id):
    group = Group.query.get_active_or_404(id)
    form = EditGroupForm(obj=group, group=group)

    if request.method == 'POST':
        if form.validate():
            update_object(
                group,
                title=form.title.data,
                identifier=form.identifier.data,
                description=form.description.data,
                visibility=form.visibility.data,
            )

            if form.remove_image.data:
                delete_image(group)
            elif form.image.data:
                if group.image_name:
                    delete_image(group)
                save_image(group, request.files[form.image.name])

            db.session.commit()

            flash('Changes saved successfully.', 'success')
            return redirect(url_for('groups.view_group', id=group.id))

        flash('Error editing group.', 'danger')

    return render_template(
        'groups/edit_group.html',
        title='Edit',
        form=form,
        group=group,
        js_resources={
            'title': form.title.data or '',
        },
    )

@bp.route('/<int:id>')
@permission_required('read', 'group', 'id')
def view_group(id):
    group = Group.query.get_active_or_404(id)
    return render_template(
        'groups/view_group.html',
        group=group,
        js_resources={
            'get_group_members_endpoint': url_for(
                'api.get_group_members',
                id=group.id,
            ),
        },
    )

@bp.route('/<int:id>/links', methods=['GET', 'POST'])
@permission_required('link', 'group', 'id')
def link_objects(id):
    group = Group.query.get_active_or_404(id)

    form = LinkObjectsForm()
    if form.validate_on_submit():
        add_object_links(Record, group.records, form.records.data)
        add_object_links(Collection, group.collections, form.collections.data)
        db.session.commit()
        flash('Changes saved successfully.', 'success')

    return render_template(
        'groups/link_objects.html',
        title='Links',
        form=form,
        group=group,
        js_resources={
            'select_records_endpoint': url_for('api.select_records'),
            'select_collections_endpoint': url_for('api.select_collections'),
        },
    )

@bp.route('/<int:id>/members', methods=['GET', 'POST'])
@permission_required('members', 'group', 'id')
def manage_members(id):
    group = Group.query.get_active_or_404(id)
    form = AddMembersForm()

    for role, _ in Group.Meta.roles:
        form.role.choices.append((role, role.capitalize()))

    if form.validate_on_submit():
        add_roles(User, form.users.data, group, form.role.data)
        flash('Changes saved successfully.', 'success')
        db.session.commit()

    return render_template(
        'groups/manage_members.html',
        title='Members',
        form=form,
        group=group,
        js_resources={
            'select_users_endpoint': url_for('api.select_users'),
            'get_group_roles_endpoint': url_for('api.get_group_roles'),
        },
    )

@bp.route('/<int:id>/image')
@permission_required('read', 'group', 'id')
def group_image(id):
    group = Group.query.get_active_or_404(id)

    if group.image_name:
        return preview_image(group)
    abort(404)
