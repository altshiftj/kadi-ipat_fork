from flask import flash, redirect, render_template, request
from flask_login import current_user, login_required

from .blueprint import bp
from .forms import AddMembersForm, EditGroupForm, LinkObjectsForm, NewGroupForm
from .groups import (
    create_group,
    delete_group_image,
    save_group_image,
    search_groups,
)
from .models import Group
from kadi.ext.db import db
from kadi.lib.conversion import strip_html
from kadi.lib.db.utils import update_object
from kadi.lib.flask import paginated_request_data, url_for
from kadi.lib.objects.views import add_links, add_roles
from kadi.lib.utils import create_pagination
from kadi.modules.accounts.models import User
from kadi.modules.collections.models import Collection
from kadi.modules.permissions.permissions import (
    get_permitted_objects,
    permission_required,
)
from kadi.modules.records.models import Record

@bp.route('')
@login_required
def groups():
    page, per_page = paginated_request_data()

    query = request.args.get('query', '')
    sort = request.args.get('sort', 'relevance')

    args = {
        'page': page,
        'per_page': per_page,
        'query': query,
        'sort': sort,
    }

    groups = get_permitted_objects(current_user, 'read', 'group').active()

    groups, total_groups = search_groups(
        query=query,
        sort=sort,
        page=page,
        per_page=per_page,
        groups_query=groups,
    )

    pagination = create_pagination(total_groups, page, per_page)

    return render_template(
        'groups/groups.html',
        title='Groups',
        groups=groups,
        total_groups=total_groups,
        pagination=pagination,
        args=args,
    )

@bp.route('/new', methods=['GET', 'POST'])
@permission_required('create', 'group', None)
def new_group():
    form = NewGroupForm()

    if request.method == 'POST':
        if form.validate():
            rendered_md = request.form.get('rendered_md', '')

            group = create_group(
                title=form.title.data,
                identifier=form.identifier.data,
                description=form.description.data,
                plain_description=strip_html(rendered_md),
                visibility=form.visibility.data,
            )
            if form.image.data:
                save_group_image(group, request.files[form.image.name])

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
            'description': form.description.data or '',
        },
    )

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@permission_required('update', 'group', 'id')
def edit_group(id):
    group = Group.query.get_active_or_404(id)
    form = EditGroupForm(obj=group, group=group)

    if request.method == 'POST':
        if form.validate():
            rendered_md = request.form.get('rendered_md', '')

            update_object(
                group,
                title=form.title.data,
                identifier=form.identifier.data,
                description=form.description.data,
                plain_description=strip_html(rendered_md),
                visibility=form.visibility.data,
            )

            if form.remove_image.data:
                delete_group_image(group)
            elif form.image.data:
                if group.image_name:
                    delete_group_image(group)
                save_group_image(group, request.files[form.image.name])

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
            'title': form.title.data,
            'description': form.description.data,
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
        add_links(Record, group.records, form.records.data)
        add_links(Collection, group.collections, form.collections.data)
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

@bp.route('/<int:id>/revisions')
@permission_required('read', 'group', 'id')
def view_revisions(id):
    group = Group.query.get_active_or_404(id)
    return render_template(
        'groups/view_revisions.html',
        title='Revisions',
        group=group,
    )

@bp.route('/<int:group_id>/revisions/<int:revision_id>')
@permission_required('read', 'group', 'group_id')
def view_revision(group_id, revision_id):
    group = Group.query.get_active_or_404(group_id)
    revision = Group._revision_class.query.get_or_404(revision_id)

    if group.id != revision.group_id:
        abort(404)

    return render_template(
        'groups/view_revision.html',
        group=group,
        revision=revision,
    )

@bp.route('/<int:id>/delete', methods=['POST'])
@permission_required('delete', 'group', 'id')
def delete_group(id):
    group = Group.query.get_active_or_404(id)

    group.delete()
    db.session.commit()

    flash('Group deleted successfully.', 'success')
    return redirect(url_for('groups.groups'))
